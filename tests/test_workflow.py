"""Integration tests over local disposable fixtures; never imports target code."""
import copy
import json
import tempfile
import unittest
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

    def finish(self,rid,claim="Function invokes a simulated send"):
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
            for perspective in doc["perspectives"]:
                perspective.update(status="complete",rationale="Synthetic known scope",sources=[ref])
            for c in doc["candidates"]:
                c["disposition"]="mapped";c["function_ids"]=["draft"];c["rationale"]="Synthetic known path"
            dump(draft/"function-discovery.json",doc)
            w.commit(rid,"discover")
            b=w.begin(rid,"actions","test-harness","test-model");draft=Path(b["draft"])
            doc=read_json(draft/"action-inventory.json")
            doc["actions"]=[{"id":"sim-send","function_id":"draft","name":"Simulated send","target":"local return value",
                            "effect":"simulation","autonomy":"autonomous","sources":[ref],"description":"Does not send externally"}]
            for s in doc["sinks"]:
                s["disposition"]="mapped";s["action_ids"]=["sim-send"];s["rationale"]="Synthetic fixture"
            doc["function_coverage"][0].update(status="mapped",rationale="One simulated action")
            dump(draft/"action-inventory.json",doc)
            w.commit(rid,"actions")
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

    def test_disclosure_approval_and_tampering(self):
        rid=self.index()["run_id"]; eid=self.finish(rid)
        with Workflow(self.config,historical=True) as w:
            package=disclosure.prepare(w,rid,"Example insurer",[eid])
            pid=package["package_id"]
            self.assertNotIn("sources",disclosure.review(w,pid)["payload"]["evidence"][0])
            with self.assertRaisesRegex(EvidenceError,"approval"):disclosure.generate(w,pid)
            with self.assertRaisesRegex(EvidenceError,"interactive"):disclosure.approve(w,pid)
            with self.assertRaisesRegex(EvidenceError,"Invalid approval"):disclosure._record_approval(w,pid,"tester","bad")
            disclosure._record_approval(w,pid,"synthetic test reviewer",package["sha256"])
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
