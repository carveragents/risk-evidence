"""Offline evidence batching, scope repair and checkpoint tests."""
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
import json
from threading import Lock, Barrier
from risk_evidence.evidence_reconciliation import collect_evidence, restore_context, BATCH_SIZE
from risk_evidence.api_runner import atomic_doc, Session
from risk_evidence.api_output import normalize_stage_output
from risk_evidence.function_findings import validate_findings
from risk_evidence.contracts import ApiBudgetExceeded
from risk_evidence.evidence_context import compact_context, CONTEXT_VERSION
from test_function_findings import base, setup_found


class EvidenceReconciliationTests(unittest.TestCase):
    def test_compact_context_preserves_navigation_and_shared_controls(self):
        sources=[{"source_id":"repo","path":p,"content_hash":str(i)*64,"commit":"abc","text":True,"reference_id":"duplicated"} for i,p in enumerate(("agent.py","shared.py","other.py"),1)]
        funcs=[{"id":"f1","name":"First","description":"x"*1000,"sources":[sources[0]]},{"id":"f2","name":"Other","description":"y"*1000,"sources":[sources[2]]}]
        ctx={"source_catalog":sources,"system_inventory":{"entities":funcs},
             "insurer_catalog":{"groups":[{"taxonomy_category":"security","signals":[{"id":"Q04.a"}]},{"taxonomy_category":"risk_management","signals":[{"id":"Q05.b"}]}]},
             "prior_snapshot_hint":{"run_id":"old","evidence":[{"category":"security","identity_key":"shared-key","claim":"DO NOT SEND HISTORICAL CLAIM","sources":[sources[1]]},{"category":"risk_management","identity_key":"irrelevant-key"}]},
             "prerequisite_documents":{"semantic":{"semantic-index.json":{"files":[{"source":s,"dependencies":[sources[1]] if i==0 else [],"summary":"summary "*100,"status":"interpreted","limitations":[]} for i,s in enumerate(sources)]}},
             "discover":{"function-discovery.json":{"functions":funcs,"agents":[{"id":"a","function_ids":["f1","f2"],"sources":[sources[1]]}],"workflows":[{"id":"w","function_ids":["f1","f2"],"agent_ids":["a"],"sources":[sources[1]]}]}},
             "actions":{"action-inventory.json":{"actions":[{"id":"act","function_ids":["f1"],"workflow_ids":["w"],"sources":[sources[0]]}]}},
             "controls":{"control-inventory.json":{"controls":[{"id":"shared","target_ids":["act"],"signal_ids":["Q04.a"],"sources":[sources[1]]},{"id":"other","target_ids":["f2"],"signal_ids":["Q05.b"],"sources":[sources[2]]}]}}}}
        before=deepcopy(ctx)
        out=compact_context(ctx,[("f1","Q04.a")],{"test":[]})
        self.assertEqual(ctx,before)
        self.assertEqual([x["path"] for x in out["source_catalog"]],[s["path"] for s in sources])
        self.assertEqual([x["content_hash"] for x in out["source_catalog"]],[s["content_hash"] for s in sources])
        prior=out["prerequisite_documents"]
        self.assertEqual(prior["semantic"]["semantic-index.json"]["files"][0]["dependencies"],[{"file_ref":2}])
        self.assertEqual({c["id"] for c in prior["controls"]["control-inventory.json"]["controls"]},{"shared","other"})
        self.assertEqual(out["prior_snapshot_hint"]["identity_keys_by_category"],{"security":["shared-key"]})
        self.assertNotIn("DO NOT SEND HISTORICAL CLAIM",json.dumps(out))
        self.assertNotIn("irrelevant-key",json.dumps(out))
        self.assertEqual(len(prior["semantic"]["semantic-index.json"]["files"]),3)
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
            def collect(session,workers=1,checkpoint_dir=path):
                return collect_evidence(FakeWorkflow(),"run1",{"system_id":"demo","files":[]},original,None,
                    {},None,session,None,{"run_id":"run1"},checkpoint_dir,record,"api:test","fake",
                    normalize_stage_output,atomic_doc,lambda:"2026-12-23T00:00:00Z",workers=workers,reader_factory=lambda:None)
            class LimitedSession(MockSession):
                def generate(self,prompt,context,reader):
                    if self.calls:raise ApiBudgetExceeded("API invocation budget exceeded")
                    return super().generate(prompt,context,reader)
            limited=LimitedSession()
            with self.assertRaisesRegex(ApiBudgetExceeded,"1 evidence batch"):
                collect(limited)
            # Simulate an original paid checkpoint predating compact context.
            checkpoint=path/"api-evidence-batches.json"
            saved=json.loads(checkpoint.read_text()); entry=next(iter(saved["batches"].values()))
            for key in ("context_version","context_sha256","instructions_sha256","context_bytes"):entry.pop(key,None)
            checkpoint.write_text(json.dumps(saved))
            first=MockSession()
            result,stats=collect(first)
            self.assertEqual(len(result["function-findings.json"]["findings"]),132)
            self.assertEqual(stats["unresolved_findings"],132)
            self.assertEqual(sum(map(len,first.calls))+len(limited.calls[0]),132)
            self.assertEqual(stats["reused_batches"],1)
            self.assertEqual(stats["context_versions"]["legacy-context-3"],1)
            self.assertEqual(stats["context_versions"][CONTEXT_VERSION],len(first.calls))
            self.assertTrue(all(len(batch)<=BATCH_SIZE and len({f for f,_ in batch})==1 for batch in first.calls))
            second=MockSession()
            _,stats=collect(second)
            self.assertEqual(second.calls,[])
            self.assertEqual(stats["reused_batches"],len(first.calls)+1)

            # Ordinary synchronous provider calls must actually overlap, share
            # the invocation request cap, checkpoint each success, and resume
            # those exact batches without charging for them again.
            class ParallelProvider:
                def __init__(self):
                    self.calls=[];self.lock=Lock();self.barrier=Barrier(2);self.active=0;self.peak=0
                def request(self,payload):
                    context=json.loads(payload["input"][0]["content"])
                    with self.lock:
                        self.calls.append(context["requested_findings"])
                        ordinal=len(self.calls);self.active+=1;self.peak=max(self.peak,self.active)
                    try:
                        if ordinal<=2:self.barrier.wait(timeout=5)
                        sub=context["draft_templates"]["function-findings.json"]
                        result={"evidence.jsonl":[],"function-findings.json":{**sub,"findings":[]}}
                        return {"status":"completed","model":"fake","usage":{"input_tokens":7},"output":[{"type":"message","content":[{"type":"output_text","text":json.dumps(result)}]}]}
                    finally:
                        with self.lock:self.active-=1
            parallel_dir=path/"parallel";parallel_dir.mkdir()
            provider=ParallelProvider();limited=Session(provider,"fake",max_requests=3)
            with self.assertRaisesRegex(ApiBudgetExceeded,"3 evidence batch"):
                collect(limited,2,parallel_dir)
            self.assertEqual(provider.peak,2)
            self.assertEqual(limited.requests,3)
            self.assertEqual(limited.usage["input_tokens"],21)
            resumed=Session(provider,"fake")
            output,stats=collect(resumed,2,parallel_dir)
            self.assertEqual(stats["reused_batches"],3)
            self.assertEqual(stats["reused_batch_usage"]["input_tokens"],21)
            self.assertEqual(resumed.usage["input_tokens"],7*resumed.requests)
            self.assertEqual(len({tuple(map(tuple,call)) for call in provider.calls}),len(provider.calls))
            self.assertEqual(sum(map(len,provider.calls)),132)
            self.assertEqual(output,result)
