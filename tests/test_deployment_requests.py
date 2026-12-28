import unittest

from risk_evidence.contracts import stable_id
from risk_evidence.information_request import build


class DeploymentRequestTests(unittest.TestCase):
    def test_deployment_questions_exist_without_mapped_findings(self):
        doc = {"system_id": "sample", "open_questions": [], "findings": [], "context_claims": []}
        functions = [{"id": "function-one"}]
        requests = build(doc, [], functions)
        by_id = {r["id"]: r for r in requests}
        for key, terms in {
            "deployment-permissions": ("identities", "permissions", "alternate"),
            "deployment-approval": ("approval", "alternate", "not applicable"),
            "deployment-stop": ("new", "queued", "in-progress", "failure"),
            "deployment-control-verification": ("active", "evidence", "failures"),
        }.items():
            request = by_id[stable_id("sample", "information-request", key)]
            self.assertEqual(request["scope"], "deployment")
            self.assertEqual(request["kind"], "shared_context")
            self.assertEqual(request["state"], "open")
            self.assertEqual(request["risk_ids"], [])
            self.assertEqual(request["related_questions"], [])
            self.assertEqual(request["function_ids"], ["function-one"])
            for term in terms:
                self.assertIn(term, request["question"])
        self.assertEqual(requests, build(doc, [], functions))

    def test_related_prior_answer_requires_review(self):
        doc = {"system_id": "sample", "findings": [],
               "open_questions": [{"id": "q", "scope": "deployment", "group": "Q04", "finding_ids": ["f"]}],
               "context_claims": [{"question_id": "q", "finding_ids": ["f"], "stance": "support"}]}
        row = next(r for r in build(doc, [], []) if r["id"] == stable_id("sample", "information-request", "deployment-permissions"))
        self.assertEqual(row["state"], "review_prior_response")
        self.assertEqual(row["related_questions"][0]["state"], "answered_unverified")
