"""Index anchors are authoritative; missing model decisions are not guessed."""
import unittest
from risk_evidence.action_reconciliation import reconcile_action_sinks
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
