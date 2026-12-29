"""Boundary fixtures for the domain model. Only links in the fixture are evidence."""
import unittest

from risk_evidence.contracts import EvidenceError, schema
from risk_evidence.ontology_boundaries import BOUNDARIES, check_edges, gaps


def graph():
    links = [
        ("DOMAIN","CONTAINS","BUSINESS_FUNCTION"),
        ("BUSINESS_FUNCTION","CONTAINS","WORKFLOW"),
        ("WORKFLOW","CONTAINS","AGENT"),
        ("APPLICATION","PART_OF","WORKFLOW"),
        ("AGENT","PERFORMS","CAPABILITY"),
        ("APPLICATION","PERFORMS","CAPABILITY"),
        ("CAPABILITY","CONTAINS","SUB_CAPABILITY"),
        ("SUB_CAPABILITY","CONTAINS","ACTION"),
        ("ACTION","ACTS_ON","ENTITY"),
        ("ACTION","PRODUCES","EVENT"),
        ("ACTION","TRANSITIONS_TO","STATE"),
        ("ACTION","INTEGRATES_WITH","INTEGRATION"),
        ("CONSTRAINT","CONSTRAINS","ACTION"),
        ("ACTOR","TRIGGERS","WORKFLOW"),
    ]
    return {"concepts":[{"type":t,"key":t.lower()} for t in BOUNDARIES],
            "relationships":[{"source":a.lower(),"relationship":r,"target":b.lower()} for a,r,b in links]}


class BoundaryTests(unittest.TestCase):
    def test_complete_graph_and_every_type(self):
        types = schema("domain-ontology")["properties"]["concepts"]["items"]["properties"]["type"]["enum"]
        self.assertEqual(set(types),set(BOUNDARIES))
        check_edges(graph())
        self.assertEqual(gaps(graph()),[])
        for kind in types:
            with self.subTest(kind=kind):
                g=graph()
                key=kind.lower()
                g["relationships"]=[e for e in g["relationships"] if key not in (e["source"],e["target"])]
                self.assertTrue(any(message.startswith(key+" — isolated") for message in gaps(g)))

    def test_missing_links_and_shared_capabilities(self):
        for index, key in enumerate(("business_function","workflow","agent","application","agent",
                                      "application","sub_capability","action","entity","event","state",
                                      "integration","constraint","actor")):
            with self.subTest(index=index):
                g=graph()
                del g["relationships"][index]
                self.assertTrue(any(m.startswith(key+" —") for m in gaps(g)))
        g=graph()
        g["relationships"][7]["source"]="capability"
        del g["relationships"][6]
        g["concepts"]=[c for c in g["concepts"] if c["type"]!="SUB_CAPABILITY"]
        self.assertEqual(gaps(g),[])

    def test_category_errors(self):
        for a,r,b in [("entity","PERFORMS","action"),("agent","PERFORMS","state"),
                      ("action","INTEGRATES_WITH","entity"),("action","TRANSITIONS_TO","event"),
                      ("action","CONSTRAINS","constraint"),("agent","IS_A","workflow"),
                      ("action","CONTAINS","domain"),("business_function","PART_OF","action")]:
            with self.subTest(edge=(a,r,b)):
                g=graph()
                g["relationships"].append(dict(source=a,relationship=r,target=b))
                with self.assertRaisesRegex(EvidenceError,"Invalid ontology boundary"):
                    check_edges(g)


class EvidenceStatusTests(unittest.TestCase):
    def test_status_boundaries(self):
        from risk_evidence.ontology import supported_status
        for evidence,expected in [
            ({"DOCUMENTATION"},"DECLARED_ONLY"), ({"SPECIFICATION","TEST"},"DECLARED_ONLY"),
            ({"TEST"},"TEST_ONLY"), ({"INFERRED","DOCUMENTATION"},"INFERRED"),
            ({"IMPLEMENTATION","TEST"},"IMPLEMENTED"), ({"DATABASE_SCHEMA"},"IMPLEMENTED"),
            ({"CONFIGURATION"},"IMPLEMENTED")]:
            with self.subTest(evidence=evidence):
                self.assertEqual(supported_status("IMPLEMENTED",evidence),expected)
                for status in ("INFERRED","CONFLICTING"):
                    self.assertEqual(supported_status(status,evidence),status)

    def test_documentation_claim_reconciled_before_relationships(self):
        from unittest.mock import Mock
        from risk_evidence.ontology import generate_graph, normalize
        reader = Mock()
        reader.catalog = [{"reference_id":"repo:README.md@hash"}]
        reader.references = {"repo:README.md@hash":{}}
        reader.dependency.return_value = {"path":"README.md"}
        def generate(prompt, context, source):
            notes = dict(ambiguities=[],contradictions=[],limitations=[])
            if context["phase"]=="concepts":
                ref=dict(reference_id="REF_1",evidence_type="DOCUMENTATION",explanation="Described in README")
                return dict(notes,concepts=[dict(key="review",canonical_name="Review",definition="Review a deal",
                    type="BUSINESS_FUNCTION",aliases=[],evidence_status="IMPLEMENTED",evidence=[ref])])
            self.assertEqual(context["concept_inventory"][0]["evidence_status"],"DECLARED_ONLY")
            return dict(notes,relationships=[],unmapped_evidence=[])
        corrections=[]
        result=generate_graph(Mock(generate=generate),reader,{},None,corrections=corrections)
        normalize(result,reader)
        self.assertEqual(corrections,[dict(key="review",original="IMPLEMENTED",
                                         corrected="DECLARED_ONLY",evidence_types=["DOCUMENTATION"])])
        self.assertIn("review",result["limitations"][0])
        result["concepts"][0]["evidence_status"]="IMPLEMENTED"
        with self.assertRaisesRegex(EvidenceError,"review: IMPLEMENTED unsupported by DOCUMENTATION"):
            normalize(result,reader)
