"""Run admission, immutable stage artifacts and snapshot sealing."""
from datetime import datetime,timezone
import json
from pathlib import Path
import os
from . import __version__
from .contracts import EvidenceError,canonical,digest,dump,read_json,jsonl,write_jsonl,stable_id,validate
from .inventory import load_config
from .registry import Registry
from .provenance import SourceVerifier,assert_fresh,source_fingerprint
from . import discovery
from .function_findings import catalog,signals,validate_findings,markdown_report
from .security import reject_secrets
from .contracts import taxonomy

STAGES=("index","semantic","discover","actions","evidence")
DIRS={"semantic":"02-semantic","discover":"03-discover","actions":"04-actions","evidence":"05-evidence"}
FILENAMES={"semantic":("semantic-index.json",),"discover":("function-discovery.json",),
           "actions":("action-inventory.json",),"evidence":("evidence.jsonl","function-findings.json")}
PROTOCOL_VERSION="1.0"

def now(): return datetime.now(timezone.utc).isoformat()
def require(condition,message):
    if not condition: raise EvidenceError(message)

def semantic_hash(record):
    # Extraction metadata is observational, not a changed claim.
    semantic={k:v for k,v in record.items() if k not in {
        "revision","sources","extracted_at","extraction_method","extracting_tool","extraction_confidence"}}
    for key in ("classification","entity_ids","related_evidence_ids","limitations","questions"):
        if key in semantic:semantic[key]=sorted(semantic[key])
    return digest(canonical(semantic))

def provenance_hash(record):
    # A new repository commit alone does not revise unchanged cited bytes.
    # The complete commit/branch is still stored in every observation.
    sources=[{k:v for k,v in s.items() if k not in ("branch","commit")} for s in record["sources"]]
    return digest(canonical(sorted(sources,key=canonical)))

class Workflow:
    def __init__(self,config_path,historical=False):
        self.config=load_config(config_path,check_inputs=not historical)
        self.root=Path(self.config["output"])
        self.registry=Registry(self.root,self.config["system_id"])
        self.config_hash=digest(canonical(self.config))

    def __enter__(self): return self
    def __exit__(self,*_): self.registry.__exit__()

    def artifact(self,ref):
        path=self.root/ref["path"]
        require(path.resolve().is_relative_to(self.root.resolve()) and path.is_file() and not path.is_symlink(),
                "Missing or unsafe artifact")
        require(digest(path.read_bytes())==ref["sha256"],"Artifact hash mismatch: "+ref["path"])
        return path

    def get_stage(self,rid,name,allow_partial=False):
        st=self.registry.stage(rid,name)
        require(st is not None and st["status"] in ("complete","incomplete"),"Prerequisite stage not committed: "+name)
        require(st["status"]=="complete" or allow_partial,"Prerequisite is incomplete; explicitly use --allow-partial: "+name)
        for ref in st["artifacts"].values(): self.artifact(ref)
        return st

    def json_artifact(self,rid,stage,name):
        s=self.get_stage(rid,stage,True)
        return read_json(self.artifact(s["artifacts"][name]))

    def index(self,rid): return self.json_artifact(rid,"index","source-index.json")
    def structural(self,rid): return self.json_artifact(rid,"index","structural-index.json")
    def functions(self,rid): return self.json_artifact(rid,"discover","function-discovery.json")

    def input_refs(self,rid,name,allow_partial):
        i=STAGES.index(name)
        return {prior: self.get_stage(rid,prior,allow_partial)["artifacts"] for prior in STAGES[:i]}

    def current(self,rid):
        r=self.registry.run(rid)
        require(r["status"]=="open","Run is sealed or stale; create a new index run")
        if self.config_hash!=r["config_hash"]:
            self.registry.db.execute("UPDATE runs SET status='stale' WHERE id=?",(rid,))
            raise EvidenceError("System configuration changed; create a new index run")
        index=self.index(rid)
        try: assert_fresh(index,self.config)
        except EvidenceError:
            self.registry.db.execute("UPDATE runs SET status='stale' WHERE id=?",(rid,))
            raise
        return index

    def inventory_doc(self,rid):
        return {"entities":[{"id":f["id"],"type":"ai_function","name":f["name"],"description":f["description"],
                             "repository_ids":f["repository_ids"]} for f in self.functions(rid)["functions"]]+self.functions(rid).get("entities",[])}

    def manifest(self,rid,completed=None,state="pending"):
        index=self.index(rid); r=self.registry.run(rid)
        return {"schema_version":"1.0","taxonomy_version":taxonomy()["version"],"tool_version":__version__,
                "skill_version":PROTOCOL_VERSION,"run_id":rid,"system_id":self.config["system_id"],
                "started_at":r["started"],"completed_at":completed,"state":state,"config_hash":r["config_hash"],
                "config":self.config,"repositories":index["repositories"],"additional_evidence":index["additional_evidence"],
                "harness":None,"model":None,"scope":{"source_fingerprint":source_fingerprint(index),
                "stage_metadata":self.registry.stages(rid),"catalog_version":catalog()["version"]},"categories_inspected":[],"categories_skipped":[],
                "limitations":["Static and harness-derived evidence; no certification, production assertion or risk score."],
                "errors":[],"tools":["risk-evidence"]}

    def finding_template(self,rid):
        rows=[]
        for f in self.functions(rid)["functions"]:
            for sid in signals():
                rows.append({"function_id":f["id"],"signal_id":sid,"applicability":"unknown",
                    "status":"could_not_be_determined","finding":"Awaiting investigation","proof":[],
                    "context":{"review_date":now()[:10],"scope":[],"scope_complete":False,"out_of_scope":[],"limitations":["Not inspected"]},
                    "method":{"found_by":"tool","tool_or_person":"harness (specify actual tool/model)","human_review":"not_checked",
                              "reviewer":None,"review_date":None},
                    "test":{"result":"not_observed","tested_version":None,"executed_on":None,"same_version":"not_applicable","notes":""},
                    "conflicting":False,"mechanism_state":"unknown","inspection_state":"not_inspected"})
        return {"schema_version":"1.0","catalog_version":catalog()["version"],"system_id":self.config["system_id"],"run_id":rid,"findings":rows}

    def draft_dir(self,rid,name): return self.root/"runs"/rid/"drafts"/name

    def semantic_reuse(self,rid,index,harness,model):
        """Offer validated previous notes as candidates. Never accept on model's behalf."""
        curr={(f["source_id"],f["path"]):f["content_hash"] for f in index["files"]}
        for prior in self.registry.runs():
            if prior["id"]==rid or prior["config_hash"]!=self.config_hash: continue
            st=self.registry.stage(prior["id"],"semantic")
            if not st or st["status"] not in ("complete","incomplete"): continue
            if not harness or not model or st["harness"]!=harness or st["model"]!=model: continue
            try:
                stage_manifest=read_json(self.artifact(st["artifacts"]["stage-manifest.json"]))
                if stage_manifest["protocol_version"]!=PROTOCOL_VERSION:continue
                doc=read_json(self.artifact(st["artifacts"]["semantic-index.json"]))
            except (EvidenceError,KeyError,OSError,ValueError): continue
            def unchanged(ref):
                return curr.get((ref["source_id"],ref["path"]))==ref["content_hash"]
            return {"previous_run":prior["id"],"note":"Prior notes are proposals; recheck dependency completeness and changed neighboring sources.",
                    "files":[r for r in doc["files"] if r["status"] in ("interpreted","not_relevant") and unchanged(r["source"])
                             and all(unchanged(d) for d in r["dependencies"])]}
        return {"previous_run":None,"files":[]}

    def prior_snapshot_hint(self,rid):
        for prior in self.registry.runs():
            if prior["id"]==rid or prior["status"] not in ("sealed","provisional"):continue
            try:
                m,i,e,f=self.snapshot(prior["id"])
                actions=self.json_artifact(prior["id"],"actions","action-inventory.json")
                return {"run_id":prior["id"],"functions":i["entities"],"actions":actions["actions"],
                        "evidence":[{"id":r["id"],"identity_key":r["identity_key"],"category":r["category"],
                                     "revision":r["revision"],"claim":r["claim"],"sources":r["sources"]} for r in e],
                        "note":"Reuse IDs for the same underlying job/mechanism. Revalidate source and all related inputs; do not treat missing rediscovery as removal."}
            except (EvidenceError,KeyError,ValueError,OSError):continue
        return {"run_id":None,"functions":[],"actions":[],"evidence":[]}

    def begin(self,rid,name,harness=None,model=None,allow_partial=False):
        require(name in DIRS,"Unknown harness stage")
        index=self.current(rid)
        inputs=self.input_refs(rid,name,allow_partial)
        previous=self.registry.stage(rid,name)
        draft=self.draft_dir(rid,name)
        if previous:
            require(previous["status"]=="running","Stage already committed; start a new index run to redo it")
            require(previous["inputs"]==inputs,"Stage inputs changed")
            require((harness,model)==(previous["harness"],previous["model"]),"Resume with the original recorded harness/model")
        else:
            draft.mkdir(parents=True,mode=0o700,exist_ok=False)
            if name=="semantic":
                doc=discovery.semantic_template(index)
                dump(draft/FILENAMES[name][0],doc)
                dump(draft/"reuse-candidates.json",self.semantic_reuse(rid,index,harness,model))
            elif name=="discover":
                dump(draft/FILENAMES[name][0],discovery.discovery_template(index,self.structural(rid)))
            elif name=="actions":
                dump(draft/FILENAMES[name][0],discovery.actions_template(index,self.structural(rid),self.functions(rid)))
            else:
                require(bool(self.functions(rid)["functions"]),"No functions to assess; resolve discovery first")
                write_jsonl(draft/"evidence.jsonl",[])
                dump(draft/"function-findings.json",self.finding_template(rid))
                dump(draft/"system-inventory.json",self.inventory_doc(rid))
                dump(draft/"run-manifest.json",self.manifest(rid))
            if name in ("discover","actions","evidence"):
                dump(draft/"prior-snapshot-hint.json",self.prior_snapshot_hint(rid))
            with self.registry.transaction():
                require(self.registry.stage(rid,name) is None,"Concurrent stage start")
                self.registry.record_stage(rid,name,"running",inputs,{},now(),harness=harness,model=model)
        return {"run_id":rid,"stage":name,"draft":str(draft),"required_files":list(FILENAMES[name]),
                "inputs":inputs,"harness":harness,"model":model,
                "preferred_model":self.config["analysis"].get("models",{}).get(name,"inherit"),
                "instruction":"Use actual harness/model metadata; edit drafts, then commit. Preferences require host support."}

    def validate_evidence(self,rid,records,findings,verifier):
        ids=set()
        for e in records:
            validate("evidence",e)
            require(e["id"]==stable_id(self.config["system_id"],e["category"],e["identity_key"]),
                    "Evidence ID must be stable_id(system, category, identity_key)")
            require(e["id"] not in ids,"Duplicate evidence ID")
            ids.add(e["id"])
            for s in e["sources"]:
                expected=verifier.check(s)
                require(s.get("commit")==expected["commit"],"Evidence must contain indexed Git revision (or null)")
                if "excerpt" in s:
                    require(self.config["data_handling"]["allow_excerpts"],"Excerpts forbidden by system config")
                    require(len(s["excerpt"])<=self.config["data_handling"]["max_excerpt_chars"],"Excerpt exceeds configured limit")
            if not e["sources"]:
                require(set(e["classification"])<= {"not_found","could_not_be_determined","inferred"} and bool(e["limitations"]),
                        "Unsupported evidence requires explicit uncertainty and limitations")
        validate_findings(findings,self.inventory_doc(rid),records,self.manifest(rid))
        incomplete=False
        for f in findings["findings"]:
            require("mechanism_state" in f and "inspection_state" in f,"Staged findings require mechanism and inspection states")
            if f["inspection_state"]!="inspected" or f["status"]=="could_not_be_determined":
                incomplete=True
            if f["status"]=="not_found": require(f["inspection_state"]=="inspected","Not found requires actual inspection")
            if f["applicability"]=="not_applicable": require(f["mechanism_state"]=="not_applicable","Applicability and mechanism state disagree")
        return not incomplete

    def commit(self,rid,name,allow_partial=False):
        require(name in DIRS,"Unknown harness stage")
        index=self.current(rid)
        inputs=self.input_refs(rid,name,allow_partial)
        stage=self.registry.stage(rid,name)
        require(stage and stage["status"]=="running","Begin stage first")
        require(inputs==stage["inputs"],"Stage input hashes changed")
        draft=self.draft_dir(rid,name)
        verifier=SourceVerifier(index,self.config)
        docs={}
        for filename in FILENAMES[name]:
            p=draft/filename
            require(p.is_file() and not p.is_symlink() and p.resolve().is_relative_to(draft.resolve()),"Missing or unsafe stage draft: "+filename)
            docs[filename]=list(jsonl(p)) if filename.endswith(".jsonl") else read_json(p)
        for doc in docs.values(): reject_secrets(doc)
        if name=="semantic":
            complete=discovery.validate_semantic(docs["semantic-index.json"],index,verifier)
        elif name=="discover":
            complete=discovery.validate_discovery(docs["function-discovery.json"],index,self.structural(rid),verifier)
        elif name=="actions":
            complete=discovery.validate_actions(docs["action-inventory.json"],index,self.structural(rid),self.functions(rid),verifier)
        else:
            complete=self.validate_evidence(rid,docs["evidence.jsonl"],docs["function-findings.json"],verifier)
            docs["system-inventory.json"]=self.inventory_doc(rid)
        complete=complete and all(self.get_stage(rid,p,True)["status"]=="complete" for p in inputs)
        status="complete" if complete else "incomplete"
        require(complete or allow_partial,"Stage has incomplete coverage; resolve gaps or explicitly use --allow-partial")
        assert_fresh(index,self.config)
        dest=self.root/"runs"/rid/DIRS[name]
        with self.registry.transaction():
            require(self.registry.run(rid)["status"]=="open","Run is no longer open")
            require(self.registry.stage(rid,name)["status"]=="running","Stage no longer running")
            dest.mkdir(mode=0o700,exist_ok=False)
            artifacts={}
            for filename,value in docs.items():
                path=dest/filename
                (write_jsonl if filename.endswith(".jsonl") else dump)(path,value)
                artifacts[filename]={"path":str(path.relative_to(self.root)),"sha256":digest(path.read_bytes())}
            manifest={"schema_version":"1.0","protocol_version":PROTOCOL_VERSION,"run_id":rid,
                      "stage":name,"status":status,"inputs":inputs,"artifacts":artifacts.copy(),
                      "harness":stage["harness"],"model":stage["model"],"started":stage["started"],"completed":now()}
            path=dest/"stage-manifest.json"; dump(path,manifest)
            artifacts[path.name]={"path":str(path.relative_to(self.root)),"sha256":digest(path.read_bytes())}
            self.registry.record_stage(rid,name,status,inputs,artifacts,stage["started"],manifest["completed"],stage["harness"],stage["model"])
        return {"run_id":rid,"stage":name,"status":status,"artifacts":artifacts}

    def seal(self,rid,allow_partial=False):
        index=self.current(rid)
        stages={s:self.get_stage(rid,s,allow_partial) for s in STAGES}
        status="sealed" if all(s["status"]=="complete" for s in stages.values()) else "provisional"
        evidence_path=self.artifact(stages["evidence"]["artifacts"]["evidence.jsonl"])
        findings=self.json_artifact(rid,"evidence","function-findings.json")
        records=list(jsonl(evidence_path))
        self.validate_evidence(rid,records,findings,SourceVerifier(index,self.config))
        assert_fresh(index,self.config)
        completed=now()
        with self.registry.transaction():
            require(self.registry.run(rid)["status"]=="open","Run already sealed")
            target=self.root/"runs"/rid/"snapshot"
            target.mkdir(mode=0o700,exist_ok=False)
            for record in records:
                dh,ph=semantic_hash(record),provenance_hash(record)
                old=self.registry.db.execute("SELECT * FROM observations WHERE evidence_id=? ORDER BY revision DESC,run_id DESC LIMIT 1",(record["id"],)).fetchone()
                record["revision"]=1 if old is None else old["revision"]+int((dh,ph)!=(old["semantic_hash"],old["provenance_hash"]))
                self.registry.db.execute("INSERT INTO observations VALUES (?,?,?,?,?,?)",(rid,record["id"],record["revision"],dh,ph,canonical(record).decode()))
            write_jsonl(target/"evidence.jsonl",records)
            dump(target/"function-findings.json",findings)
            dump(target/"system-inventory.json",self.inventory_doc(rid))
            actions=self.json_artifact(rid,"actions","action-inventory.json")
            links=[{"from":a["function_id"],"to":a["id"],"type":"performs","evidence_ids":[],"unresolved":False} for a in actions["actions"]]
            links.extend({"from":e["id"],"to":fid,"type":"related_to","evidence_ids":[e["id"]],"unresolved":False} for e in records for fid in e["entity_ids"])
            dump(target/"relationships.json",validate("relationships",{"relationships":links,"limitations":["Derived links; not a complete dependency graph."]}))
            dump(target/"requirements.json",{"requirements":[e for e in records if e["category"]=="product_requirements"]})
            dump(target/"coverage.json",validate("coverage",{"functions":[{"id":f["id"],"signals":[{k:r[k] for k in ("signal_id","status","inspection_state","mechanism_state")} for r in findings["findings"] if r["function_id"]==f["id"]]} for f in self.functions(rid)["functions"]],
                                          "limitations":["Coverage is conditional on discovered functions and scope."]}))
            manifest=self.manifest(rid,completed,"complete" if status=="sealed" else "incomplete")
            manifest["scope"]["snapshot_artifacts"]={p.name:{"path":str(p.relative_to(self.root)),"sha256":digest(p.read_bytes())} for p in target.iterdir()}
            manifest["scope"]["snapshot_status"]=status
            group_categories={s["id"]:g["taxonomy_category"] for g in catalog()["groups"] for s in g["signals"]}
            coverage={}
            for f in findings["findings"]:
                cat=group_categories[f["signal_id"]]
                stats=coverage.setdefault(cat,{})
                state=f["inspection_state"]
                stats[state]=stats.get(state,0)+1
            manifest["scope"]["category_coverage"]=coverage
            manifest["categories_inspected"]=sorted(k for k,v in coverage.items() if v.get("inspected"))
            manifest["categories_skipped"]=sorted(k for k,v in coverage.items() if not v.get("inspected"))
            manifest["harness"]=stages["evidence"]["harness"];manifest["model"]=stages["evidence"]["model"]
            dump(target/"run-manifest.json",validate("run-manifest",manifest))
            self.registry.db.execute("UPDATE runs SET status=?,sealed=?,manifest=? WHERE id=?",
              (status,completed,canonical({"path":str((target/"run-manifest.json").relative_to(self.root)),"sha256":digest((target/"run-manifest.json").read_bytes())}).decode(),rid))
        return {"run_id":rid,"status":status,"snapshot":str(target)}

    def snapshot(self,rid):
        run=self.registry.run(rid)
        require(run["status"] in ("sealed","provisional"),"Run has no sealed snapshot")
        manifest=read_json(self.artifact(json.loads(run["manifest"])))
        refs=manifest["scope"]["snapshot_artifacts"]
        for ref in refs.values(): self.artifact(ref)
        return manifest,read_json(self.artifact(refs["system-inventory.json"])),list(jsonl(self.artifact(refs["evidence.jsonl"]))),read_json(self.artifact(refs["function-findings.json"]))

    def report(self,rid):
        m,i,e,f=self.snapshot(rid)
        return markdown_report(f,i,e)
