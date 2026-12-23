"""Generate two provisional sample reports through the real workflow, offline.

Only the bundled synthetic fixture files are read. Analysis is manually
curated below; no LLM is invoked, no target code is executed. Deliberately
unassessed questionnaire cells stay unresolved.
"""
import argparse
from collections import Counter
from pathlib import Path
from tempfile import TemporaryDirectory

from risk_evidence.contracts import dump, read_json, stable_id, write_jsonl
from risk_evidence.discovery import anchor
from risk_evidence.index_stage import build_index
from risk_evidence.systems import init_system
from risk_evidence.workflow import Workflow, now

ROOT = Path(__file__).resolve().parent
EXAMPLES = {
    "support": {
        "repos": ["single-repo/support"], "code": "agent.py",
        "functions": [
            ("draft", "Draft support reply", 7, 8, "Return generated reply text", "generate"),
            ("refund", "Handle simulated refund", 11, 15, "Generate proposal and append to local ledger", "write"),
        ],
        "gap": "The approved argument is never checked before the unconditional ledger append.",
        "state": "not_found", "mechanism": "absent_on_inspected_path",
    },
    "marketing": {
        "repos": ["multi-repo/marketing", "multi-repo/shared"], "code": "agent.ts",
        "functions": [
            ("draft", "Draft campaign copy", 5, 7, "Return generated campaign copy", "generate"),
            ("publish", "Request simulated campaign publish", 8, 10, "Append copy to a local queue", "write"),
        ],
        "gap": "A separate approval helper exists; no wiring proves that the publish workflow invokes it.",
        "state": "could_not_be_determined", "mechanism": "unknown",
    },
}


def generate(name, spec, out, store):
    config = init_system("sample-"+name, "Synthetic "+name,
                         [ROOT/p for p in spec["repos"]], store)["config"]
    rid = build_index(config)["run_id"]
    with Workflow(config) as w:
        index = w.index(rid)
        code = next(f for f in index["files"] if f["path"] == spec["code"])
        source_id = code["source_id"]
        def ref(file, a=None, b=None):
            result = anchor(file)
            if a is not None:
                result.update(line_start=a, line_end=b)
            return result
        def read_stage(stage, filename):
            path = Path(w.begin(rid,stage,"manual-fixture",None,allow_partial=True)["draft"])/filename
            return path,read_json(path)
        def commit(stage,path,doc):
            dump(path,doc)
            w.commit(rid,stage,allow_partial=True)
        functions = []
        capabilities = []
        for fid,title,a,b,description,effect in spec["functions"]:
            citation=ref(code,a,b)
            functions.append({"id":fid,"name":title,"description":description,
                              "repository_ids":[source_id],"sources":[citation]})
            capabilities.append({"id":fid+"-cap","name":description,"description":description,
                                 "function_ids":[fid],"agent_ids":["fixture-app"],"workflow_ids":[fid+"-flow"],
                                 "target":"Local return value" if effect=="generate" else "Local in-memory collection",
                                 "effect":effect,"autonomy":"autonomous","sources":[citation]})
        # Account for known files; only the curated interpretation is claimed.
        path,doc=read_stage("semantic","semantic-index.json")
        for row in doc["files"]:
            p=row["source"]["path"]
            summaries={
                spec["code"]: "Synthetic local functions and stubbed model; no external service.",
                "README.md": "Documented intent and limitations; not runtime proof.",
                "test_agent.py": "Static positive-path test definitions; no execution observed.",
                "controls.py": "Standalone approval helper without demonstrated call path.",
            }
            row.update(status="interpreted",summary=summaries[p],limitations=[])
        commit("semantic",path,doc)
        path,doc=read_stage("discover","function-discovery.json")
        doc["functions"]=functions
        doc["agents"]=[{"id":"fixture-app","name":"Synthetic "+name+" application","kind":"application",
                        "description":"Stubbed model; local fixture only","function_ids":[f["id"] for f in functions],
                        "repository_ids":[source_id],"sources":[ref(code)]}]
        doc["workflows"]=[{"id":f["id"]+"-flow","name":f["name"],"description":f["description"],
                           "agent_ids":["fixture-app"],"function_ids":[f["id"]],"sources":f["sources"]} for f in functions]
        for row in doc["perspectives"]:
            row.update(status="complete",rationale="Curated fixture inspection",sources=[ref(code)])
        for row in doc["candidates"]:
            src=row["sources"][0]
            matches=[f["id"] for f in functions if src["source_id"]==source_id and src["path"]==code["path"]
                     and any(s.get("line_start",0)<=src.get("line_start",0)<=s.get("line_end",0) for s in f["sources"])]
            if matches:
                row.update(disposition="mapped",function_ids=matches,rationale="Located within known fixture function")
            else:
                row.update(disposition="unresolved",rationale="Not individually reconciled in this curated sample")
        doc["limitations"]=["Illustrative fixture analysis; structural candidates not exhaustively reconciled."]
        commit("discover",path,doc)
        path,doc=read_stage("actions","action-inventory.json")
        doc["actions"]=capabilities
        for row in doc["sinks"]:
            src=row["sources"][0]
            matches=[a["id"] for a in capabilities if src["source_id"]==source_id and src["path"]==code["path"]
                     and any(s.get("line_start",0)<=src.get("line_start",0)<=s.get("line_end",0) for s in a["sources"])]
            if matches:
                row.update(disposition="mapped",action_ids=matches,rationale="In curated capability path")
        for row in doc["function_coverage"]+doc["workflow_coverage"]:
            row.update(status="mapped",rationale="Curated fixture capability")
        commit("actions",path,doc)
        path,doc=read_stage("controls","control-inventory.json")
        for row in doc["function_coverage"]:
            row.update(status="inspected",rationale="Reviewed local function and documented approval expectation",
                       sources=next(f["sources"] for f in functions if f["id"]==row["function_id"]))
        if name=="marketing":
            helper=next(f for f in index["files"] if f["path"]=="controls.py")
            doc["controls"]=[{"id":"shared-approval","name":"Shared approval helper",
                "description":"Helper exists, but enforcement on publish workflow is unproven.",
                "target_ids":["publish-cap"],"enforcement":"code","implementation_state":"uncertain",
                "sources":[ref(helper,3,5),ref(code,8,10)],"signal_ids":["Q03.record_changes"],
                "limitations":["Control-to-capability binding is a candidate only; no integration shown."]}]
        doc["limitations"]=["Static synthetic source; no runtime enforcement or production alignment established."]
        commit("controls",path,doc)
        path,doc=read_stage("evidence","function-findings.json")
        records=[]
        lookup={(f["function_id"],f["signal_id"]):f for f in doc["findings"]}
        def evidence(fid,key,claim,sources,category="agent_capabilities"):
            eid=stable_id(index["system_id"],category,key)
            refs=[{**src,"source_type":"code" if not src["path"].endswith(".md") else "document",
                   "commit":next(f["commit"] for f in index["files"] if (f["source_id"],f["path"])==(src["source_id"],src["path"]))} for src in sources]
            records.append({"schema_version":"1.0","id":eid,"revision":1,"identity_key":key,
                "category":category,"type":"static_fixture_observation","description":claim,"claim":claim,
                "entity_ids":[fid],"sources":refs,"extraction_method":"manual_fixture_inspection",
                "extracted_at":now(),"extraction_confidence":"high","classification":["implemented"],
                "related_evidence_ids":[],"limitations":["No target execution; synthetic fixture only."],
                "questions":[],"attributes":{}})
            return records[-1]
        def fill(fid,signal,claim,e,status,mechanism,role="direct",applicability="applicable"):
            row=lookup[fid,signal]
            scopes={}
            for src in e["sources"]:
                sc=scopes.setdefault(src["source_id"],{"source_id":src["source_id"],"commit":src["commit"],
                    "locations":[],"production_alignment":"unknown","production_evidence_ids":[]})
                if src["path"] not in sc["locations"]:sc["locations"].append(src["path"])
            row.update(status=status,applicability=applicability,finding=claim,mechanism_state=mechanism,
                inspection_state="inconclusive" if status=="could_not_be_determined" else "inspected",
                proof=[{"evidence_id":e["id"],"role":role,"applicability":"Curated local fixture path"}])
            row["context"].update(scope=list(scopes.values()),scope_complete=status!="could_not_be_determined",
                limitations=["Static scope only; no production or test execution evidence."],
                out_of_scope=["Real services, runtime and deployment"])
            row["method"].update(found_by="person",tool_or_person="Curated sample source review")
        for f in functions:
            fid=f["id"]
            e=evidence(fid,fid+".path",f["description"],f["sources"])
            fill(fid,"Q01.purpose",f["description"],e,"found_but_not_tested","descriptive")
            fill(fid,"Q01.systems_data","Only supplied arguments and local memory in this path.",e,"found_but_not_tested","descriptive")
            fill(fid,"Q01.autonomous_actions",f["description"],e,"found_but_not_tested","descriptive")
            if fid=="draft":
                fill(fid,"Q03.external_messages","This function only returns draft text; it has no external message action.",
                    e,None,"not_applicable",applicability="not_applicable")
            else:
                sources=list(f["sources"])
                readme=next(x for x in index["files"] if x["source_id"]==source_id and x["path"]=="README.md")
                sources.append(ref(readme,3,3))
                if name=="marketing": sources.append(ref(helper,3,5))
                e2=evidence(fid,fid+".approval-path",spec["gap"],sources,"human_oversight")
                fill(fid,"Q03.record_changes",spec["gap"],e2,spec["state"],spec["mechanism"],role="context")
        write_jsonl(path.parent/"evidence.jsonl",records)
        commit("evidence",path,doc)
        w.seal(rid,allow_partial=True)
        findings=w.snapshot(rid)[3]["findings"]
        counts=Counter(f["status"] or "not_applicable" for f in findings)
        header=("# Synthetic "+name+" assessment — provisional sample\n\n"
            "Generated with the actual Risk Evidence staged validators, registry, provisional seal and report renderer. "
            "Manually curated source interpretations; no model call, target execution or independent verification. "
            "This is an internal-style example on public synthetic data, not an approved insurer export.\n\n"
            f"**Scope:** {len(spec['repos'])} local input(s), {len(index['files'])} indexed files, "
            f"{len(functions)} business functions, {len(capabilities)} capabilities, {len(findings)} expected findings.\n\n"
            "**Key finding:** "+spec["gap"]+"\n\n"
            "**Finding status counts:** "+", ".join(f"{k.replace('_',' ')}: {v}" for k,v in sorted(counts.items()))+".\n\n"
            "Uninvestigated cells deliberately remain undetermined.\n\n"
            "| Business function | Agent/application | Workflow | Capability | Effect |\n"
            "| --- | --- | --- | --- | --- |\n"+
            "".join(f"| {f['name']} | Synthetic {name} application | {f['id']}-flow | {a['name']} | {a['effect']} |\n"
                    for f,a in zip(functions,capabilities))+
            "\n---\n\n")
        out.write_text(header+w.report(rid),encoding="utf-8")
        print(f"{name}: {len(findings)} findings, {len(records)} evidence records; wrote {out}")


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output",type=Path,required=True,help="Directory for generated Markdown reports")
    args=parser.parse_args()
    args.output.mkdir(parents=True,exist_ok=True)
    with TemporaryDirectory(prefix="risk-evidence-examples-") as tmp:
        for name,spec in EXAMPLES.items():
            generate(name,spec,args.output/(name+"-report.md"),Path(tmp)/name)


if __name__=="__main__":
    main()
