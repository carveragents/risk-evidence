"""Preserve technical control targets without inventing business associations."""
import copy
import unittest
from unittest.mock import patch

from risk_evidence.api_runner import run_stage
from risk_evidence.contracts import EvidenceError, read_json
from risk_evidence.topology import reconcile_control_scope, reconcile_workflow_scope, validate_control_scope, validate_topology, relationship_edges
from risk_evidence.workflow import Workflow
from test_api_runner import response
import test_workflow


class ControlScopeTests(unittest.TestCase):
    def test_reconcile_and_resume_checkpoint_without_api_call(self):
        fixture=test_workflow.WorkflowTests("test_end_to_end_and_evidence_revision")
        fixture.setUp()
        self.addCleanup(fixture.doCleanups)
        rid=fixture.index()["run_id"]
        fixture.finish(rid,stop_before_controls=True,technical_component=True)

        class Provider:
            name="test"
            def __init__(self, raw=None):
                self.raw=raw
                self.calls=0
            def request(self,payload):
                self.calls+=1
                if self.raw is None:
                    raise AssertionError("Existing primary response should be reused")
                return response(self.raw)

        with Workflow(fixture.config) as w:
            index=w.current(rid)
            original=w.initial_stage_documents(rid,"controls",index,"2026-12-24")["control-inventory.json"]
            ref=w.functions(rid)["functions"][0]["sources"][0]
            raw=copy.deepcopy(original)
            raw["controls"]=[{"id":"store-control","name":"Storage control","description":"Simulated storage check.",
                              "target_ids":["draft","component-store"],"technical_target_ids":["unregistered-service",".github.workflows.ci","app/service.py"],"enforcement":"code","implementation_state":"implemented",
                              "sources":[ref],"limitations":[],"signal_ids":[]}]
            raw["function_coverage"][0].update(status="inspected",rationale="Reviewed source",sources=[ref])
            provider=Provider(raw)
            # Simulate interruption after checkpoint production without touching saved raw response.
            with patch.object(w,"validate_stage_documents",side_effect=EvidenceError("simulated validation failure")):
                with self.assertRaisesRegex(EvidenceError,"simulated validation failure"):
                    run_stage(w,rid,"controls",model="test-model",provider=provider,allow_partial=True)
            self.assertEqual(provider.calls,1)
            self.assertFalse((w.draft_dir(rid,"controls")/"api-run.json").exists())
            resumed=Provider()
            generated=run_stage(w,rid,"controls",model="test-model",provider=resumed,allow_partial=True)
            self.assertEqual(resumed.calls,0)
            self.assertEqual(generated["api"]["control_scope_reconciliation"]["moved_target_count"],1)
            self.assertFalse(generated["validation"]["complete"])
            self.assertEqual(generated["api"]["control_scope_reconciliation"]["unresolved_target_count"],3)
            w.commit(rid,"controls",True)
            doc=w.json_artifact(rid,"controls","control-inventory.json")
            row=doc["controls"][0]
            self.assertEqual(row["target_ids"],["draft"])
            self.assertEqual(row["technical_target_ids"],["component-store"])
            self.assertEqual(row["unresolved_targets"],[{"target_id":t,"proposed_field":"technical_target_ids"}
                for t in (".github.workflows.ci","app/service.py","unregistered-service")])
            relations=relationship_edges(w.functions(rid),w.json_artifact(rid,"actions","action-inventory.json"),doc)
            self.assertTrue(any(r["from"]=="store-control" and r["to"]=="component-store" for r in relations))
            self.assertFalse(any(r["to"] in ("unregistered-service",".github.workflows.ci","app/service.py") for r in relations))
            self.assertEqual(read_json(w.draft_dir(rid,"controls")/"api-response.json")["response"],raw)

    def test_unknown_or_unscoped_targets_fail(self):
        with self.assertRaisesRegex(EvidenceError,"unknown or non-business"):
            validate_control_scope({"id":"control","target_ids":["unknown"]},{"function"},{"component"})
        with self.assertRaisesRegex(EvidenceError,"unknown or non-technical"):
            validate_control_scope({"id":"control","target_ids":["function"],"technical_target_ids":["unknown"]},{"function"},{"component"})
        with self.assertRaisesRegex(EvidenceError,"at least one supported target"):
            validate_control_scope({"id":"control","target_ids":[]},{"function"},{"component"})
        validate_control_scope({"id":"control","target_ids":[],"technical_target_ids":["component"]},{"function"},{"component"})

    def test_unregistered_only_control_retained_without_claiming_scope(self):
        row={"id":"control","target_ids":[],"technical_target_ids":[],
             "unresolved_targets":[{"target_id":"unknown","proposed_field":"technical_target_ids"}],
             "limitations":["Technical scope requires investigation."]}
        validate_control_scope(row,{"function"},{"component"})
        row["unresolved_targets"][0]["target_id"]="component"
        with self.assertRaisesRegex(EvidenceError,"Supported control target"):
            validate_control_scope(row,{"function"},{"component"})

    def test_workflow_review_preserves_original_and_rejects_fabrication(self):
        fixture=test_workflow.WorkflowTests("test_end_to_end_and_evidence_revision")
        fixture.setUp()
        self.addCleanup(fixture.doCleanups)
        rid=fixture.index()["run_id"]
        fixture.finish(rid,stop_before_controls=True)
        with Workflow(fixture.config) as w:
            discovery=copy.deepcopy(w.functions(rid))
            workflow=discovery["workflows"][0]
            workflow["function_ids"].append("unregistered-function")
            original=copy.deepcopy(workflow)
            discovery["workflows"].append({**copy.deepcopy(workflow),"id":"unlinked-flow","agent_ids":["not-registered"]})
            index=w.current(rid)
            # Validate against real fixture anchors using the workflow validator.
            class RefVerifier:
                def check(self, ref): pass
            v=RefVerifier()
            review=reconcile_workflow_scope(discovery)
            self.assertEqual((review["narrowed"],review["quarantined"]),(1,1))
            self.assertEqual(discovery["workflow_scope_review"][0]["original_nomination"],original)
            self.assertEqual(discovery["workflows"][0]["function_ids"],["draft"])
            self.assertFalse(validate_topology(discovery,index,v))
            discovery["workflow_scope_review"][0]["original_nomination"]["function_ids"]=["draft"]
            with self.assertRaisesRegex(EvidenceError,"no incompatibility"):
                validate_topology(discovery,index,v)
