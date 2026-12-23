"""Offline API runner tests: never access a real credential or network."""
import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from contextlib import redirect_stdout, redirect_stderr
from io import StringIO
from risk_evidence.api_provider import api_environment, dotenv_values, OpenAIProvider, OpenRouterProvider, make_provider, model_selection
from urllib.error import HTTPError
from io import BytesIO
from risk_evidence import __version__
from risk_evidence.api_runner import run_stage, Session, SourceReader
from risk_evidence.cli import main
from risk_evidence.contracts import EvidenceError, read_json, artifact_versions, producer_code_sha256, versioned_artifact
from risk_evidence.index_stage import build_index
from risk_evidence.systems import init_system
from risk_evidence.workflow import Workflow, semantic_hash


def response(data):
    return {"status":"completed","model":"fake-model-1","usage":{"input_tokens":10,"output_tokens":5,"total_tokens":15},"output":[{"type":"message","content":[{"type":"output_text","text":json.dumps(data)}]}]}


class FakeProvider:
    name="test"
    def __init__(self):self.payloads=[]
    def request(self,payload):
        self.payloads.append(payload)
        context=json.loads(payload["input"][0]["content"])
        return response({"notes":[{"chunk_id":p["chunk_id"],"status":"interpreted","summary":"Inspected static source","dependencies":[],"limitations":[]} for p in context["chunks"]]})


class ApiRunnerTests(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory();self.addCleanup(tmp.cleanup)
        self.root=Path(tmp.name).resolve();self.repo=self.root/"repo";self.repo.mkdir()
        (self.repo/"README.md").write_text("# Assistant\nDrafts messages.\n")
        (self.repo/"main.py").write_text("def draft():\n    return 'hello'\n")
        self.home=self.root/"home";self.home.mkdir()
        self.cwd=self.root/"cwd";self.cwd.mkdir()
        self.config=init_system("sample","Sample",[self.repo],self.root/"state")["config"]
        self.rid=build_index(self.config)["run_id"]
        for monkey in (patch("pathlib.Path.home",return_value=self.home),patch("pathlib.Path.cwd",return_value=self.cwd),patch.dict(os.environ,{},clear=True)):
            monkey.start();self.addCleanup(monkey.stop)

    def test_dotenv_precedence_and_no_source_dotenv(self):
        global_dir=self.home/".risk-evidence";global_dir.mkdir()
        (global_dir/".env").write_text("OPENAI_API_KEY=global\nOPENAI_MODEL=global-model\n")
        (self.cwd/".env").write_text('export OPENAI_API_KEY="local" # comment\nUNRELATED=$(never_run)\n')
        (self.repo/".env").write_text("OPENAI_API_KEY=source\n")
        config={"repositories":[{"path":str(self.repo)}]}
        self.assertEqual(api_environment(config),{"OPENAI_API_KEY":"local","OPENAI_MODEL":"global-model"})
        with patch.dict(os.environ,{"OPENAI_API_KEY":"env"}):self.assertEqual(api_environment(config)["OPENAI_API_KEY"],"env")
        with patch("pathlib.Path.cwd",return_value=self.repo):self.assertEqual(api_environment(config)["OPENAI_API_KEY"],"global")
        self.assertEqual(dotenv_values(self.cwd/".env")["UNRELATED"],"$(never_run)")

    def test_semantic_adopts_empty_begin_and_commits(self):
        provider=FakeProvider()
        with Workflow(self.config) as w:
            w.begin(self.rid,"semantic")
            generated=run_stage(w,self.rid,"semantic",model="chosen",provider=provider)
            self.assertTrue(generated["validation"]["complete"])
            record=w.registry.stage(self.rid,"semantic")
            self.assertEqual(record["status"],"running")
            self.assertEqual(record["harness"],"api:test")
            self.assertEqual(record["model"],"chosen")
            docs=w.stage_documents(self.rid,"semantic",record)
            self.assertEqual(len(docs["semantic-index.json"]["files"]),2)
            self.assertFalse(provider.payloads[0]["store"])
            self.assertEqual(generated["api"]["usage"]["total_tokens"],15)
            accepted=w.commit(self.rid,"semantic")
            self.assertIn("api-run.json",accepted["artifacts"])
            self.assertEqual(read_json(w.artifact(accepted["artifacts"]["api-run.json"]))["actual_models"],["fake-model-1"])

    def test_semantic_dependency_strings_normalize_against_index(self):
        provider=FakeProvider()
        def shorthand(payload):
            context=json.loads(payload["input"][0]["content"])
            catalog=context["source_catalog"]
            rows=[]
            for chunk in context["chunks"]:
                other=next(f for f in catalog if f["path"]!=chunk["source"]["path"])
                own=next(f for f in catalog if f["path"]==chunk["source"]["path"])
                rows.append({"chunk_id":chunk["chunk_id"],"status":"interpreted","summary":"Source reviewed","dependencies":[other["reference_id"],own["reference_id"]],"limitations":[]})
            return response({"notes":rows})
        with Workflow(self.config) as w,patch.object(provider,"request",side_effect=shorthand):
            result=run_stage(w,self.rid,"semantic",model="fake",provider=provider)
            self.assertTrue(result["validation"]["complete"])
            doc=w.stage_documents(self.rid,"semantic",w.registry.stage(self.rid,"semantic"))["semantic-index.json"]
            for row in doc["files"]:
                self.assertEqual(len(row["dependencies"]),1)
                self.assertEqual(set(row["dependencies"][0]),{"source_id","path","content_hash"})
                self.assertNotEqual(row["dependencies"][0]["path"],row["source"]["path"])
            self.assertEqual(doc["tool_version"],__version__)
            self.assertEqual(doc["producer_code_sha256"],producer_code_sha256())
            w.commit(self.rid,"semantic")

    def test_unresolved_dependencies_make_valid_partial_draft(self):
        provider=FakeProvider()
        def wrong_hash(payload):
            context=json.loads(payload["input"][0]["content"])
            return response({"notes":[{"chunk_id":p["chunk_id"],"status":"interpreted","summary":"Source reviewed","dependencies":[p["source"]["source_id"]+":"+p["source"]["path"]+"@"+"0"*64],"limitations":[]} for p in context["chunks"]]})
        with Workflow(self.config) as w,patch.object(provider,"request",side_effect=wrong_hash):
            result=run_stage(w,self.rid,"semantic",model="fake",provider=provider)
            self.assertFalse(result["validation"]["complete"])
            doc=w.stage_documents(self.rid,"semantic",w.registry.stage(self.rid,"semantic"))["semantic-index.json"]
            self.assertTrue(all(row["status"]=="inconclusive" and not row["dependencies"] and row["limitations"] for row in doc["files"]))

    def test_version_metadata_preserves_evidence_revision_identity(self):
        record={"schema_version":"1.0","id":"ev-example","claim":"A control exists"}
        self.assertEqual(semantic_hash(record),semantic_hash(versioned_artifact(record)))
        self.assertIsNone(artifact_versions(record)["tool_version"])
        with Workflow(self.config) as w:
            for ref in w.get_stage(self.rid,"index")["artifacts"].values():
                meta=artifact_versions(read_json(w.artifact(ref)))
                self.assertEqual(meta["schema_version"],"1.0")
                self.assertEqual(meta["tool_version"],__version__)
                self.assertEqual(meta["producer_code_sha256"],producer_code_sha256())

    def test_cli_api_generation_and_validation(self):
        provider=FakeProvider()
        with patch("risk_evidence.api_runner.make_provider",return_value=provider),patch.dict(os.environ,{"OPENAI_API_KEY":"local-test","OPENAI_MODEL":"fake"}):
            out,err=StringIO(),StringIO()
            with redirect_stdout(out),redirect_stderr(err):code=main(["stage","run","semantic","--config",self.config,"--format","json"])
        self.assertEqual(code,0,err.getvalue());d=json.loads(out.getvalue());self.assertTrue(d["validation"]["complete"])
        self.assertEqual(d["status"],"running");self.assertIn("api",d)
        self.assertNotIn("local-test",json.dumps(provider.payloads))

    def test_secret_source_withheld_partial_and_no_commit(self):
        secret="sk-proj-"+"a"*35
        (self.repo/"main.py").write_text(f"# {secret}\n")
        self.rid=build_index(self.config)["run_id"]
        provider=FakeProvider()
        with Workflow(self.config) as w:
            result=run_stage(w,self.rid,"semantic",model="fake",provider=provider)
            self.assertFalse(result["validation"]["complete"])
            self.assertNotIn(secret,json.dumps(provider.payloads))
            with self.assertRaisesRegex(EvidenceError,"incomplete"):w.commit(self.rid,"semantic")

    def test_missing_prerequisite_and_provider_failure(self):
        provider=FakeProvider()
        with Workflow(self.config) as w:
            with self.assertRaisesRegex(EvidenceError,"Prerequisite"):run_stage(w,self.rid,"discover",provider=provider)
            self.assertEqual(provider.payloads,[])
            with patch.object(provider,"request",return_value={"status":"incomplete"}):
                with self.assertRaisesRegex(EvidenceError,"incomplete"):run_stage(w,self.rid,"semantic",model="fake",provider=provider)
            doc=w.stage_documents(self.rid,"semantic",w.registry.stage(self.rid,"semantic"))["semantic-index.json"]
            self.assertTrue(all(r["status"]=="not_inspected" for r in doc["files"]))
            with self.assertRaisesRegex(EvidenceError,"API execution metadata is missing|incomplete"):w.commit(self.rid,"semantic")

    def test_model_list_and_sanitized_404(self):
        provider=OpenAIProvider("fake-key")
        with patch.object(provider,"_call",return_value={"data":[{"id":"gpt-5.6-terra"},{"id":"other"}]}) as call:
            self.assertEqual(provider.models(),["gpt-5.6-terra","other"])
            call.assert_called_once_with("models")
        raw=json.dumps({"error":{"code":"model_not_found","message":"secret raw provider message"}}).encode()
        with patch.object(provider.opener,"open",side_effect=HTTPError("https://api.openai.com/v1/responses",404,"not found",{},BytesIO(raw))):
            with self.assertRaisesRegex(EvidenceError,"model_not_found.*gpt-5.6-terra") as caught:provider.request({"model":"gpt-5.6-terra"})
            self.assertNotIn("secret raw",str(caught.exception))

    def test_openrouter_routing_and_model_precedence(self):
        config={"analysis":{"execution":{"provider":"openai","model":"direct"},"models":{"semantic":{"provider":"openrouter","model":"openai/custom"},"discover":"map"}}}
        self.assertEqual(model_selection(config,"semantic"),("openrouter","openai/custom"))
        self.assertEqual(model_selection(config,"semantic",provider="openai"),("openai","direct"))
        self.assertEqual(model_selection(config,"discover",env={"OPENAI_MODEL":"env"}),("openai","map"))
        self.assertEqual(model_selection(config,"discover",provider="openrouter",env={"OPENROUTER_MODEL":"author/slug"}),("openrouter","author/slug"))
        provider=make_provider("openrouter",{"OPENAI_API_KEY":"wrong-key","OPENROUTER_API_KEY":"right-key"})
        self.assertIsInstance(provider,OpenRouterProvider)
        self.assertEqual(provider.base_url,"https://openrouter.ai/api/v1/")
        self.assertEqual(provider._key,"right-key")
        with patch.object(provider,"_call",return_value=response({"ok":True})) as call:
            provider.request({"model":"openai/custom","store":False})
            payload=call.call_args.args[1]
            self.assertEqual(payload["provider"],{"require_parameters":True,"data_collection":"deny","allow_fallbacks":False})
            self.assertFalse(payload["store"])
            self.assertNotIn("right-key",json.dumps(payload))
        (self.cwd/".env").write_text("OPENROUTER_API_KEY=router-local\nOPENROUTER_MODEL=author/slug\n")
        self.assertEqual(api_environment({"repositories":[{"path":str(self.repo)}]})["OPENROUTER_API_KEY"],"router-local")

    def test_discovery_inherits_committed_model_and_retries_pristine_draft(self):
        provider=FakeProvider()
        with Workflow(self.config) as w:
            with self.assertRaisesRegex(EvidenceError,"No model configured"):
                run_stage(w,self.rid,"semantic",provider=provider)
            self.assertIsNone(w.registry.stage(self.rid,"semantic"))
            run_stage(w,self.rid,"semantic",model="gpt-5.6-terra",provider=provider)
            w.commit(self.rid,"semantic")
            w.begin(self.rid,"discover",harness="api:test",model="gpt-5")
            def incomplete_discovery(payload):
                self.assertEqual(payload["model"],"gpt-5.6-terra")
                context=json.loads(payload["input"][0]["content"])
                draft=context["draft_templates"]
                draft["function-discovery.json"]["limitations"]=["Fixture did not attempt discovery"]
                return response(draft)
            with patch.object(provider,"request",side_effect=incomplete_discovery):
                result=run_stage(w,self.rid,"discover",provider=provider)
            self.assertEqual(result["api"]["requested_model"],"gpt-5.6-terra")
            self.assertEqual(w.registry.stage(self.rid,"semantic")["status"],"complete")
            self.assertEqual(w.registry.stage(self.rid,"discover")["model"],"gpt-5.6-terra")
            with self.assertRaisesRegex(EvidenceError,"Resume with the original"):
                run_stage(w,self.rid,"discover",model="other",provider=provider)

    def test_retry_untouched_failed_semantic_with_different_model(self):
        provider=FakeProvider()
        with Workflow(self.config) as w:
            with patch.object(provider,"request",return_value={"status":"incomplete"}):
                with self.assertRaises(EvidenceError):run_stage(w,self.rid,"semantic",model="first",provider=provider)
            result=run_stage(w,self.rid,"semantic",model="gpt-5.6-terra",provider=provider)
            self.assertTrue(result["validation"]["complete"])
            self.assertEqual(w.registry.stage(self.rid,"semantic")["model"],"gpt-5.6-terra")

    def test_discovery_reconciles_all_92_omitted_structural_candidates(self):
        # A genuinely deterministic 92-candidate source census. Model responses
        # are mocked; this tests coverage mechanics, not interpretation quality.
        (self.repo/"main.py").write_text("def task():\n"+"".join("    send_message()\n" for _ in range(92)))
        self.rid=build_index(self.config)["run_id"]
        provider=FakeProvider()
        with Workflow(self.config) as w:
            run_stage(w,self.rid,"semantic",model="fake",provider=provider);w.commit(self.rid,"semantic")
            expected=w.initial_stage_documents(self.rid,"discover",w.index(self.rid))["function-discovery.json"]["candidates"]
            self.assertEqual(len(expected),92)
            def discovery_response(payload):
                context=json.loads(payload["input"][0]["content"])
                if "draft_templates" in context:
                    docs=context["draft_templates"];doc=docs["function-discovery.json"]
                    ref=expected[0]["sources"][0];repo=ref["source_id"]
                    doc.update(functions=[{"id":"mail","name":"Mail","description":"Send messages","repository_ids":[repo],"sources":[ref]}],agents=[{"id":"agent","name":"Agent","description":"Email helper","kind":"agent","repository_ids":[repo],"function_ids":["mail"],"sources":[ref]}],workflows=[{"id":"flow","name":"Flow","description":"Draft workflow","agent_ids":["agent"],"function_ids":["mail"],"sources":[ref]}],candidates=[],limitations=[])
                    for row in doc["perspectives"]:row.update(status="complete",rationale="Mock source review",sources=[ref])
                    doc["entities"]=[{"id":"entity.agent","type":"agent","name":"Agent","repository_ids":[repo]},{"id":"entity.main_graph","type":"agent","name":"Main graph","repository_ids":[repo]}]
                    return response(doc)  # Model returns a direct document, not a filename envelope.
                if "nominations" in context:
                    self.assertEqual([r["id"] for r in context["nominations"]],["entity.main_graph"])
                    return response({"resolutions":[{"entity_id":"entity.main_graph","disposition":"alias","target_id":"agent","rationale":"Mock source shows same graph","sources":[expected[0]["sources"][0]]}]})
                return response({"dispositions":[{"id":r["id"],"disposition":"mapped","function_ids":["mail"],"rationale":"Mock candidate mapping"} for r in context["candidates"]]})
            with patch.object(provider,"request",side_effect=discovery_response):result=run_stage(w,self.rid,"discover",provider=provider)
            self.assertTrue(result["validation"]["complete"])
            self.assertEqual(result["api"]["candidate_reconciliation"]["initial_missing"],92)
            self.assertEqual(result["api"]["candidate_reconciliation"]["unresolved_after_reconciliation"],0)
            self.assertEqual(result["api"]["topology_reconciliation"]["aliases"],2)
            self.assertEqual(result["api"]["topology_reconciliation"]["unresolved"],0)
            doc=w.stage_documents(self.rid,"discover",w.registry.stage(self.rid,"discover"))["function-discovery.json"]
            self.assertEqual(doc["entities"],[])
            self.assertEqual({r["nomination"]["id"] for r in doc["topology_review"]},{"entity.agent","entity.main_graph"})
            actual=w.stage_documents(self.rid,"discover",w.registry.stage(self.rid,"discover"))["function-discovery.json"]["candidates"]
            self.assertEqual({x["id"]:x["sources"] for x in expected},{x["id"]:x["sources"] for x in actual})
            w.commit(self.rid,"discover")
            # Save a valid model interpretation whose sink citations are broader
            # than the exact index anchors. Reproduce the former failure, then
            # retry from its checkpoint with no new model requests.
            raw=w.initial_stage_documents(self.rid,"actions",w.index(self.rid))["action-inventory.json"]
            self.assertEqual(len(raw["sinks"]),92)
            for row in raw["sinks"]:
                ref=row["sources"][0]
                row.update(disposition="excluded",rationale="Mock source review",
                           sources=[{k:v for k,v in ref.items() if k not in ("line_start","line_end")}])
            for row in raw["function_coverage"]+raw["workflow_coverage"]:
                row.update(status="no_actions",rationale="Mock review")
            with patch.object(provider,"request",return_value=response(raw)),patch("risk_evidence.api_runner.reconcile_action_sinks",return_value={}):
                with self.assertRaisesRegex(EvidenceError,"Action sink must retain original source anchor"):
                    run_stage(w,self.rid,"actions",provider=provider)
            with self.assertRaisesRegex(EvidenceError,"API execution metadata is missing"):
                w.commit(self.rid,"actions")
            from risk_evidence.inspection import inspect_stage
            self.assertEqual(inspect_stage(w,self.rid,"actions")["api_status"],"not_accepted")
            with self.assertRaisesRegex(EvidenceError,"API execution metadata is missing"):
                inspect_stage(w,self.rid,"actions",validating=True)
            with patch.object(provider,"request",side_effect=AssertionError("Unexpected new API request")) as request:
                recovered=run_stage(w,self.rid,"actions",provider=provider)
                request.assert_not_called()
            self.assertTrue(recovered["validation"]["complete"])
            self.assertEqual(recovered["api"]["action_sink_reconciliation"],{"indexed_sinks":92,"anchors_restored":92,"omitted_sinks":0})
            self.assertEqual(recovered["api"]["reused_primary_response_usage"]["total_tokens"],15)
            accepted=w.commit(self.rid,"actions")
            self.assertIn("api-run.json",accepted["artifacts"])

    def test_invalid_envelope_checkpoint_reuses_primary_on_retry(self):
        provider=FakeProvider()
        with Workflow(self.config) as w:
            run_stage(w,self.rid,"semantic",model="fake",provider=provider);w.commit(self.rid,"semantic")
            # First paid response has an unrecognized wrapper; the repair fails.
            raw={"unexpected_wrapper":{"analysis":"fixture"}}
            with patch.object(provider,"request",side_effect=[response(raw),{"status":"incomplete"}]) as request:
                with self.assertRaisesRegex(EvidenceError,"Unvalidated response saved"):
                    run_stage(w,self.rid,"discover",provider=provider)
                self.assertEqual(request.call_count,2)
            checkpoint=w.draft_dir(self.rid,"discover")/"api-response.json"
            self.assertEqual(read_json(checkpoint)["response"],raw)
            self.assertFalse((checkpoint.parent/"api-run.json").exists())
            template=w.initial_stage_documents(self.rid,"discover",w.index(self.rid))["function-discovery.json"]
            template["limitations"]=["No business functions in mock"]
            # Retry only the format repair, not the primary discovery.
            with patch.object(provider,"request",return_value=response({"business_discovery":template})) as request:
                result=run_stage(w,self.rid,"discover",provider=provider)
                self.assertEqual(request.call_count,1)
                self.assertIn("unvalidated_output",json.loads(request.call_args.args[0]["input"][0]["content"]))
            self.assertFalse(result["validation"]["complete"])
            self.assertEqual(result["api"]["output_normalization"],"format_repair")
            self.assertEqual(result["api"]["reused_primary_response_usage"]["total_tokens"],15)

    def test_debug_stack_trace_opt_in(self):
        for debug in ([],["--debug"]):
            err=StringIO()
            with redirect_stdout(StringIO()),redirect_stderr(err):
                code=main(["stage","validate","discover","--config",self.config,*debug])
            self.assertEqual(code,1)
            self.assertEqual("Traceback (most recent call last)" in err.getvalue(),bool(debug))
            self.assertIn("Stage not started",err.getvalue())

    def test_tool_scope_and_budget(self):
        with Workflow(self.config) as w:
            reader=SourceReader(w.index(self.rid),w.config)
            ref=reader.catalog[0]
            self.assertIn("error",reader.read({"source_id":ref["source_id"],"path":"../.env","start_line":1}))
            self.assertIn("lines",reader.read({"source_id":ref["source_id"],"path":ref["path"],"start_line":1}))
            provider=FakeProvider()
            with self.assertRaisesRegex(EvidenceError,"budget"):Session(provider,"fake",max_input_chars=1).generate("test",{})
            self.assertEqual(provider.payloads,[])
            with patch.object(provider,"request",side_effect=[{"status":"completed","output":[{"type":"function_call","name":"read_source","call_id":"call1","arguments":json.dumps({"source_id":ref["source_id"],"path":ref["path"],"start_line":1})}]}, response({"ok":True})]) as req:
                self.assertEqual(Session(provider,"fake").generate("test",{},reader),{"ok":True})
                self.assertIn("function_call_output",json.dumps(req.call_args.args[0]["input"]))

if __name__=="__main__":unittest.main()
