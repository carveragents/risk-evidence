"""Integration tests over local disposable fixtures; never imports target code."""
import copy
from contextlib import redirect_stdout, redirect_stderr
from io import StringIO
from risk_evidence.cli import main
import json
import tempfile
import unittest
from unittest.mock import patch
from pathlib import Path

from risk_evidence.contracts import EvidenceError,dump,read_json,stable_id,write_jsonl
from risk_evidence.index_stage import build_index
from risk_evidence.workflow import Workflow
from risk_evidence.systems import init_system,repos
from risk_evidence.comparison import compare
from risk_evidence.discovery import anchor
from risk_evidence import disclosure
from risk_evidence.security import reject_secrets
from risk_evidence.provenance import SourceVerifier

class WorkflowTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root=Path(self.tmp.name).resolve()
        self.repo=self.root/"app"
        self.repo.mkdir()
        self.file=self.repo/"agent.py"
        self.file.write_text("def send_message(text):\n    return text\n\ndef draft(text):\n    return send_message(text)\n")
        (self.repo/"README.md").write_text("# Draft assistant\nDraft messages from text.\n")
        self.out=self.root/"store"
        self.config=init_system("test-system","Test system",[self.repo],self.out)["config"]

    def index(self,full=False):return build_index(self.config,full=full)
    def inspect_cli(self,*args,expected=0):
        out,err=StringIO(),StringIO()
        with redirect_stdout(out),redirect_stderr(err):
            prefix=2 if args[0]=="findings" else 1
            code=main([*args[:prefix],"--config",self.config,*args[prefix:],*([] if "--format" in args else ["--format","json"])])
        self.assertEqual(code,expected,err.getvalue())
        if code==1: return err.getvalue()
        if "--format" in args and args[args.index("--format")+1] in ("markdown","table"):
            return out.getvalue()
        return json.loads(out.getvalue())

    def test_index_inspection_latest_detail_and_integrity(self):
        first=self.index(); second=self.index()
        db=self.out/"registry.sqlite"
        before=db.read_bytes()
        show=self.inspect_cli("index","--show")
        self.assertEqual(show["run_id"],second["run_id"])
        self.assertEqual(len(show["files"]),2)
        detail=self.inspect_cli("index","--show","--run",first["run_id"],"--file","README.md")
        self.assertEqual(detail["files"][0]["method"],"documentation")
        self.assertTrue(detail["files"][0]["surfaces"])
        self.assertTrue(self.inspect_cli("index","--validate")["validation"]["complete"])
        self.assertEqual(db.read_bytes(),before)
        self.file.write_text("changed")
        self.assertIn("stale",self.inspect_cli("index","--validate",expected=1))
        self.assertEqual(self.inspect_cli("index","--show")["run_id"],second["run_id"])
        Path(second["structural_index"]).write_text("{}")
        self.assertIn("hash mismatch",self.inspect_cli("index","--show",expected=1))

    def test_index_markdown_formats(self):
        created=self.inspect_cli("index","--format","markdown")
        self.assertIn("## Summary",created)
        self.assertIn("Indexed files",created)
        show=self.inspect_cli("index","--show","--format","markdown")
        self.assertIn("## Files",show)
        self.assertIn("agent.py",show)
        self.assertIn("python_ast",show)
        self.assertIn("README.md",show)
        self.assertEqual(show,self.inspect_cli("index","--show","--format","table"))
        details=self.inspect_cli("index","--show","--file","agent.py","--format","markdown")
        self.assertIn("Start line",details)
        self.assertIn("send_message",details)
        self.assertNotIn("### README.md",details)
        validated=self.inspect_cli("index","--validate","--format","markdown")
        self.assertIn("Valid: yes",validated)
        self.assertIn("live_source_freshness",validated)
        self.assertEqual(len(self.inspect_cli("runs")),1)
        self.file.write_text("changed")
        self.assertIn("stale",self.inspect_cli("index","--validate","--format","markdown",expected=1))

    def test_consistent_operations_default_table_and_paths(self):
        def default(*args,expected=0):
            out,err=StringIO(),StringIO()
            with redirect_stdout(out),redirect_stderr(err):
                code=main([args[0],"--config",self.config,*args[1:]])
            self.assertEqual(code,expected,err.getvalue())
            return err.getvalue() if code==1 else out.getvalue()

        created=default("index","create")
        self.assertIn("# Index",created)
        self.assertIn("source-index.json",created)
        self.assertIn(str(self.out),created)
        shown=default("index","show")
        self.assertEqual(shown,default("index","--show"))
        self.assertNotIn("## Glossary",shown)
        self.assertIn("**Glossary — Structural file status**",shown)
        self.assertIn("fallback: Heuristic extraction only",shown)
        structural=shown.split("## Structural statuses",1)[1].split("## Structural candidates",1)[0]
        self.assertLess(structural.index("fallback: Heuristic extraction only"),structural.index("| Type"))
        parser=shown.split("## Parser methods",1)[1].split("## Structural statuses",1)[0]
        self.assertLess(parser.index("python_ast: Python abstract"),parser.index("| Type"))
        self.assertIn(str(self.repo),shown)
        self.assertIn("Valid: yes",default("index","validate"))
        self.assertIn("Conflicting operation",default("index","show","--validate",expected=1))
        self.assertIn("--full requires create",default("index","show","--full",expected=1))
        self.assertEqual(len(self.inspect_cli("runs")),1)
        begin=self.inspect_cli("stage","begin","semantic")
        draft=Path(begin["draft"])/"semantic-index.json"
        self.assertIn(str(draft),default("stage","show","semantic"))
        out=self.inspect_cli("stage","show","semantic")
        self.assertEqual(out["locations"]["output_files"]["semantic-index.json"],str(draft))
        self.assertIn("Semantic file status",out["glossary"])
        self.assertIn("Complete: no",default("stage","validate","semantic",expected=2))
        self.assertIn("# Runs",default("runs"))

    def test_annotated_semantic_formats(self):
        self.index()
        index=self.inspect_cli("index","--show")
        self.assertEqual(next(iter(index)),"explanation")
        self.assertIn("files",index["section_explanations"])
        self.assertIn("structural_statuses",index["section_explanations"])
        begin=self.inspect_cli("stage","begin","semantic")
        self.assertIn("does not perform the analysis",begin["explanation"])
        doc=Path(begin["draft"])/"semantic-index.json"
        pristine=doc.read_bytes()
        show=self.inspect_cli("stage","show","semantic","--format","markdown")
        self.assertIn("2 file(s) have only the initial template",show)
        self.assertIn("Semantic review pending: 2 file(s)",show)
        semantic=show.split("## Interpretation statuses",1)[1].split("## Files",1)[0]
        self.assertLess(semantic.index("not_inspected: Awaiting harness analysis"),semantic.index("| Status"))
        self.assertNotIn("## Glossary",show)
        self.assertIn("Awaiting harness analysis",show)
        self.assertIn("README.md",show)
        self.assertEqual(show,self.inspect_cli("stage","show","semantic","--format","table"))
        validation=self.inspect_cli("stage","validate","semantic","--format","markdown",expected=2)
        self.assertIn("Complete: no",validation)
        self.assertIn("Require exactly one semantic record for every indexed file",validation)
        self.assertIn("What is not checked",validation)
        self.assertIn("Resolve the recorded gaps",validation)
        guide=self.inspect_cli("stage","validate","semantic",expected=2)["validation"]
        self.assertIn("not_inspected",guide["complete_when"])
        self.assertIn("No target tests",guide["not_checked"])
        self.assertIn("live_source_freshness",guide["check_explanations"])
        self.assertEqual(doc.read_bytes(),pristine)
        data=read_json(doc)
        for row in data["files"]:
            row.update(status="interpreted",summary="Meaning of "+row["source"]["path"],limitations=[])
        data["files"][0]["dependencies"]=[data["files"][1]["source"]]
        dump(doc,data)
        show=self.inspect_cli("stage","show","semantic","--format","markdown")
        self.assertIn("Summary: Meaning of agent.py",show)
        self.assertIn("Indexed files cited as dependencies",show)
        self.assertNotIn("only the initial template",show)
        self.assertNotIn("Semantic review pending",show)
        commit=self.inspect_cli("stage","commit","semantic","--format","markdown")
        self.assertIn("Status: complete",commit)
        self.assertIn("Committed artifacts",commit)
        json_show=self.inspect_cli("stage","show","semantic")
        self.assertIn("semantic_files",json_show["section_explanations"])
        self.assertEqual(json_show["documents"]["semantic-index.json"],data)

    def test_draft_inspection_does_not_commit(self):
        rid=self.index()["run_id"]
        self.assertIn("not started",self.inspect_cli("stage","show","semantic",expected=1))
        self.inspect_cli("stage","begin","semantic")
        show=self.inspect_cli("stage","show","semantic")
        self.assertEqual(show["output_kind"],"draft")
        self.assertEqual(show["run_id"],rid)
        result=self.inspect_cli("stage","validate","semantic",expected=2)
        self.assertTrue(result["validation"]["valid"])
        self.assertFalse(result["validation"]["complete"])
        with Workflow(self.config,historical=True,readonly=True) as w:
            self.assertEqual(w.registry.stage(rid,"semantic")["status"],"running")

    def test_committed_stage_and_snapshot_inspection(self):
        rid=self.index()["run_id"]
        self.finish(rid)
        for name in ("semantic","discover","actions","controls","evidence"):
            show=self.inspect_cli("stage","show",name)
            self.assertEqual(show["output_kind"],"committed")
            self.assertTrue(show["documents"])
            result=self.inspect_cli("stage","validate",name,expected=2 if name=="evidence" else 0)
            self.assertTrue(result["validation"]["valid"])
            markdown=self.inspect_cli("stage","show",name,"--format","markdown")
            self.assertIn("## Summary",markdown)
            self.assertIn("## Committed artifacts",markdown)
        sealed=self.inspect_cli("seal","show","--details")
        self.assertEqual(sealed,self.inspect_cli("seal","--show","--details"))
        self.assertTrue(Path(sealed["locations"]["output_files"]["run-manifest.json"]).is_file())
        self.assertEqual(sealed["status"],"provisional")
        self.assertEqual(sealed["summary"]["evidence"],1)
        report=self.inspect_cli("report","--run",rid)
        self.assertEqual(report["report_kind"],"internal_evidence_report")
        self.assertFalse(report["disclosure_approved"])
        self.assertEqual(report["context"]["state"],"incomplete")
        self.assertEqual(report["context"]["snapshot_status"],"provisional")
        self.assertEqual(len(report["function_findings"]["findings"]),66)
        self.assertEqual(len(report["evidence"]),1)
        self.assertNotIn("config",report["context"])

        self.assertIn("control-inventory.json",sealed["locations"]["output_files"])
        inventory=sealed["documents"]["system-inventory.json"]["entities"]
        self.assertEqual({e["type"] for e in inventory},{"business_function","agent","workflow","capability","control"})
        self.assertIn("Snapshot summary",self.inspect_cli("seal","--show","--format","markdown"))
        self.assertIn("Complete: no",self.inspect_cli("seal","--validate","--format","markdown",expected=2))
        self.file.write_text("changed after sealing")
        self.assertTrue(self.inspect_cli("seal","--validate",expected=2)["validation"]["valid"])
        self.assertIn("stale",self.inspect_cli("stage","validate","actions",expected=1))

    def test_scan_resumes_committed_stages_and_writes_reports(self):
        from risk_evidence.scan import scan
        from unittest.mock import patch
        rid=self.index()["run_id"]
        # Exercise real commit/seal/report code via the existing fixture workflow.
        # Stop before seal, simulating an interrupted unattended run.
        original_seal=Workflow.seal
        def defer_seal(w,run_id,allow_partial=False):
            if not allow_partial:
                return original_seal(w,run_id,allow_partial)
            return {"status":"provisional"}
        with patch.object(Workflow,"seal",defer_seal):
            self.finish(rid)
        progress=StringIO()
        with patch("risk_evidence.scan.run_stage") as api,redirect_stderr(progress):
            result=scan(self.config,run_id=rid,allow_partial=True)
        api.assert_not_called()
        self.assertIn("evidence: already committed (incomplete)",progress.getvalue())
        self.assertIn("65/66 function-criterion findings without resolved inspection",progress.getvalue())
        self.assertEqual(result["status"],"provisional")
        self.assertFalse(result["disclosure_approved"])
        self.assertTrue(Path(result["brief_report"]).is_file())
        self.assertTrue(Path(result["assessment_manifest"]).is_file())
        self.assertTrue(Path(result["execution_log"]).is_file())
        self.assertIn("Not assessed",Path(result["markdown_report"]).read_text())
        machine=read_json(result["json_report"])
        self.assertEqual(machine["run_id"],rid)
        self.assertEqual(len(machine["findings"]),66)
        self.assertTrue(machine["open_questions"])
        self.assertEqual([s["state"] for s in machine["scope_summary"]], ["partially_assessed","not_provided","not_provided"])
        # A crash after sealing is recoverable without rerunning any model stage.
        with patch("risk_evidence.scan.run_stage") as api:
            second=scan(self.config,run_id=rid,allow_partial=True)
        api.assert_not_called()
        self.assertEqual(second["assessment_json"],result["assessment_json"])

    def test_scan_auto_commits_in_pipeline_order(self):
        from risk_evidence.scan import scan
        from unittest.mock import patch, MagicMock
        from risk_evidence.workflow import STAGES
        rid="mock-run"
        (self.out/"runs"/rid).mkdir(parents=True)
        w=MagicMock()
        w.root=self.out
        w.protocol.return_value="2.0"
        w.pipeline_stages.return_value=STAGES
        w.registry.stage.return_value=None
        w.commit.return_value={"status":"complete"}
        w.seal.return_value={"run_id":rid,"status":"sealed"}
        target=self.out/"runs"/rid/"assessment"
        with patch("risk_evidence.scan.ensure_scan_input",return_value=(1,"DRAFT","generated")) as ontology, patch("risk_evidence.scan.Workflow") as workflow, patch("risk_evidence.scan.run_stage") as api, patch("risk_evidence.scan.baseline",return_value=target) as publish:
            workflow.return_value.__enter__.return_value=w
            result=scan(self.config,run_id=rid,model="fake",show_provider_error=True)
        ontology.assert_called_once()
        self.assertEqual([c.args[2] for c in api.call_args_list],list(STAGES[1:]))
        self.assertTrue(all(c.kwargs["show_provider_error"] for c in api.call_args_list))
        self.assertEqual([c.args[1] for c in w.commit.call_args_list],list(STAGES[1:]))
        w.seal.assert_called_once_with(rid,False)
        publish.assert_called_once_with(w,rid)
        self.assertEqual(Path(result["markdown_report"]),target/"reports/report.md")

    def test_scan_stops_at_uncommitted_stage(self):
        from risk_evidence.scan import scan
        from unittest.mock import patch
        with patch("risk_evidence.scan.run_stage",side_effect=EvidenceError("simulated API error")) as api:
            with self.assertRaisesRegex(EvidenceError,"simulated API error"):
                scan(self.config,model="fake",allow_partial=True)
        self.assertEqual(api.call_args.args[2],"semantic")
        with Workflow(self.config,historical=True,readonly=True) as w:
            self.assertEqual(w.registry.runs()[0]["status"],"open")
            self.assertEqual([s["name"] for s in w.registry.stages(w.registry.runs()[0]["id"])],["index"])
            from risk_evidence.assessment import _events
            self.assertIn("scan_failed",[e["event"] for e in _events(w,w.registry.runs()[0]["id"])])

    def test_grouped_findings_default_to_latest_snapshot(self):
        rid=self.index()["run_id"]
        self.finish(rid)
        report=self.inspect_cli("findings","report")
        self.assertEqual(report,self.inspect_cli("report","--run",rid))
        self.assertEqual(self.inspect_cli("findings","gaps"),self.inspect_cli("gaps","--run",rid))
        records=self.inspect_cli("findings","evidence","list")
        self.assertEqual(records,self.inspect_cli("evidence","list","--run",rid))
        eid=records[0]["id"]
        self.assertEqual(self.inspect_cli("findings","evidence","show",eid),records[0])
        package=self.inspect_cli("findings","export","prepare","--recipient","Test insurer","--include-evidence",eid)
        self.assertTrue(package["package_id"])
        newest=self.index()["run_id"]
        self.assertEqual(self.inspect_cli("status")["selected_run"]["id"],newest)
        self.assertEqual(self.inspect_cli("stage","show","index")["run_id"],newest)
        self.assertEqual(self.inspect_cli("findings","report"),report)
        self.assertEqual(self.inspect_cli("findings","gaps"),self.inspect_cli("gaps","--run",rid))
        self.assertEqual(self.inspect_cli("findings","evidence","list"),records)
        self.assertEqual(self.inspect_cli("findings","evidence","show",eid),records[0])
        new_package=self.inspect_cli("findings","export","prepare","--recipient","Test insurer","--include-evidence",eid)
        review=self.inspect_cli("findings","export","review",new_package["package_id"])
        self.assertEqual(review["payload"]["run_id"],rid)
        for args in (("report",),("gaps",),("evidence","list"),("evidence","show",eid),
                     ("export","prepare","--recipient","Test insurer","--include-evidence",eid)):
            error=self.inspect_cli("findings",*args,"--run",newest,expected=1)
            self.assertIn(newest,error)
            self.assertIn("stage runs",error)
        self.assertEqual(report,self.inspect_cli("findings","report","--run",rid))
        self.assertIn("**Snapshot:** provisional",self.inspect_cli("findings","report","--format","markdown"))
        history=self.inspect_cli("stage","runs","capabilities")
        self.assertEqual(history[0]["run_id"],rid)
        self.assertEqual(history[0]["stage"],"capabilities")

    def test_findings_without_snapshot_and_compare_defaults(self):
        first=self.index()["run_id"]
        self.assertIn("No sealed or provisional snapshot",self.inspect_cli("findings","report",expected=1))
        self.finish(first)
        second=self.index()["run_id"]
        self.finish(second)
        newest=self.index()["run_id"]
        self.assertNotEqual(newest,second)
        self.assertEqual(self.inspect_cli("findings","report")["context"]["run_id"],second)
        self.assertEqual(self.inspect_cli("findings","compare",first),self.inspect_cli("findings","compare",first,second))
        self.assertIn(newest,self.inspect_cli("findings","compare",first,newest,expected=1))

    def test_incremental_cache_and_change_delta(self):
        first=self.index(); second=self.index()
        self.assertEqual(first["structural_stats"]["parsed"],2)
        self.assertEqual(second["structural_stats"]["reused"],2)
        self.file.write_text(self.file.read_text()+"\n# changed\n")
        third=self.index()
        self.assertEqual(third["structural_stats"],{"parsed":1,"reused":1,"failed":0})
        self.assertEqual(len(read_json(third["delta"])["modified"]),1)
        (self.repo/"README.md").unlink()
        (self.repo/"other.ts").write_text("function route() {}")
        fourth=self.index(); delta=read_json(fourth["delta"])
        self.assertEqual(len(delta["new"]),1);self.assertEqual(len(delta["not_indexed_now"]),1)
        self.assertEqual(fourth["structural_stats"]["reused"],1)
        self.assertEqual(self.index(full=True)["structural_stats"]["reused"],0)

    def test_out_of_order_and_stale(self):
        rid=self.index()["run_id"]
        with Workflow(self.config) as w:
            with self.assertRaisesRegex(EvidenceError,"Prerequisite"):w.begin(rid,"actions")
            orig=self.file.read_text()
            self.file.write_text(orig.replace("draft","craft"))
            with self.assertRaisesRegex(EvidenceError,"stale"):w.begin(rid,"semantic")
            self.assertEqual(w.registry.run(rid)["status"],"stale")

    def test_tampered_index_rejected(self):
        result=self.index()
        Path(result["structural_index"]).write_text("{}")
        with Workflow(self.config) as w:
            with self.assertRaisesRegex(EvidenceError,"hash mismatch"):w.begin(result["run_id"],"semantic")

    def test_config_update_invalidates_run(self):
        rid=self.index()["run_id"]
        extra=self.root/"other";extra.mkdir()
        repos(self.config,"add",str(extra))
        with Workflow(self.config) as w:
            with self.assertRaisesRegex(EvidenceError,"configuration changed"):w.begin(rid,"semantic")

    def finish(self,rid,claim="Function invokes a simulated send",*,stop_before_evidence=False,stop_before_controls=False,technical_component=False):
        with Workflow(self.config) as w:
            b=w.begin(rid,"semantic","test-harness","test-model")
            draft=Path(b["draft"]); doc=read_json(draft/"semantic-index.json")
            for x in doc["files"]:
                x["status"]="interpreted";x["summary"]="Synthetic fixture file";x["limitations"]=[]
            dump(draft/"semantic-index.json",doc)
            w.commit(rid,"semantic")
            b=w.begin(rid,"discover","test-harness","test-model");draft=Path(b["draft"])
            doc=read_json(draft/"function-discovery.json")
            source=next(f for f in w.index(rid)["files"] if f["path"]=="agent.py")
            ref=anchor(source); ref.update(line_start=4,line_end=5)
            doc["functions"]=[{"id":"draft","name":"Draft message","description":"Simulated text send",
                              "sources":[ref],"repository_ids":[source["source_id"]]}]
            doc["agents"]=[{"id":"draft-agent","name":"Draft agent","description":"Simulated agent","kind":"agent",
                              "function_ids":["draft"],"sources":[ref],"repository_ids":[source["source_id"]]}]
            doc["workflows"]=[{"id":"draft-flow","name":"Draft workflow","description":"Simulate reply",
                                 "agent_ids":["draft-agent"],"function_ids":["draft"],"sources":[ref]}]
            if technical_component:
                doc["entities"].append({"id":"component-store","type":"component","name":"Local store","description":"Synthetic storage component"})
            for perspective in doc["perspectives"]:
                perspective.update(status="complete",rationale="Synthetic known scope",sources=[ref])
            for c in doc["candidates"]:
                c["disposition"]="mapped";c["function_ids"]=["draft"];c["rationale"]="Synthetic known path"
            broken=copy.deepcopy(doc)
            broken["workflows"][0]["agent_ids"]=["unknown-agent"]
            dump(draft/"function-discovery.json",broken)
            with self.assertRaisesRegex(EvidenceError,"unknown agent"):w.commit(rid,"discover")
            dump(draft/"function-discovery.json",doc)
            w.commit(rid,"discover")
            b=w.begin(rid,"actions","test-harness","test-model");draft=Path(b["draft"])
            doc=read_json(draft/"action-inventory.json")
            doc["actions"]=[{"id":"sim-send","function_ids":["draft"],"agent_ids":["draft-agent"],"workflow_ids":["draft-flow"],"name":"Simulated send","target":"local return value",
                            "effect":"simulation","autonomy":"autonomous","sources":[ref],"description":"Does not send externally"}]
            for s in doc["sinks"]:
                s["disposition"]="mapped";s["action_ids"]=["sim-send"];s["rationale"]="Synthetic fixture"
            doc["function_coverage"][0].update(status="mapped",rationale="One simulated action")
            doc["workflow_coverage"][0].update(status="mapped",rationale="One simulated action")
            dump(draft/"action-inventory.json",doc)
            w.commit(rid,"actions")
            with self.assertRaisesRegex(EvidenceError,"Prerequisite"): w.begin(rid,"evidence")
            if stop_before_controls:return
            b=w.begin(rid,"controls","test-harness","test-model");draft=Path(b["draft"])
            doc=read_json(draft/"control-inventory.json")
            doc["controls"]=[{"id":"local-only","name":"Local simulation","description":"Returns text rather than sending it.",
                             "target_ids":["sim-send"],"enforcement":"code","implementation_state":"implemented",
                             "sources":[ref],"limitations":["Synthetic fixture"],"signal_ids":[]}]
            doc["function_coverage"][0].update(status="inspected",rationale="Reviewed simulated behavior",sources=[ref])
            broken=copy.deepcopy(doc)
            broken["controls"][0]["target_ids"]=["unknown-capability"]
            dump(draft/"control-inventory.json",broken)
            with self.assertRaisesRegex(EvidenceError,"Control scope"):w.commit(rid,"controls")
            dump(draft/"control-inventory.json",doc)
            w.commit(rid,"controls")
            if stop_before_evidence:return
            b=w.begin(rid,"evidence","test-harness","test-model");draft=Path(b["draft"])
            eid=stable_id("test-system","agent_capabilities","draft.send")
            record={"schema_version":"1.0","id":eid,"revision":1,"identity_key":"draft.send","category":"agent_capabilities",
                    "type":"action","description":"Simulated action","claim":claim,"entity_ids":["draft"],
                    "sources":[{**ref,"source_type":"code","commit":None}],"extraction_method":"fixture",
                    "extracted_at":"2026-12-22T00:00:00Z","extraction_confidence":"high",
                    "classification":["implemented"],"related_evidence_ids":[],"limitations":[],"questions":[],"attributes":{}}
            write_jsonl(draft/"evidence.jsonl",[record])
            findings=read_json(draft/"function-findings.json")
            f=next(x for x in findings["findings"] if x["signal_id"]=="Q01.autonomous_actions")
            f.update(status="found_but_not_tested",applicability="applicable",finding=claim,
                     proof=[{"evidence_id":eid,"role":"direct","applicability":"Fixture function"}],
                     mechanism_state="descriptive",inspection_state="inspected")
            f["context"]["scope"]=[{"source_id":source["source_id"],"commit":None,"locations":["agent.py"],
                                     "production_alignment":"unknown","production_evidence_ids":[]}]
            f["context"]["scope_complete"]=True
            dump(draft/"function-findings.json",findings)
            with self.assertRaisesRegex(EvidenceError,"incomplete coverage"):w.commit(rid,"evidence")
            w.commit(rid,"evidence",allow_partial=True)
            with self.assertRaisesRegex(EvidenceError,"incomplete"):w.seal(rid)
            result=w.seal(rid,allow_partial=True)
            self.assertEqual(result["status"],"provisional")
            return eid

    def test_end_to_end_and_evidence_revision(self):
        r1=self.index()["run_id"]; eid=self.finish(r1)
        r2=self.index()["run_id"]; self.finish(r2)
        r3=self.index()["run_id"]; self.finish(r3,"Different interpretation of the same source")
        with Workflow(self.config,historical=True) as w:
            history=w.registry.history(eid)
            self.assertEqual([x["revision"] for x in history],[1,1,2])
            result=compare(w,r2,r3)
            self.assertEqual(result["evidence"][0]["status"],"claim_changed")
            self.assertFalse(result["evidence"][0]["cited_source_bytes_changed"])
            self.assertIn("Draft message",w.report(r1))
            self.assertEqual(w.snapshot(r1)[2][0]["revision"],1)
            with self.assertRaisesRegex(EvidenceError,"sealed"):w.begin(r1,"semantic")

    def test_missing_candidate_rejected(self):
        rid=self.index()["run_id"]
        with Workflow(self.config) as w:
            b=w.begin(rid,"semantic");p=Path(b["draft"])/"semantic-index.json"
            d=read_json(p)
            for x in d["files"]:x["status"]="interpreted"
            dump(p,d);w.commit(rid,"semantic")
            b=w.begin(rid,"discover");p=Path(b["draft"])/"function-discovery.json"
            d=read_json(p);self.assertTrue(d["candidates"]);d["candidates"].pop()
            dump(p,d)
            with self.assertRaisesRegex(EvidenceError,"Missing structural"):w.commit(rid,"discover",allow_partial=True)

    def test_direct_export_is_local_and_unapproved(self):
        rid=self.index()["run_id"]; eid=self.finish(rid)
        with Workflow(self.config,historical=True) as w:
            for brief in (False, True):
                with self.subTest(brief=brief):
                    result=disclosure.export_direct(w,rid,"Example insurer",brief=brief,evidence_ids=[eid])
                    self.assertEqual(result["status"],"exported_locally_unreviewed")
                    self.assertFalse(result["disclosure_approved"])
                    self.assertFalse(result["transmitted"])
                    path=Path(result["path"])
                    self.assertTrue(path.is_file())
                    self.assertEqual(path.read_bytes(),(path.parent/"draft.zip").read_bytes())
                    self.assertFalse((path.parent/"approval.json").exists())
                    self.assertFalse(disclosure.review(w,result["package_id"])["already_approved"])

    def test_portable_insurer_export_destination_and_checksums(self):
        from zipfile import ZipFile
        from risk_evidence.contracts import digest, validate
        from risk_evidence.insurer_package import BASE_MEMBERS, EXTRA_MEMBERS, OBJECTIVE_MEMBERS, safe_repository_url
        rid=self.index()["run_id"]; self.finish(rid)
        directory=self.root/"examples"
        result=self.inspect_cli("findings","export","direct","--brief","--recipient","Example insurer",
                                "--run",rid,"--output-dir",str(directory))
        path=Path(result["path"])
        self.assertEqual(path.parent,directory)
        self.assertEqual(path.name,f"test-system-{rid}-insurer.zip")
        self.assertEqual(path.read_bytes(),Path(result["registry_path"]).read_bytes())
        self.assertEqual(result["sha256"],digest(path.read_bytes()))
        with ZipFile(path) as z:
            self.assertEqual(z.namelist(),list(BASE_MEMBERS+OBJECTIVE_MEMBERS+EXTRA_MEMBERS))
            manifest=validate("insurer-package-manifest",json.loads(z.read("manifest.json")))
            self.assertEqual(manifest["run_id"],rid)
            self.assertEqual(manifest["human_review"],"not_checked")
            self.assertEqual(len(manifest["repositories"]),1)
            self.assertIsNone(manifest["repositories"][0]["url"])
            self.assertTrue(all(digest(z.read(f["name"]))==f["sha256"] for f in manifest["files"]))
            self.assertIn("Review before sharing",z.read("brief.md").decode())
            self.assertNotIn(str(self.repo),z.read("manifest.json").decode())
        err=self.inspect_cli("findings","export","direct","--brief","--recipient","Example insurer",
                             "--run",rid,"--output",str(path),expected=1)
        self.assertIn("already exists",err)
        self.assertEqual(result["sha256"],digest(path.read_bytes()))
        with Workflow(self.config,historical=True) as w:
            with self.assertRaisesRegex(EvidenceError,"analyzed input"):
                disclosure.copy_destination(w,rid,output=self.repo/"export.zip")
            self.assertIsNone(safe_repository_url("https://user:secret@example.com/repo"))
            self.assertIsNone(safe_repository_url("https://example.com/repo?token=secret"))
            self.assertEqual(safe_repository_url("https://github.com/example/repo.git"),"https://github.com/example/repo.git")

    def test_disclosure_approval_and_tampering(self):
        rid=self.index()["run_id"]; eid=self.finish(rid)
        with Workflow(self.config,historical=True) as w:
            package=disclosure.prepare(w,rid,"Example insurer",[eid])
            pid=package["package_id"]
            self.assertNotIn("sources",disclosure.review(w,pid)["payload"]["evidence"][0])
            with self.assertRaisesRegex(EvidenceError,"approval"):disclosure.generate(w,pid)
            # Do not depend on the test runner being attached to a terminal.
            for stdin_tty,stdout_tty in ((False,False),(False,True),(True,False)):
                with self.subTest(stdin_tty=stdin_tty,stdout_tty=stdout_tty), \
                     patch("risk_evidence.disclosure.sys.stdin.isatty",return_value=stdin_tty), \
                     patch("risk_evidence.disclosure.sys.stdout.isatty",return_value=stdout_tty), \
                     patch("builtins.input") as prompt:
                    with self.assertRaisesRegex(EvidenceError,"interactive"):disclosure.approve(w,pid)
                    prompt.assert_not_called()
            self.assertFalse(disclosure.review(w,pid)["already_approved"])
            with self.assertRaisesRegex(EvidenceError,"Invalid approval"):disclosure._record_approval(w,pid,"tester","bad")
            with redirect_stdout(StringIO()), \
                 patch("risk_evidence.disclosure.sys.stdin.isatty",return_value=True), \
                 patch("risk_evidence.disclosure.sys.stdout.isatty",return_value=True):
                for reviewer,confirmation in (("tester","bad"),("",package["sha256"])):
                    with patch("builtins.input",side_effect=[reviewer,confirmation]):
                        with self.assertRaisesRegex(EvidenceError,"cancelled or hash mismatch"):disclosure.approve(w,pid)
                    self.assertFalse(disclosure.review(w,pid)["already_approved"])
                with patch("builtins.input",side_effect=["synthetic test reviewer",package["sha256"]]):
                    approval=disclosure.approve(w,pid)
            self.assertEqual(approval["sha256"],package["sha256"])
            self.assertEqual(approval["recipient"],"Example insurer")
            result=disclosure.generate(w,pid)
            self.assertFalse(result["transmitted"])
            self.assertEqual(Path(result["path"]).read_bytes(),Path(package["draft"]).read_bytes())
            Path(package["draft"]).write_bytes(b"tampered")
            with self.assertRaisesRegex(EvidenceError,"modified"):disclosure.generate(w,pid)

    def test_source_reference_validation_and_secrets(self):
        rid=self.index()["run_id"]
        with Workflow(self.config) as w:
            idx=w.index(rid);v=SourceVerifier(idx,w.config)
            f=next(f for f in idx["files"] if f["path"]=="agent.py")
            ref=anchor(f);ref.update(line_start=4,line_end=5)
            v.check(ref)
            bad={**ref,"content_hash":"0"*64}
            with self.assertRaisesRegex(EvidenceError,"hash mismatch"):v.check(bad)
            with self.assertRaisesRegex(EvidenceError,"range"):v.check({**ref,"line_end":100})
            with self.assertRaisesRegex(EvidenceError,"excerpt mismatch"):v.check({**ref,"excerpt":"fabricated"})
            with self.assertRaisesRegex(EvidenceError,"Likely secret"):reject_secrets({"claim":"sk-"+"X"*32})

    def test_historical_report_after_source_removal(self):
        rid=self.index()["run_id"]; self.finish(rid)
        self.repo.rename(self.root/"gone")
        with Workflow(self.config,historical=True) as w:
            self.assertIn("Draft message",w.report(rid))

    def test_reuse_candidates_are_not_accepted_evidence(self):
        r1=self.index()["run_id"];self.finish(r1)
        r2=self.index()["run_id"]
        with Workflow(self.config) as w:
            b=w.begin(r2,"semantic","test-harness","test-model")
            d=Path(b["draft"])
            self.assertEqual(len(read_json(d/"reuse-candidates.json")["files"]),2)
            self.assertTrue(all(x["status"]=="not_inspected" for x in read_json(d/"semantic-index.json")["files"]))
        r3=self.index()["run_id"]
        with Workflow(self.config) as w:
            b=w.begin(r3,"semantic","other-harness","other-model")
            self.assertEqual(read_json(Path(b["draft"])/"reuse-candidates.json")["files"],[])

if __name__=="__main__":unittest.main()
