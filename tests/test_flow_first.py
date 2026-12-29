"""Offline flow-first risk/mapping and recipient-bound underwriting export."""
import copy
import json
from pathlib import Path
import unittest
import zipfile
from unittest.mock import patch

from risk_evidence import assessment, disclosure, underwriting, information_request
from risk_evidence.api_runner import run_stage, RequestBudget
from risk_evidence.api_provider import ProviderHTTPError
from risk_evidence.contracts import EvidenceError, read_json, validate, canonical, digest, dump, schema, stable_id
from risk_evidence.flow_risk import MODE, MAPPING_UNAVAILABLE
from risk_evidence.workflow import Workflow
from test_api_runner import response
import test_workflow

class FlowProvider:
    name="test"
    def __init__(self, bad_mapping=False):
        self.calls=[]
        self.bad_mapping=bad_mapping
    def request(self,payload):
        self.calls.append(payload)
        content=payload["input"][0]["content"]
        if isinstance(content,list):
            assert len(content)==1 and content[0]["type"]=="input_text"
            content=content[0]["text"]
        data=json.loads(content)
        if "excerpts" in data:
            assert "criteria" not in data and "tools" not in payload
            return response({"risks":[{"key":"simulated-success","title":"Simulated success can be misinterpreted",
                "function_ids":["draft"],"action_ids":["sim-send"],"workflow_ids":["draft-flow"],"control_ids":["local-only"],
                "control_assessments":[{"control_id":"local-only","action_id":"sim-send","purpose":"prevent",
                    "applicability":"conditional","enforcement":"conditional","conditions":"Only on the simulation route.",
                    "rationale":"Local return cannot confirm delivery.","source_refs":[data["excerpts"][0]["ref"]]}],
                "steps":["Accept draft text","Return text instead of sending"],"observation":"The tool returns text; no send is implemented.",
                "conditional_consequence":"If treated as a delivery confirmation, a user could rely on an unsent message.",
                "source_refs":[data["excerpts"][0]["ref"]],"follow_up":"Supply delivery reconciliation or the approved simulation mandate.",
                "review_priority":"high","underwriting":{
                    "classification":"source_supported_failure_hypothesis",
                    "basis":"A response presented as delivery can contradict the source implementation.",
                    "materiality_question":"Which approved communications depend on actual delivery?"}}],"limitations":["Synthetic source fixture only."]})
        assert "criteria" in data and "excerpts" not in data and "tools" not in payload
        return response({"mappings":[{"key":"simulated-success","signals":[
            {"signal_id":"invalid" if self.bad_mapping else "Q07.outputs","rationale":"Output success needs confirmation."},
            {"signal_id":"Q01.autonomous_actions","rationale":"Clarify the real effect of the tool."}]}]})

class FlowFirstTests(unittest.TestCase):
    def setUp(self):
        self.fixture=test_workflow.WorkflowTests("test_end_to_end_and_evidence_revision")
        self.fixture.setUp();self.addCleanup(self.fixture.doCleanups)
        self.config=self.fixture.config
        self.rid=self.fixture.index()["run_id"]
        self.fixture.finish(self.rid,stop_before_evidence=True)

    def test_control_only_citations_join_risk_sources_in_stable_order(self):
        from risk_evidence.flow_risk import _check_risks
        from risk_evidence.control_assessment import commit_links
        payload={"input":[{"content":json.dumps({"excerpts":[{"ref":"S1"}]})}]}
        raw=json.loads(FlowProvider().request(payload)["output"][0]["content"][0]["text"])
        risk=raw["risks"][0]
        link=risk["control_assessments"][0]
        link["source_refs"]=["S3","S1"]
        risk["control_assessments"].append(dict(link,purpose="detect",source_refs=["S2","S3"]))
        inputs=({"functions":[{"id":"draft"}],"workflows":[{"id":"draft-flow"}]},
                {"actions":[{"id":"sim-send","function_ids":["draft"],"workflow_ids":["draft-flow"]}]},
                {"controls":[{"id":"local-only"}]},{"S1":{},"S2":{},"S3":{}})
        invalid=copy.deepcopy(raw)
        invalid["risks"][0]["control_assessments"][0]["source_refs"]=["S999"]
        with self.assertRaisesRegex(EvidenceError,"outside the supplied source context"):
            _check_risks(invalid,*inputs)
        result=_check_risks(raw,*inputs)
        self.assertEqual(risk["source_refs"],["S1","S3","S2"])
        self.assertEqual([l["source_positions"] for l in commit_links(risk)],[[2,1],[3,2]])
        self.assertEqual(_check_risks(copy.deepcopy(result),*inputs),result)

    def test_bounded_flow_pass_and_shareable_projection(self):
        provider=FlowProvider(); budget=RequestBudget(2,500_000)
        with Workflow(self.config) as w:
            result=run_stage(w,self.rid,"evidence",model="fake",provider=provider,profile="light",shared_budget=budget,allow_partial=True)
            self.assertFalse(result["validation"]["complete"])
            self.assertEqual(result["api"]["requests"],2)
            self.assertEqual(len(provider.calls),2)
            self.assertEqual(result["api"]["evidence_reconciliation"]["risk_scenarios"],1)
            committed=w.commit(self.rid,"evidence",True)
            self.assertEqual(committed["status"],"incomplete")
            self.assertEqual(committed["coverage_gaps"][0]["code"],"bounded_light_profile")
            self.assertEqual(committed["coverage_gaps"][0]["criterion_links"],2)
            self.assertEqual(w.seal(self.rid,True)["status"],"provisional")
            doc,_,_=assessment.load_bundle(assessment.baseline(w,self.rid))
            self.assertEqual(doc["analysis_mode"],MODE)
            self.assertEqual(len(doc["evidence"]),1)
            self.assertEqual(len(doc["findings"]),2)
            self.assertTrue(all(f["finding"]["inspection_state"]=="not_inspected" for f in doc["findings"]))
            self.assertIn("relevance links only",w.report(self.rid))
            brief=underwriting.project(doc)
            self.assertIn("Simulated success",underwriting.render(brief))
            request=information_request.document(brief)
            self.assertEqual(len(request["requests"]),len(information_request.BASELINE)+1)
            specific=request["requests"][-1]
            self.assertEqual(specific["risk_ids"],[brief["risks"][0]["id"]])
            self.assertIn("Supply delivery reconciliation or the approved simulation mandate.",specific["question"])
            self.assertIn("Which approved communications depend on actual delivery?",specific["question"])
            self.assertEqual(specific["scope"],"deployment_and_business")
            self.assertEqual(brief["schema_version"],"1.5")
            link=brief["risks"][0]["control_assessments"][0]
            self.assertEqual(link["scope_ids"],["sim-send"])
            self.assertEqual(link["source_positions"],[1])
            self.assertIn("Only on the simulation route.",underwriting.render(brief))
            self.assertIn("Control assessment by risk",underwriting.render(brief))
            self.assertEqual(brief["evidence_quality"]["recognized_report_count"],0)
            self.assertEqual(request["schema_version"],"1.1")
            self.assertEqual(specific["function_names"],[f["name"] for f in brief["functions"] if f["id"] in specific["function_ids"]])
            self.assertIn("Evidence confidence",underwriting.render(brief))
            self.assertEqual(brief["risks"][0]["exposure_confidence"]["score"],0)
            self.assertEqual(brief["risks"][0]["underwriting"]["classification"],"source_supported_failure_hypothesis")
            self.assertEqual(brief["risks"][0]["underwriting"]["materiality_state"],"not_established")
            historical=copy.deepcopy(doc)
            historical["evidence"][0]["record"]["attributes"]["flow_risk"].pop("underwriting")
            historical["evidence"][0]["record"]["attributes"]["flow_risk"].pop("control_assessments")
            earlier=underwriting.project(historical)
            self.assertEqual(earlier["risks"][0]["control_assessments"][0]["confidence"],0)
            self.assertEqual(earlier["risks"][0]["underwriting"]["classification"],"underwriting_inquiry")
            self.assertEqual(earlier["risks"][0]["underwriting"]["classification_method"],"conservative_default")
            self.assertIn("insurance materiality not established",underwriting.render(earlier))
            self.assertTrue(specific["related_questions"])
            self.assertTrue(all(x["finding_ids"] for x in specific["related_questions"]))
            rendered = underwriting.render(brief)
            self.assertIn("## Deployment questions", rendered)
            for key in ("deployment-permissions", "deployment-approval", "deployment-stop", "deployment-control-verification"):
                request_id = stable_id(doc["system_id"], "information-request", key)
                question = next(r["question"] for r in brief["requests"] if r["id"] == request_id)
                self.assertIn(question, rendered)
            self.assertIn("## Information request", rendered)
            # An unmapped risk still needs a targeted request; do not infer an
            # assessment question relationship from overlapping terms.
            risk=copy.deepcopy(brief["risks"][0]);risk["triggered_criteria"]=[]
            unmapped=information_request.build(doc,[risk],brief["functions"])
            self.assertEqual(unmapped[-1]["risk_ids"],[risk["id"]])
            self.assertEqual(unmapped[-1]["related_questions"],[])
            self.assertEqual(len(information_request.build(doc,[],brief["functions"])),len(information_request.BASELINE))
            package=disclosure.prepare_brief(w,self.rid,"Test insurer",True)
            reviewed=disclosure.review(w,package["package_id"])
            # A reviewed portable package includes checked review artifacts and offline HTML.
            from risk_evidence.automated_review import required_claims
            def fake_review(_w, _rid, payload, **kwargs):
                return {"schema_version":"1.0", "assessment_id":payload["assessment_id"],
                        "assessment_sha256":digest(canonical(payload)), "created_at":"2026-01-01",
                        "provider":"mock", "requested_model":"mock", "actual_models":["mock"],
                        "requests":1, "source_reads":1, "sources":[], "warnings":["Review needs attention"],
                        "items":[{"workflow_id":wf["id"],"claim_id":cid,"status":"inconclusive",
                                  "rationale":"Check source", "human_action":"Confirm in deployment"}
                                 for wf in payload["workflows"] for cid in sorted(required_claims(payload,wf["id"]))]}
            with patch("risk_evidence.automated_review.run", fake_review):
                reviewed_package=disclosure.prepare_brief(w,self.rid,"Test insurer",True,portable=True,automated_review=True)
            disclosure.review(w,reviewed_package["package_id"])
            with zipfile.ZipFile(reviewed_package["draft"]) as z:
                self.assertTrue({"index.html","review.md","review.json"} <= set(z.namelist()))
                self.assertIn(b"Confirm in deployment",z.read("index.html"))
                self.assertIn(b"Only on the simulation route.",z.read("index.html"))
                self.assertIn(b"Review needs attention",z.read("review.md"))
            def fake_v11(_w, _rid, payload, **kwargs):
                data=fake_review(_w,_rid,payload,**kwargs)
                data['schema_version']='1.1'
                data['items']=[{**row,'source_refs':[],'issue_key':'','issue_title':'',
                                'evidence_ids':sorted(kwargs['evidence_links'].get(row['claim_id'],[]))} for row in data['items']]
                return data
            with patch('risk_evidence.automated_review.run',fake_v11):
                package_v11=disclosure.prepare_brief(w,self.rid,'Test insurer',True,portable=True,automated_review=True)
            disclosure.review(w,package_v11['package_id'])
            with zipfile.ZipFile(package_v11['draft']) as z:
                self.assertIn(b'Automated review:',z.read('brief.md'))
                self.assertIn(b'Human review queue',z.read('review.md'))
                reconciliation=json.loads(z.read('reconciled-assessment.json'))
                self.assertTrue(all(x['human_review']=='required' and x['source_review_status']=='not_reviewed' for x in reconciliation['records']))
                self.assertIn('reconciled-assessment.schema.json',z.namelist())
                reviewed_data=json.loads(z.read('review.json'))
                self.assertTrue(any(i['evidence_ids'] for i in reviewed_data['items']))
            # Existing packages retain their exact rendered bytes across layout changes.
            from risk_evidence.brief_render_legacy import render_original, render_compact
            for old_renderer in (render_original, render_compact):
                legacy=copy.deepcopy(reviewed["payload"])
                legacy["schema_version"]="1.4"
                for control in legacy["controls"]:
                    control.pop("technical_target_ids")
                    control.pop("unresolved_target_count")
                for risk in legacy["risks"]:
                    risk.pop("control_assessments")
                with patch("risk_evidence.underwriting.render", old_renderer), patch("risk_evidence.underwriting.project",return_value=legacy):
                    old_package=disclosure.prepare_brief(w,self.rid,"Test insurer",True)
                self.assertEqual(disclosure.review(w,old_package["package_id"])["payload"]["run_id"],self.rid)
            from risk_evidence.utility_report import markdown_utility
            display=markdown_utility("export","Review package",reviewed)
            self.assertIn("# Disclosure review",display)
            self.assertIn("## Business functions and workflows",display)
            self.assertIn("Pending human approval",display)
            self.assertIn(underwriting.render(reviewed["payload"]).rstrip(),display)
            self.assertNotIn("Recorded values for this section",display)
            self.assertNotIn("###### agent_ids",display)
            self.assertIn(package["draft"],display)
            self.assertEqual(len(reviewed["payload"]["risks"]),1)
            with zipfile.ZipFile(package["draft"]) as z:
                self.assertIn("information-request.md",z.namelist())
                self.assertIn("information-request.schema.json",z.namelist())
                self.assertEqual(json.loads(z.read("information-request.json")),information_request.document(reviewed["payload"]))
            self.assertTrue(reviewed["payload"]["risks"][0]["proof"][0]["locations"])
            self.assertEqual(brief["risks"][0]["confidence"],reviewed["payload"]["risks"][0]["confidence"])
            self.assertTrue(reviewed["payload"]["capabilities"][0]["source_locations"])
            self.assertFalse(brief["capabilities"][0]["source_locations"])
            self.assertNotIn('"excerpt":',json.dumps(reviewed["payload"]))
            with self.assertRaisesRegex(EvidenceError,"approval"):disclosure.generate(w,package["package_id"])
            disclosure._record_approval(w,package["package_id"],"test reviewer",package["sha256"])
            result=disclosure.generate(w,package["package_id"])
            self.assertFalse(result["transmitted"])
            self.assertTrue(Path(result["path"]).is_file())
            # Review already prepared v1.1 packages against their exact preserved
            # schema and legacy rendering rather than silently upgrading them.
            prior=copy.deepcopy(reviewed["payload"]);prior["schema_version"]="1.1"
            for key in ("confidence_rubric","function_assessments","evidence_quality"):prior.pop(key,None)
            for key in ("functions","agents","workflows","capabilities","controls","risks"):
                for row in prior[key]:
                    row.pop("confidence");row.pop("source_locations",None)
                    if key=="controls":
                        row.pop("technical_target_ids")
                        row.pop("unresolved_target_count")
                    if key=="agents":row.pop("description",None)
                    if key=="capabilities":
                        row.pop("target",None);row.pop("agent_ids",None)
                    if key=="risks":
                        row.pop("underwriting");row.pop("exposure_confidence");row.pop("control_assessments")
            for row in prior["requests"]:row.pop("function_names")
            validate("underwriting-brief-v1.1",prior)
            old_id="pkg-"+"a"*32
            directory=disclosure.packet_dir(w,old_id);directory.mkdir()
            old_zip=directory/"draft.zip";request=information_request.document(prior)
            with zipfile.ZipFile(old_zip,"w") as z:
                z.writestr("brief.md",underwriting.render(prior))
                z.writestr("assessment.json",canonical(prior)+b"\n")
                z.writestr("underwriting-brief.schema.json",canonical(schema("underwriting-brief-v1.1"))+b"\n")
                z.writestr("information-request.md",information_request.render(request))
                z.writestr("information-request.json",canonical(request)+b"\n")
                z.writestr("information-request.schema.json",canonical(schema("information-request-v1.0"))+b"\n")
            dump(directory/"draft-manifest.json",{"package_id":old_id,"run_id":self.rid,
                 "recipient":prior["recipient"],"sha256":digest(old_zip.read_bytes()),"level":"underwriting_brief"})
            self.assertEqual(disclosure.review(w,old_id)["payload"]["schema_version"],"1.1")
            # Verify a mapping cannot be turned into a positive clause finding.
            bad=copy.deepcopy(doc);bad["findings"][0]["finding"]["status"]="found_but_not_tested"
            with self.assertRaises(EvidenceError):assessment._validate_doc(bad)

    def test_request_state_is_target_specific(self):
        q={"id":"question","finding_ids":["one","two"],"state":"partially_answered"}
        claims=[{"question_id":"question","finding_ids":["one"],"stance":"information"}]
        answered=information_request._question_refs([q],{"one"},claims=claims)
        unanswered=information_request._question_refs([q],{"two"},claims=claims)
        self.assertEqual(answered[0]["state"],"answered_unverified")
        self.assertEqual(unanswered[0]["state"],"open")
        self.assertEqual(information_request._state(answered),"review_prior_response")
        self.assertEqual(information_request._state(unanswered),"open")

    def test_risk_checkpoint_reused_after_mapping_failure(self):
        provider=FlowProvider(True)
        with Workflow(self.config) as w:
            with self.assertRaisesRegex(EvidenceError,"mapped insurer criterion"):
                run_stage(w,self.rid,"evidence",model="fake",provider=provider,profile="light",allow_partial=True)
            self.assertEqual(w.registry.stage(self.rid,"evidence")["status"],"running")
            retry=FlowProvider()
            run_stage(w,self.rid,"evidence",model="fake",provider=retry,profile="light",allow_partial=True)
            self.assertEqual(len(retry.calls),1)
            self.assertIn("criteria",json.loads(retry.calls[0]["input"][0]["content"][0]["text"]))

    def test_mapping_input_rejection_preserves_risk_and_request(self):
        provider=FlowProvider(True)
        with Workflow(self.config) as w:
            # Create the risk checkpoint with the old one-shot failure behavior.
            with self.assertRaisesRegex(EvidenceError,"mapped insurer criterion"):
                run_stage(w,self.rid,"evidence",model="fake",provider=provider,profile="light",allow_partial=True)
            retry=FlowProvider()
            failure=ProviderHTTPError("HTTP 400",400,diagnostics={
                "provider_error_type":"invalid_request_error","provider_error_param":"input"})
            with patch.object(retry,"request",side_effect=failure) as call:
                result=run_stage(w,self.rid,"evidence",model="fake",provider=retry,profile="light",allow_partial=True)
                self.assertEqual(call.call_count,1)
                content=call.call_args.args[0]["input"][0]["content"]
                self.assertEqual(content[0]["type"],"input_text")
                self.assertIn("criteria",json.loads(content[0]["text"]))
            self.assertEqual(result["api"]["evidence_reconciliation"]["criteria_mapping_state"],"unavailable")
            self.assertFalse(result["validation"]["complete"])
            committed=w.commit(self.rid,"evidence",True)
            self.assertIn("criteria_mapping_unavailable",[g["code"] for g in committed["coverage_gaps"]])
            self.assertEqual(w.seal(self.rid,True)["status"],"provisional")
            doc,_,_=assessment.load_bundle(assessment.baseline(w,self.rid))
            self.assertEqual(len(doc["evidence"]),1)
            self.assertEqual(doc["findings"],[])
            risk=doc["evidence"][0]["record"]["attributes"]["flow_risk"]
            self.assertEqual(risk["criteria_mapping_state"],"unavailable")
            self.assertEqual(risk["triggered_signals"],[])
            self.assertIn(MAPPING_UNAVAILABLE,doc["flow_limitations"])
            brief=underwriting.project(doc)
            self.assertIn("Criteria mapping unavailable",underwriting.render(brief))
            self.assertEqual(len(information_request.document(brief)["requests"]),len(information_request.BASELINE)+1)
            package=disclosure.prepare_brief(w,self.rid,"Test insurer",True)
            self.assertIn(MAPPING_UNAVAILABLE,disclosure.review(w,package["package_id"])["payload"]["limitations"])
            bad=copy.deepcopy(doc)
            bad["flow_limitations"].remove(MAPPING_UNAVAILABLE)
            with self.assertRaisesRegex(EvidenceError,"Unavailable criteria mapping"):
                assessment._validate_doc(bad)
