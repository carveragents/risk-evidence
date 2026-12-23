"""Offline evidence batching, scope repair and checkpoint tests."""
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from risk_evidence.evidence_reconciliation import collect_evidence, restore_context, BATCH_SIZE
from risk_evidence.api_runner import atomic_doc
from risk_evidence.api_output import normalize_stage_output
from risk_evidence.function_findings import validate_findings
from risk_evidence.contracts import ApiBudgetExceeded
from test_function_findings import base, setup_found


class EvidenceReconciliationTests(unittest.TestCase):
    def test_proof_scope_and_unobserved_test_restored(self):
        args = base()
        f = setup_found(args)
        f["context"]["scope"] = []
        f["context"]["scope_complete"] = False
        f["test"]["same_version"] = "unknown"
        count = restore_context(f, {r["id"]:r for r in args[2]})
        self.assertEqual(count, 1)
        self.assertEqual(f["context"]["scope"][0]["production_alignment"], "unknown")
        self.assertFalse(f["context"]["scope_complete"])
        self.assertEqual(f["test"]["same_version"], "not_applicable")
        validate_findings(*args)

    def test_absence_without_scope_remains_unknown(self):
        args = base()
        f = args[0]["findings"][0]
        f.update(status="not_found", applicability="applicable")
        restore_context(f,{})
        self.assertEqual(f["status"], "could_not_be_determined")
        self.assertEqual(f["inspection_state"], "inconclusive")
        validate_findings(*args)

    def test_batch_coverage_and_resume(self):
        template, inventory, _, manifest = base()
        for f in template["findings"]:
            f.update(mechanism_state="unknown",inspection_state="not_inspected")
        original={"evidence.jsonl":[],"function-findings.json":template}
        record={"started":"2026-12-23T00:00:00Z"}
        class FakeWorkflow:
            config={"repositories":[],"additional_evidence":[]}
            class Registry:
                def stage(self,*args):return record
            registry=Registry()
            def finding_template(self,*args):return deepcopy(template)
            def stage_documents(self,*args):return original
            def validate_evidence(self,rid,records,findings,verifier,*,require_complete=True):
                validate_findings(findings,inventory,records,manifest,require_complete=require_complete)
                return False
        class MockSession:
            actual_models=set()
            actual_providers=set()
            def __init__(self):self.calls=[]
            def generate(self,prompt,context,reader):
                requested=context["requested_findings"]
                self.calls.append(requested)
                sub=context["draft_templates"]["function-findings.json"]
                return {"evidence.jsonl":[],"function-findings.json":{**sub,"findings":[]}}
        with TemporaryDirectory() as directory:
            path=Path(directory)
            def collect(session):
                return collect_evidence(FakeWorkflow(),"run1",{"system_id":"demo","files":[]},original,None,
                    {},None,session,None,{"run_id":"run1"},path,record,"api:test","fake",
                    normalize_stage_output,atomic_doc,lambda:"2026-12-23T00:00:00Z")
            class LimitedSession(MockSession):
                def generate(self,prompt,context,reader):
                    if self.calls:raise ApiBudgetExceeded("API invocation budget exceeded")
                    return super().generate(prompt,context,reader)
            limited=LimitedSession()
            with self.assertRaisesRegex(ApiBudgetExceeded,"1 evidence batch"):
                collect(limited)
            first=MockSession()
            result,stats=collect(first)
            self.assertEqual(len(result["function-findings.json"]["findings"]),92)
            self.assertEqual(stats["unresolved_findings"],92)
            self.assertEqual(sum(map(len,first.calls))+len(limited.calls[0]),92)
            self.assertEqual(stats["reused_batches"],1)
            self.assertTrue(all(len(batch)<=BATCH_SIZE and len({f for f,_ in batch})==1 for batch in first.calls))
            second=MockSession()
            _,stats=collect(second)
            self.assertEqual(second.calls,[])
            self.assertEqual(stats["reused_batches"],len(first.calls)+1)
