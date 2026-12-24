"""Index anchors are authoritative; missing model decisions are not guessed."""
import unittest
from risk_evidence.action_reconciliation import reconcile_action_sinks, reconcile_capability_scope
from risk_evidence.topology import validate_capability_scope
from copy import deepcopy
from risk_evidence.contracts import EvidenceError


class ActionReconciliationTests(unittest.TestCase):
    def setUp(self):
        self.ref = {"source_id": "repo-a", "path": "main.py", "content_hash": "a"*64}
        self.anchor = {**self.ref, "line_start": 2, "line_end": 2}
        self.structural = {"files": [{**self.ref, "surfaces": [
            {"id": "sink-a", "kind": "action_sink", "line_start": 2, "line_end": 2},
            {"id": "sink-b", "kind": "action_sink", "line_start": 3, "line_end": 3}
        ]}]}

    def test_missing_preserved_as_unresolved(self):
        document = {"sinks": [{"id": "sink-a", "sources": [self.ref],
                               "disposition": "mapped", "action_ids": ["action-a"], "rationale": "Review"}]}
        stats = reconcile_action_sinks(document, self.structural)
        self.assertEqual(stats, {"indexed_sinks": 2, "anchors_restored": 1, "omitted_sinks": 1})
        first, second = document["sinks"]
        self.assertEqual(first["sources"], [self.anchor, self.ref])
        self.assertEqual(first["action_ids"], ["action-a"])
        self.assertEqual(second["disposition"], "unresolved")
        self.assertEqual(second["action_ids"], [])
        self.assertEqual(second["sources"], [{**self.ref, "line_start": 3, "line_end": 3}])
        self.assertEqual(reconcile_action_sinks(document, self.structural)["anchors_restored"], 0)

    def test_duplicate_ids_rejected(self):
        doc = {"sinks": [{"id": "sink-a"}, {"id": "sink-a"}]}
        with self.assertRaisesRegex(EvidenceError, "Duplicate action sink ID"):
            reconcile_action_sinks(doc, self.structural)

    def test_invalid_citation_not_silently_removed(self):
        wrong = {**self.ref, "content_hash": "b"*64}
        doc = {"sinks": [{"id": "sink-a", "sources": [wrong]}]}
        reconcile_action_sinks(doc, self.structural)
        # Workflow source validation will reject the wrong hash.
        self.assertEqual(doc["sinks"][0]["sources"], [self.anchor, wrong])


class CapabilityScopeReconciliationTests(unittest.TestCase):
    def setUp(self):
        self.discovery={
            "functions":[{"id":"f1"},{"id":"f2"}],
            "agents":[{"id":"performer","function_ids":["f1","f2"]},
                      {"id":"guardrail","function_ids":["f1","f2"]},
                      {"id":"other","function_ids":["f2"]}],
            "workflows":[{"id":"w1","agent_ids":["performer"],"function_ids":["f1"]},
                         {"id":"w2","agent_ids":["other"],"function_ids":["f2"]}]}
        self.anchor={"source_id":"repo","path":"app.py","content_hash":"a"*64}
        self.action={"id":"action","name":"Send","agent_ids":["performer","guardrail"],
                     "function_ids":["f1","f2"],"workflow_ids":["w1","w2"],
                     "description":"Model nomination","sources":[self.anchor]}
        self.document={"actions":[self.action],"sinks":[{"id":"s1","action_ids":["action"],
                         "disposition":"mapped","sources":[self.anchor],"rationale":"Mapped"}],
                       "function_coverage":[{"function_id":f,"status":"mapped","rationale":"Mapped",
                                             "sources":[self.anchor]} for f in ("f1","f2")],
                       "workflow_coverage":[{"workflow_id":w,"status":"mapped","rationale":"Mapped",
                                             "sources":[self.anchor]} for w in ("w1","w2")],
                       "limitations":[]}

    def test_narrows_scope_without_adding_links(self):
        original=deepcopy(self.action)
        discovery=deepcopy(self.discovery)
        audit=reconcile_capability_scope(self.document,self.discovery)
        self.assertEqual(audit["narrowed"],1)
        self.assertEqual(audit["quarantined"],0)
        self.assertEqual(audit["reviews"][0]["original_nomination"],original)
        row=self.document["actions"][0]
        self.assertEqual((row["agent_ids"],row["function_ids"],row["workflow_ids"]),
                         (["performer"],["f1"],["w1"]))
        validate_capability_scope(row,self.discovery)
        self.assertEqual(self.discovery,discovery)
        self.assertEqual(self.document["sinks"][0]["disposition"],"unresolved")
        self.assertEqual(self.document["sinks"][0]["sources"],[self.anchor])
        self.assertTrue(all(r["status"]=="unresolved" for r in
                            self.document["function_coverage"]+self.document["workflow_coverage"]))
        self.assertTrue(self.document["limitations"])
        self.assertEqual(reconcile_capability_scope(self.document,self.discovery)["narrowed"],0)

    def test_quarantines_if_no_valid_scope(self):
        self.action["agent_ids"]=["guardrail"]
        audit=reconcile_capability_scope(self.document,self.discovery)
        self.assertEqual(audit["quarantined"],1)
        self.assertEqual(self.document["actions"],[])
        self.assertEqual(self.document["sinks"][0]["action_ids"],[])
        self.assertEqual(self.document["sinks"][0]["disposition"],"unresolved")
        self.assertIn("guardrail",audit["reviews"][0]["original_nomination"]["agent_ids"])

    def test_unknown_identity_not_silently_dropped(self):
        self.action["agent_ids"].append("invented")
        with self.assertRaisesRegex(EvidenceError,"unknown capability"):
            reconcile_capability_scope(self.document,self.discovery)
