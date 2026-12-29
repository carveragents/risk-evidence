"""Offline API runner tests: never access a real credential or network."""
import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from contextlib import redirect_stdout, redirect_stderr
from io import StringIO
from risk_evidence.api_provider import api_environment, dotenv_values, OpenAIProvider, OpenRouterProvider, make_provider, model_selection, ProviderRequestError, ProviderHTTPError
from risk_evidence.api_diagnostics import RequestLog
from urllib.error import HTTPError
from io import BytesIO
from risk_evidence import __version__
from risk_evidence.api_runner import run_stage, Session, SourceReader
from risk_evidence.cli import main
from risk_evidence.contracts import EvidenceError, read_json, artifact_versions, producer_code_sha256, versioned_artifact
from risk_evidence.index_stage import build_index
from risk_evidence.systems import init_system, configure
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

    def test_control_hash_omission_requires_verified_index_and_range(self):
        from risk_evidence.api_output import restore_control_hashes
        with Workflow(self.config) as w:
            reader=SourceReader(w.index(self.rid),w.config)
            ref=next(r for r in reader.catalog if r["path"]=="main.py")
            ref={**reader.dependency(ref),"line_start":1,"line_end":2}
            sha=ref["content_hash"]
            short={**ref,"content_hash":sha[:40]+sha[43:]}
            for group in ("controls","function_coverage"):
                original=[{"sources":[short]}]
                doc={group:original}
                self.assertEqual(restore_control_hashes(doc,reader),[{"location":group+"[0].sources[0]","omitted_chars":3}])
                self.assertEqual(doc[group][0]["sources"],[ref])
                self.assertEqual(original[0]["sources"],[short])
            for override in ({"path":"missing"},{"source_id":"wrong"},{"content_hash":"0"*61},{"content_hash":"0"*64}):
                self.assertEqual(restore_control_hashes({"controls":[{"sources":[{**short,**override}]}]},reader),[])
            with self.assertRaisesRegex(EvidenceError,"line range"):
                restore_control_hashes({"controls":[{"sources":[{**short,"line_end":999}]}]},reader)

    def test_ontology_review_and_pinned_discovery(self):
        from risk_evidence.ontology import bound_version
        with Workflow(self.config) as w:
            run_stage(w,self.rid,"semantic",model="chosen",provider=FakeProvider())
            w.commit(self.rid,"semantic")

        def cli(*args, error=None):
            out,err=StringIO(),StringIO()
            with redirect_stdout(out),redirect_stderr(err):
                code=main(["ontology","--config",str(self.config),"--format","json",*args])
            if error:
                self.assertNotEqual(code,0)
                self.assertIn(error,err.getvalue())
            else:
                self.assertEqual(code,0,err.getvalue())
                return json.loads(out.getvalue())

        def generate(payload):
            context=json.loads(payload["input"][0]["content"])
            self.assertIn("domain ontology",payload["instructions"])
            source=next(r for r in context["source_catalog"] if r["path"]=="main.py")
            ref={"reference_id":source["reference_id"],"line_start":1,"line_end":2,
                 "evidence_type":"IMPLEMENTATION","explanation":"Draft returns text"}
            concept={"key":"draft","type":"ACTION","canonical_name":"Draft message",
                     "definition":"Produce draft text","aliases":[],"evidence_status":"IMPLEMENTED","evidence":[ref]}
            self.assertTrue(source["reference_id"].startswith("REF_"))
            notes={"ambiguities":[],"contradictions":[],"limitations":[context["phase"],source["reference_id"]+" line 1"]}
            if context["phase"]=="relationships":
                self.assertEqual(context["concept_inventory"],[concept])
                return response(dict(notes,relationships=[],unmapped_evidence=[]))
            return response(dict(notes,concepts=[concept]))

        provider=FakeProvider()
        def truncated(payload):
            if json.loads(payload["input"][0]["content"])["phase"]=="relationships":
                return {"status":"incomplete","incomplete_details":{"reason":"max_output_tokens"},
                        "usage":{"output_tokens":16000},"output":[]}
            return generate(payload)
        with patch("risk_evidence.api_provider.make_provider",return_value=provider),patch.object(provider,"request",side_effect=truncated):
            cli("extract","--model","mock",error="max_output_tokens")
            self.assertEqual(cli("history"),[])
        with patch("risk_evidence.api_provider.make_provider",return_value=provider),patch.object(provider,"request",side_effect=generate):
            first=cli("extract","--model","mock")
        self.assertEqual(first["state"],"DRAFT")
        self.assertIn(":main.py@",first["payload"]["graph"]["limitations"][1])
        self.assertEqual(first["payload"]["graph"]["limitations"][::2],["concepts","relationships"])
        self.assertIn(":main.py@",first["payload"]["graph"]["concepts"][0]["evidence"][0]["reference_id"])
        screen=StringIO()
        with redirect_stdout(screen):
            self.assertEqual(main(["ontology","show","--config",str(self.config),"--concept","draft"]),0)
        self.assertIn("Draft message",screen.getvalue())
        self.assertIn("main.py:1-2",screen.getvalue())
        self.assertIn("Ontology v1",screen.getvalue())
        review=["--reviewer","Reviewer","--reason","Checked source"]
        cli("approve","--version","1",*review,error="review first")
        cli("review","--version","1",*review)
        cli("approve","--version","1",*review)
        with Workflow(self.config) as w:
            w.begin(self.rid,"discover")
            hint=read_json(w.draft_dir(self.rid,"discover")/"prior-snapshot-hint.json")
            self.assertEqual(hint["approved_ontology"]["version"],1)
        graph=json.loads(json.dumps(first["payload"]["graph"]))
        path=self.root/"edit.json"
        def submit(error=None):
            path.write_text(json.dumps(graph))
            return cli("extract","--file",str(path),error=error)
        c=graph["concepts"][0]
        graph["concepts"].append(dict(c,key="other"))
        submit("Duplicate concept")
        graph["concepts"].pop()
        graph["relationships"]=[dict(source="draft",relationship="PRODUCES",target="missing",evidence=c["evidence"])]
        submit("endpoints")
        graph["relationships"]=[]
        c["evidence"][0]["line_end"]=99
        submit("line range")
        c["evidence"][0]["line_end"]=2
        graph["contradictions"]=["Disputed effect"]
        submit()
        cli("review","--version","2",*review)
        cli("approve","--version","2",*review,error="Resolve conflicts")
        cli("reject","--version","2",*review)
        graph["contradictions"]=[]
        c["canonical_name"]="Compose message"
        updated=submit()
        self.assertEqual(updated["payload"]["ids"],first["payload"]["ids"])
        self.assertEqual(cli("compare","--version","1","--other","3")["MODIFY"],["draft"])
        cli("review","--version","3",*review)
        cli("approve","--version","3",*review)
        self.assertEqual(cli("show","--version","1")["payload"],first["payload"])
        self.assertEqual([r["state"] for r in cli("history")],["APPROVED","REJECTED","SUPERSEDED"])
        with Workflow(self.config) as w:
            self.assertEqual(bound_version(w.registry.db,self.rid),1)
            def discover(payload):
                ctx=json.loads(payload["input"][0]["content"])
                self.assertEqual(ctx["prior_snapshot_hint"]["approved_ontology"]["version"],1)
                doc=ctx["draft_templates"]["function-discovery.json"]
                doc["ontology_mapping"]={"version":1,"links":[]}
                doc["limitations"]=["No business outcomes in mock"]
                return response(doc)
            with patch.object(provider,"request",side_effect=discover):
                result=run_stage(w,self.rid,"discover",model="chosen",provider=provider,allow_partial=True)
            self.assertEqual(result["api"]["ontology_version"],1)

    def test_scan_ontology_selection_order(self):
        from risk_evidence.ontology import ensure_scan_input
        with Workflow(self.config) as w:
            db=w.registry.db
            for version,state in enumerate(("APPROVED","IN_REVIEW","DRAFT"),1):
                db.execute("INSERT INTO ontology_versions(version,run_id,created,payload) VALUES (?,?,'today','{}')",
                           (version,self.rid))
                if state!="DRAFT":
                    db.execute("INSERT INTO ontology_events(version,state,reviewer,reason,created) VALUES (?,?,'r','test','today')",
                               (version,state))
            self.assertEqual(ensure_scan_input(w,self.rid,None),(1,"APPROVED","reusing"))
            self.assertEqual(ensure_scan_input(w,self.rid,None),(1,"APPROVED","resuming"))
            db.execute("DELETE FROM ontology_events WHERE version=1")
            new=build_index(self.config)["run_id"]
            self.assertEqual(ensure_scan_input(w,new,None),(2,"IN_REVIEW","reusing"))

    def test_scan_generates_then_reuses_candidate_without_approval(self):
        from risk_evidence.scan import scan
        from risk_evidence.ontology import latest, scan_input
        provider=FakeProvider()
        def generate(payload):
            context=json.loads(payload["input"][0]["content"])
            if "chunks" in context:
                return FakeProvider().request(payload)
            if "schema" in context:
                if context["phase"]=="relationships":
                    return response({"relationships":[],"ambiguities":[],"contradictions":[],"limitations":[],"unmapped_evidence":[]})
                source=next(r for r in context["source_catalog"] if r["path"]=="main.py")
                ref={"reference_id":source["reference_id"],"evidence_type":"IMPLEMENTATION","explanation":"Draft returns text"}
                return response({"concepts":[{"key":"draft","type":"ACTION","canonical_name":"Draft message",
                    "definition":"Produce text","aliases":[],"evidence_status":"IMPLEMENTED","evidence":[ref]}],
                    "ambiguities":[],"contradictions":[],"limitations":[]})
            self.assertIn("candidate_ontology",context["prior_snapshot_hint"])
            self.assertNotIn("approved_ontology",context["prior_snapshot_hint"])
            self.assertEqual(context["prior_snapshot_hint"]["candidate_ontology"]["version"],1)
            raise EvidenceError("stop after ontology")
        with patch("risk_evidence.api_provider.make_provider",return_value=provider), \
             patch("risk_evidence.api_runner.make_provider",return_value=provider), \
             patch.object(provider,"request",side_effect=generate) as requests:
            second=build_index(self.config)["run_id"]
            for rid in (self.rid,self.rid,second):
                with self.assertRaisesRegex(EvidenceError,"stop after ontology"):
                    scan(self.config,run_id=rid,profile="light",model="mock",allow_partial=True,retries=0)
                with Workflow(self.config) as w:
                    self.assertIsNone(latest(w.registry.db))
                    self.assertEqual(scan_input(w.registry.db,rid)["version"],1)
            from risk_evidence.assessment_execution import _events
            with Workflow(self.config) as w:
                original=[e for e in _events(w,self.rid) if e["stage"]=="ontology"]
                reused=[e for e in _events(w,second) if e["stage"]=="ontology"]
                self.assertEqual(sum(e["event"]=="response_received" for e in original),2)
                self.assertEqual([e["event"] for e in reused],["ontology_selected"])
            contexts=[json.loads(call.args[0]["input"][0]["content"]) for call in requests.call_args_list]
            self.assertEqual(sum("schema" in c for c in contexts),2)
        with Workflow(self.config) as w:
            from risk_evidence.ontology import ensure_scan_input
            db=w.registry.db
            db.execute("INSERT INTO ontology_events(version,state,reviewer,reason,created) VALUES (1,'REJECTED','a','test','today')")
            third=build_index(self.config)["run_id"]
            with patch("risk_evidence.ontology.extract",side_effect=EvidenceError("fresh extraction")):
                with self.assertRaisesRegex(EvidenceError,"fresh extraction"):
                    ensure_scan_input(w,third,None)

    def test_ontology_reuses_matching_closed_runs_without_reopening(self):
        from risk_evidence.ontology import source_index
        with Workflow(self.config) as w:
            for status in ("provisional", "sealed"):
                w.registry.db.execute("UPDATE runs SET status=? WHERE id=?", (status,self.rid))
                before = w.registry.run(self.rid)
                self.assertEqual(source_index(w,self.rid),w.index(self.rid))
                self.assertEqual(before,w.registry.run(self.rid))
            (self.repo/"main.py").write_text("changed")
            with self.assertRaisesRegex(EvidenceError,"stale"):
                source_index(w,self.rid)
            self.assertEqual(before,w.registry.run(self.rid))

    def test_ontology_mapping_integrity(self):
        from risk_evidence.ontology import check_mapping
        approved={"version":1,"concepts":[{"id":"concept-mail","type":"BUSINESS_FUNCTION"}]}
        link={"group":"functions","node_id":"mail","concept_ids":["concept-mail"],"rationale":"Mail service"}
        doc={"functions":[{"id":"mail"}],"agents":[],"workflows":[],
             "ontology_mapping":{"version":1,"links":[link]}}
        check_mapping(doc,approved)
        link["concept_ids"]=["unknown"]
        with self.assertRaisesRegex(EvidenceError,"incompatible"):
            check_mapping(doc,approved)
        doc["ontology_mapping"]["links"]=[]
        with self.assertRaisesRegex(EvidenceError,"Missing discovery"):
            check_mapping(doc,approved)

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
        with patch("risk_evidence.api_runner.make_provider",return_value=provider) as factory,patch.dict(os.environ,{"OPENAI_API_KEY":"local-test","OPENAI_MODEL":"fake"}):
            out,err=StringIO(),StringIO()
            with redirect_stdout(out),redirect_stderr(err):code=main(["stage","run","semantic","--config",self.config,"--format","json","--show-provider-error"])
            self.assertTrue(factory.call_args.kwargs["show_provider_error"])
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

    def test_incomplete_response_diagnostics_are_private_and_resumable(self):
        provider=FakeProvider()
        with Workflow(self.config) as w:
            failed={"status":"incomplete","incomplete_details":{"reason":"max_output_tokens"},
                    "usage":{"input_tokens":100,"output_tokens":16000,"total_tokens":16100},
                    "output":[{"type":"message","content":[{"type":"output_text","text":"private model output"}]}]}
            with patch.object(provider,"request",return_value=failed):
                with self.assertRaisesRegex(EvidenceError,"max_output_tokens.*output_tokens=16000.*--max-output-tokens"):
                    run_stage(w,self.rid,"semantic",model="fake",provider=provider)
            path=w.draft_dir(self.rid,"semantic")/"api-requests.jsonl"
            rows=[json.loads(line) for line in path.read_text().splitlines()]
            self.assertEqual([r["event"] for r in rows],["request_started","response_received"])
            self.assertEqual(rows[-1]["incomplete_reason"],"max_output_tokens")
            self.assertEqual(rows[-1]["usage"]["total_tokens"],16100)
            self.assertNotIn("private model output",path.read_text())
            self.assertEqual(path.stat().st_mode & 0o777,0o600)
            self.assertFalse((path.parent/"api-run.json").exists())
            run_stage(w,self.rid,"semantic",model="fake",provider=provider,max_output_tokens=32000)
            rows=[json.loads(line) for line in path.read_text().splitlines()]
            self.assertEqual(len(rows),4)
            self.assertNotEqual(rows[0]["invocation"],rows[-1]["invocation"])
            self.assertEqual(rows[-1]["status"],"completed")

    def test_failed_response_does_not_echo_provider_messages(self):
        provider=FakeProvider()
        for result,reason in (({"status":"failed","error":{"code":"server_error","message":"private provider message"}},"server_error"),
                              ({"status":"incomplete","incomplete_details":{"reason":"content_filter"}},"content_filter"),
                              ({"status":"failed","error":{"code":"private provider message"}},"unknown")):
            with patch.object(provider,"request",return_value=result):
                with self.assertRaisesRegex(EvidenceError,reason) as caught:Session(provider,"fake").generate("test",{})
                self.assertNotIn("private provider message",str(caught.exception))

    def test_json_mode_explicitly_requests_json_inside_input_messages(self):
        # Reproduce the provider's input validation. The analysis context
        # intentionally contains no incidental mention of the output format.
        provider=FakeProvider()
        context={"risks":[{"title":"Stale approval"}],"criteria":[{"id":"Q03"}]}
        def enforce(payload):
            texts=[]
            for message in payload["input"]:
                if message.get("role")!="user":continue
                value=message["content"]
                texts.extend([value] if isinstance(value,str) else
                             [part["text"] for part in value if part.get("type")=="input_text"])
            self.assertTrue(any("json" in value.lower() for value in texts),
                            "JSON-mode request must contain JSON in an input message")
            self.assertTrue(any("insurance due diligence" in value for value in texts))
            self.assertEqual(json.loads(texts[0]),context)
            return response({"ok":True})
        with patch.object(provider,"request",side_effect=enforce) as request:
            for typed in (False,True):
                self.assertEqual(Session(provider,"fake").generate("Map criteria.",context,typed_input=typed),{"ok":True})
            self.assertEqual(request.call_count,2)

    def test_transport_retry_is_bounded_logged_and_budgeted(self):
        provider=FakeProvider()
        log=RequestLog(self.root/"requests.jsonl")
        session=Session(provider,"fake",request_log=log,retries=2)
        transient=ProviderRequestError("network failed",kind="timeout",retryable=True)
        throttled=ProviderHTTPError("rate limited",429,retryable=True,retry_after=12)
        with patch.object(provider,"request",side_effect=[transient,throttled,response({"ok":True})]) as call, patch("risk_evidence.api_runner.sleep") as wait:
            self.assertEqual(session.fork().generate("test",{}),{"ok":True})
            self.assertEqual(call.call_count,3)
            self.assertEqual(call.call_args_list[0],call.call_args_list[1])
            self.assertEqual(call.call_args_list[1],call.call_args_list[2])
            self.assertEqual(wait.call_count,2)
            self.assertGreaterEqual(wait.call_args_list[1].args[0],12)
        self.assertEqual(session.requests,3)
        self.assertEqual(session.budget.retry_attempts,2)
        rows=[json.loads(line) for line in log.path.read_text().splitlines()]
        self.assertEqual([r["event"] for r in rows],["request_started","request_error","retry_scheduled","request_started","request_error","retry_scheduled","request_started","response_received"])
        self.assertEqual([r["attempt"] for r in rows if r["event"]=="request_started"],[1,2,3])
        self.assertEqual(sum(r["input_bytes"] for r in rows if r["event"]=="request_started"),session.input_chars)

    def test_retry_stops_at_limit_and_never_retries_permanent_failures(self):
        provider=FakeProvider()
        transient=ProviderHTTPError("HTTP 520",520,retryable=True)
        cases=[(Session(provider,"fake",retries=1),transient,2,"520"),
               (Session(provider,"fake",retries=0),transient,1,"520"),
               (Session(provider,"fake",retries=2,max_requests=1),transient,1,"budget"),
               (Session(provider,"fake",retries=2),ProviderHTTPError("quota",429),1,"quota"),
               (Session(provider,"fake",retries=2),ProviderHTTPError("HTTP 429",429,retryable=True,retry_after=120),1,"longer than 60 seconds")]
        for session,failure,count,match in cases:
            with patch.object(provider,"request",side_effect=failure) as call,patch("risk_evidence.api_runner.sleep"):
                with self.assertRaisesRegex(EvidenceError,match):session.generate("test",{})
                self.assertEqual(call.call_count,count)

    def test_provider_classifies_retryability(self):
        provider=OpenAIProvider("fake-key")
        for status,code,retryable in ((520,"unknown",True),(429,"rate_limit_exceeded",True),(429,"insufficient_quota",False),(401,"invalid_api_key",False),(404,"model_not_found",False)):
            raw=json.dumps({"error":{"code":code}}).encode()
            failure=HTTPError("https://api.openai.com/v1/responses",status,"error",{"Retry-After":"3"},BytesIO(raw))
            with patch.object(provider.opener,"open",side_effect=failure):
                with self.assertRaises(ProviderHTTPError) as caught:provider.request({"model":"fake"})
            self.assertEqual(caught.exception.retryable,retryable)
            self.assertEqual(caught.exception.retry_after,3)
        with patch.object(provider.opener,"open",side_effect=TimeoutError()):
            with self.assertRaises(ProviderRequestError) as caught:provider.request({"model":"fake"})
        self.assertTrue(caught.exception.retryable)
        self.assertEqual(caught.exception.kind,"timeout")
        with patch.object(provider.opener,"open",return_value=BytesIO(b"not json")):
            with self.assertRaises(ProviderRequestError) as caught:provider.request({"model":"fake"})
        self.assertTrue(caught.exception.retryable)
        self.assertEqual(caught.exception.kind,"invalid_http_json")

    def test_model_list_and_sanitized_404(self):
        provider=OpenAIProvider("fake-key")
        with patch.object(provider,"_call",return_value={"data":[{"id":"gpt-5.6-terra"},{"id":"other"}]}) as call:
            self.assertEqual(provider.models(),["gpt-5.6-terra","other"])
            call.assert_called_once_with("models")
        raw=json.dumps({"error":{"code":"model_not_found","message":"secret raw provider message"}}).encode()
        with patch.object(provider.opener,"open",side_effect=HTTPError("https://api.openai.com/v1/responses",404,"not found",{},BytesIO(raw))):
            with self.assertRaisesRegex(EvidenceError,"model_not_found.*gpt-5.6-terra") as caught:provider.request({"model":"gpt-5.6-terra"})
            self.assertNotIn("secret raw",str(caught.exception))

    def test_http_400_logs_only_safe_diagnostics(self):
        provider=OpenAIProvider("fake-key")
        log=RequestLog(self.root/"http-errors.jsonl")
        session=Session(provider,"fake",request_log=log)
        request_id="req_0123456789abcdef0123456789abcdef"
        raw=json.dumps({"error":{"code":"invalid_value","type":"invalid_request_error","param":"text.format",
                                  "message":"private raw provider message"}}).encode()
        failure=HTTPError("https://api.openai.com/v1/responses",400,"bad request",{"x-request-id":request_id},BytesIO(raw))
        with patch.object(provider.opener,"open",side_effect=failure) as call:
            with self.assertRaisesRegex(EvidenceError,"HTTP 400.*invalid_value.*param=text.format") as caught:
                session.generate("test",{})
            self.assertEqual(call.call_count,1)
        row=json.loads(log.path.read_text().splitlines()[-1])
        self.assertEqual(row["provider_error_code"],"invalid_value")
        self.assertEqual(row["provider_error_type"],"invalid_request_error")
        self.assertEqual(row["provider_error_param"],"text.format")
        self.assertEqual(row["provider_request_id"],request_id)
        self.assertFalse(row["retryable"])
        self.assertNotIn("private raw provider message",str(caught.exception)+log.path.read_text())
        raw=json.dumps({"error":{"code":"private-code","type":"private-type","param":"private-param"}}).encode()
        failure=HTTPError("https://api.openai.com/v1/responses",400,"bad request",{"x-request-id":"private-id"},BytesIO(raw))
        with patch.object(provider.opener,"open",side_effect=failure):
            with self.assertRaisesRegex(EvidenceError,"unknown") as caught:
                session.generate("test",{})
        self.assertNotIn("private-",str(caught.exception)+log.path.read_text())

    def test_opt_in_provider_error_is_terminal_only_and_redacted(self):
        log=RequestLog(self.root/"provider-message.jsonl")
        raw=json.dumps({"error":{"type":"invalid_request_error","param":"input",
                                  "message":"Provider rejected input. Private source detail. fake-key\u001b[31m\nnext line."}}).encode()
        for enabled in (False,True):
            provider=OpenAIProvider("fake-key",show_provider_error=enabled).fork()
            self.assertEqual(provider.show_provider_error,enabled)
            failure=HTTPError("https://api.openai.com/v1/responses",400,"bad request",{},BytesIO(raw))
            terminal=StringIO()
            with patch.object(provider.opener,"open",side_effect=failure),redirect_stderr(terminal):
                with self.assertRaises(ProviderHTTPError) as caught:
                    Session(provider,"fake",request_log=log).generate("test",{})
            self.assertNotIn("Private source detail",str(caught.exception)+log.path.read_text())
            self.assertNotIn("fake-key",terminal.getvalue())
            self.assertNotIn("\u001b",terminal.getvalue())
            if enabled:
                self.assertIn("Provider rejected input. Private source detail.",terminal.getvalue())
                self.assertIn("[redacted]",terminal.getvalue())
                self.assertIn(r"\u001b",terminal.getvalue())
            else:self.assertEqual(terminal.getvalue(),"")

    def test_provider_error_display_for_failed_response_and_policy_error(self):
        provider=OpenAIProvider("fake-key",show_provider_error=True)
        log=RequestLog(self.root/"failed-response-message.jsonl")
        terminal=StringIO()
        raw=json.dumps({"status":"failed","error":{"code":"server_error","message":"Detailed failure"}}).encode()
        with patch.object(provider.opener,"open",return_value=BytesIO(raw)),redirect_stderr(terminal):
            with self.assertRaisesRegex(EvidenceError,"server_error") as caught:
                Session(provider,"fake",request_log=log).generate("test",{})
        self.assertIn("Detailed failure",terminal.getvalue())
        self.assertNotIn("Detailed failure",str(caught.exception)+log.path.read_text())
        raw=json.dumps({"error":{"code":"content_policy_violation","message":"Policy rejection"}}).encode()
        failure=HTTPError("https://api.openai.com/v1/responses",503,"unavailable",{},BytesIO(raw))
        with patch.object(provider.opener,"open",side_effect=failure) as call,redirect_stderr(terminal):
            with self.assertRaises(ProviderHTTPError) as caught:
                Session(provider,"fake",request_log=log).generate("test",{})
        self.assertFalse(caught.exception.retryable)
        self.assertEqual(call.call_count,1)
        self.assertIn("Policy rejection",terminal.getvalue())
        self.assertNotIn("Policy rejection",log.path.read_text())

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
        # Explicitly opt out of the new-system default to exercise fallback.
        configure(self.config,"model","default","inherit")
        self.rid=build_index(self.config)["run_id"]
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

    def test_new_system_default_model_applies_to_all_api_stages(self):
        with Workflow(self.config) as w:
            for stage in ("semantic","discover","actions","controls","evidence"):
                self.assertEqual(model_selection(w.config,stage),("openai","gpt-6.1-terra"))
            result=run_stage(w,self.rid,"semantic",provider=FakeProvider())
            self.assertEqual(result["api"]["requested_model"],"gpt-6.1-terra")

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

    def test_excess_source_requests_are_deferred_not_discarded(self):
        with Workflow(self.config) as w:
            reader=SourceReader(w.index(self.rid),w.config)
            ref=reader.catalog[0]
            args=json.dumps({'source_id':ref['source_id'],'path':ref['path'],'start_line':1})
            calls=[{'type':'function_call','name':'read_source','call_id':f'call-{i}','arguments':args} for i in range(24)]
            provider=FakeProvider()
            with patch.object(provider,'request',side_effect=[{'status':'completed','output':calls},response({'ok':True})]) as request:
                self.assertEqual(Session(provider,'fake').generate('test',{},reader),{'ok':True})
            outputs=[x for x in request.call_args.args[0]['input'] if x.get('type')=='function_call_output']
            self.assertEqual(len(outputs),24)
            self.assertEqual(reader.reads,20)
            self.assertIn('limit reached',json.loads(outputs[-1]['output'])['error'])
            self.assertIn('lines',json.loads(outputs[0]['output']))

    def test_duplicate_or_unapproved_tool_calls_rejected(self):
        with Workflow(self.config) as w:
            reader=SourceReader(w.index(self.rid),w.config)
            provider=FakeProvider()
            calls=[{'type':'function_call','name':'read_source','call_id':'same','arguments':'{}'}]*2
            with patch.object(provider,'request',return_value={'status':'completed','output':calls}):
                with self.assertRaisesRegex(EvidenceError,'Duplicate tool call'):
                    Session(provider,'fake').generate('test',{},reader)
            calls=[{'type':'function_call','name':'other','call_id':'x','arguments':'{}'}]
            with patch.object(provider,'request',return_value={'status':'completed','output':calls}):
                with self.assertRaisesRegex(EvidenceError,'Unapproved tool'):
                    Session(provider,'fake').generate('test',{},reader)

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
