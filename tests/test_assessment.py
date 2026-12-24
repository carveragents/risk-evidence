"""Scoped assessment contract, offline refinement, provenance and CLI regression tests."""
import copy
import json
import unittest
from contextlib import redirect_stdout, redirect_stderr
from io import StringIO
from pathlib import Path
from unittest.mock import patch

from risk_evidence import assessment as a
from risk_evidence.cli import main
from risk_evidence.contracts import EvidenceError, digest, dump, read_json
from risk_evidence.workflow import Workflow
from risk_evidence.provenance import SourceVerifier
import test_workflow


class AssessmentTests(unittest.TestCase):
    def setUp(self):
        fixture = test_workflow.WorkflowTests("test_end_to_end_and_evidence_revision")
        fixture.setUp()
        self.addCleanup(fixture.doCleanups)
        self.fixture = fixture
        self.config = fixture.config
        self.rid = fixture.index()["run_id"]
        fixture.finish(self.rid)
        with Workflow(self.config, historical=True) as w:
            self.path = a.baseline(w, self.rid)
        self.doc, self.events, self.manifest = a.load_bundle(self.path)

    def cli(self, *args, status=0):
        out, err = StringIO(), StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            code = main(list(args))
        self.assertEqual(code,status,err.getvalue())
        return out.getvalue(),err.getvalue()

    def intake(self, scope, group="Q01", **updates):
        with Workflow(self.config, historical=True, readonly=True) as w:
            _,doc,_,_=a.select(w,self.rid)
        q=next(q for q in doc["open_questions"] if q["scope"]==scope and q["group"]==group)
        entry={"scope":scope,"kind":"qa","question_id":q["id"],"finding_ids":[q["finding_ids"][0]],
               "author":"Example owner","role":"Business or engineering owner","as_of":"2026-12-24",
               "statement":"Context is supplied for this example only.","stance":"information"}
        if scope=="deployment":
            entry.update(profile="example-service",environment="test",observed_version="example-revision")
        entry.update(updates)
        return {"schema_version":"2.0","system_id":doc["system_id"],"run_id":self.rid,"assessment_id":doc["assessment_id"],"entries":[entry]}

    def refine(self, intake, aid=None):
        path=self.fixture.root/"intake.json"
        dump(path,intake)
        with Workflow(self.config,historical=True) as w:
            return a.refine(w,self.rid,path,aid)

    def test_codebase_only_bundle_and_portable_validation(self):
        self.assertEqual([x["scope"] for x in self.doc["scope_summary"]],list(a.SCOPES))
        self.assertEqual([x["state"] for x in self.doc["scope_summary"]],["partially_assessed","not_provided","not_provided"])
        self.assertEqual(len(self.doc["findings"]),66)
        self.assertTrue(self.doc["sources"][0]["files"])
        self.assertTrue(self.doc["baseline_snapshot_sha256"])
        self.assertTrue(self.doc["ontology"]["capabilities"]["actions"])
        scenario=self.doc["capability_scenarios"][0]
        self.assertEqual(scenario["effect"],"simulation")
        self.assertIn("no live effect",scenario["conditional_consequence"])
        self.assertEqual(scenario["direct_control_refs"],["local-only"])
        self.assertEqual(self.doc["context_claims"],[])
        self.assertFalse(self.doc["disclosure_approved"])
        self.assertTrue(self.events)
        self.assertIn("Production deployment", (self.path/"reports/report.md").read_text())
        out,_=self.cli("assessment","validate","--path",str(self.path),"--format","json")
        self.assertTrue(json.loads(out)["valid"])
        out,_=self.cli("assessment","requests","--scope","business","--config",self.config,"--format","json")
        self.assertTrue(all(q["scope"]=="business" for q in json.loads(out)))

    def test_documents_qa_and_disputed_leader_review_preserve_baseline(self):
        original=(self.path/"assessment.json").read_bytes()
        baseline_manifest=(self.path/"manifest.json").read_bytes()
        deployment=self.intake("deployment",statement="Test trace records simulated action only.")
        attachment=self.fixture.root/"trace-redacted.json"
        attachment.write_text('{"test":"synthetic"}')
        deployment["entries"][0].update(kind="document",attachment=attachment.name,anchor="test",stance="information")
        first=self.refine(deployment)
        refined,events,_=a.load_bundle(first)
        self.assertEqual(refined["scope_summary"][1]["state"],"partially_assessed")
        self.assertEqual(refined["scope_summary"][2]["state"],"not_provided")
        self.assertEqual(refined["context_claims"][0]["attachment_ref"]["sha256"],digest(attachment.read_bytes()))
        self.assertNotIn("attachment",refined["context_claims"][0])
        self.assertEqual(refined["parent"]["manifest_sha256"],digest(baseline_manifest))
        self.assertEqual(refined["findings"],self.doc["findings"])
        business=self.intake("business",statement="A human must authorize external messages.")
        second=self.refine(business)
        review=self.intake("business",kind="review",stance="dispute",role="CTO",statement="Mandate needs clarification for automated reminders.")
        third=self.refine(review)
        latest,events,_=a.load_bundle(third)
        self.assertEqual(latest["scope_summary"][2]["state"],"partially_assessed")
        question=next(q for q in latest["open_questions"] if q["id"]==review["entries"][0]["question_id"])
        self.assertEqual(question["state"],"disputed")
        self.assertEqual(len(question["claim_ids"]),2)
        self.assertEqual(latest["findings"],self.doc["findings"])
        self.assertEqual((self.path/"assessment.json").read_bytes(),original)
        self.assertEqual((self.path/"manifest.json").read_bytes(),baseline_manifest)
        self.assertTrue(second.is_dir())
        self.assertEqual(events[-1]["event"],"context_intake")
        self.assertTrue(all(c["verification"]=="attributed_unverified" for c in latest["context_claims"]))
        self.assertIn("Environment: test", (third/"reports/report.md").read_text())
        self.assertIn("Mandate needs clarification",(third/"reports/report.md").read_text())
        out,_=self.cli("assessment","history","--config",self.config,"--format","json")
        self.assertEqual(len(json.loads(out)),4)
        with self.assertRaisesRegex(EvidenceError,"latest assessment"):
            self.refine(deployment,"baseline")

    def test_invalid_intake_rejected_and_no_new_revision(self):
        scope=self.intake("deployment")
        scope["entries"][0].pop("environment")
        with self.assertRaisesRegex(EvidenceError,"environment and profile"):
            self.refine(scope)
        wrong=self.intake("business",finding_ids=["invented-id"])
        with self.assertRaisesRegex(EvidenceError,"outside this question"):
            self.refine(wrong)
        invalid=self.intake("deployment",kind="document")
        with self.assertRaisesRegex(EvidenceError,"attachment"):
            self.refine(invalid)
        invalid=self.intake("business",as_of="2026-02-30")
        with self.assertRaisesRegex(EvidenceError,"date"):
            self.refine(invalid)
        wrong=self.intake("business")
        wrong["entries"][0]["verification"]="verified"
        with self.assertRaises(EvidenceError):
            self.refine(wrong)
        with Workflow(self.config,historical=True,readonly=True) as w:
            self.assertEqual(a.revision_paths(w,self.rid),[self.path])

    def test_tampered_artifact_rejected_and_semantic_linkage_validated(self):
        invalid=copy.deepcopy(self.doc)
        invalid["findings"][0]["scope"]="requires_scope_review"
        with self.assertRaisesRegex(EvidenceError,"scope mismatch"):
            a._validate_doc(invalid)
        invalid=copy.deepcopy(self.doc)
        invalid["open_questions"][0]["state"]="answered_unverified"
        with self.assertRaisesRegex(EvidenceError,"resolution state mismatch"):
            a._validate_doc(invalid)
        (self.path/"reports/report.md").write_text("tampered")
        with self.assertRaisesRegex(EvidenceError,"hash mismatch"):
            a.load_bundle(self.path)

    def test_template_requires_specific_question_and_finding(self):
        q=next(q for q in self.doc["open_questions"] if q["scope"]=="deployment")
        out,_=self.cli("assessment","template","--config",self.config,"--question",q["id"],"--finding",q["finding_ids"][0],"--format","json")
        template=json.loads(out)
        self.assertEqual(template["entries"][0]["environment"],"unknown")
        self.assertEqual(template["entries"][0]["statement"],"")
        with self.assertRaises(EvidenceError):
            self.refine(template)

    def test_scope_does_not_treat_runtime_or_company_deployment_statement_as_code(self):
        record=copy.deepcopy(self.doc["evidence"][0]["record"])
        repo_ids={s["id"] for s in self.doc["sources"]}
        self.assertEqual(a._origin_scope(record,repo_ids),"codebase")
        record["classification"]=["test_observed"]
        self.assertEqual(a._origin_scope(record,repo_ids),"requires_scope_review")
        f=copy.deepcopy(next(r["finding"] for r in self.doc["findings"] if r["finding"]["proof"]))
        f["proof"][0]["role"]="deployment"
        self.assertEqual(a._finding_scope(f,{record["id"]:"codebase"},repo_ids),"requires_scope_review")

    def test_external_scope_absence_is_not_a_source_coverage_failure(self):
        with Workflow(self.config,historical=True,readonly=True) as w:
            _,_,records,findings=w.snapshot(self.rid)
            verifier=SourceVerifier(w.index(self.rid),w.config)
            for row in findings["findings"]:
                if row["inspection_state"]=="not_inspected":
                    row["inspection_state"]="external_only"
                    row["finding"]="This signal requires supplied effective deployment information; source cannot establish it."
                    row["context"]["limitations"]=["No active deployment configuration supplied"]
            self.assertTrue(w.validate_evidence(self.rid,records,findings,verifier))
            findings["findings"][0]["inspection_state"]="not_inspected"
            self.assertFalse(w.validate_evidence(self.rid,records,findings,verifier))


if __name__=="__main__":
    unittest.main()
