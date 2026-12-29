"""Workflow linkage and source-confidence contract tests (no model calls)."""
import copy
import json
from pathlib import Path
import unittest
from risk_evidence.brief_workflows import evidence_confidence, workflow_links, claims, validate_links, render, RUBRIC
from risk_evidence.contracts import EvidenceError
from risk_evidence.findings_markdown import plain


class BriefWorkflowTests(unittest.TestCase):
    def test_overview_uses_recorded_links_and_keeps_full_details(self):
        path = Path(__file__).resolve().parents[1] / "examples/public/reports/trading-risk/assessment.json"
        brief = json.loads(path.read_text())
        text = render(brief, portable=True)
        self.assertLess(text.index("## Assessment at a glance"), text.index("## Business functions and workflows"))
        self.assertIn("| Type | Item | Detail |", text)
        self.assertIn("## Risk register", text)
        self.assertIn("## Control register", text)
        self.assertIn("## Information request", text)
        for risk in brief["risks"]:
            self.assertIn(risk["id"], text)
        self.assertIn("insurance materiality not established", text)
        self.assertIn("A workflow or function link alone cannot establish enforcement on an action.", text)
        self.assertIn("## Control assessment by risk", text)
        for control in brief["controls"]:
            for limitation in control["limitations"]:
                self.assertIn(plain(limitation), text)
        for function in brief["function_assessments"]:
            for workflow in function["workflows"]:
                name=next(f["name"] for f in brief["functions"] if f["id"]==function["function_id"])
                self.assertIn("#### "+plain(name), text)

    def test_diagram_sanitizes_untrusted_names(self):
        path = Path(__file__).resolve().parents[1] / "examples/public/reports/trading-risk/assessment.json"
        brief = json.loads(path.read_text())
        brief["functions"][0]["name"] = 'Name"] --> X["injected\nclick X "https://example.com"'
        text = render(brief, portable=True)
        diagram=text.split("```mermaid",1)[1].split("```",1)[0]
        self.assertNotIn('click X "', diagram)
        self.assertNotIn('--> X[', diagram)

    def test_confidence_requires_matching_source_and_distinguishes_test_definitions(self):
        def source(path, **kwargs):
            return {"source_id":"repo", "path":path, "content_hash":"a"*64,
                    "line_start":1,"line_end":4, **kwargs}
        index={("repo",p):"a"*64 for p in ("app.py","README.md","tests/test_app.py","config.yaml")}
        for path,score in (("app.py",2),("README.md",1),("tests/test_app.py",1),("config.yaml",2),("missing.py",0)):
            self.assertEqual(evidence_confidence([source(path)],index)["score"],score)
        wrong=dict(source("app.py"),content_hash="b"*64)
        self.assertEqual(evidence_confidence([wrong],index)["score"],0)
        no_lines=source("app.py");no_lines.pop("line_start")
        self.assertEqual(evidence_confidence([no_lines],index)["score"],1)
        row={"id":"action","name":"Action","sources":[source("app.py")]}
        private=claims([row],("id","name"),index,False)[0]
        public=claims([row],("id","name"),index,True)[0]
        self.assertEqual(private["confidence"],public["confidence"])
        self.assertEqual(private["source_locations"],[])
        self.assertEqual(public["source_locations"],[source("app.py")])

    def test_link_by_ids_only_and_retain_unallocated_items(self):
        brief={
            "schema_version":"1.3",
            "functions":[{"id":"f1"},{"id":"f2"},{"id":"f3"}],
            "agents":[{"id":"a","function_ids":["f1","f2"]}],
            "workflows":[{"id":"w1","function_ids":["f1"],"agent_ids":["a"]},
                         {"id":"w2","function_ids":["f2"],"agent_ids":["a"]}],
            "capabilities":[{"id":"c1","function_ids":["f1"],"workflow_ids":["w1"]},
                            {"id":"c2","function_ids":["f2"],"workflow_ids":["w2"]},
                            {"id":"c3","function_ids":["f1"],"workflow_ids":[]}],
            "controls":[{"id":"exclusive","target_ids":["c1"]},
                        {"id":"shared","target_ids":["a"]},
                        {"id":"function","target_ids":["f1"]},
                        {"id":"unallocated","target_ids":["c3"]}],
            "risks":[{"id":"r1","function_ids":["f1","f2"],"workflow_ids":["w1"]},
                     {"id":"r2","function_ids":["f1"],"workflow_ids":[]}],
            "requests":[{"id":"q1","function_ids":["f1","f2"],"risk_ids":["r1"]},
                        {"id":"q2","function_ids":["f1","f2","f3"],"risk_ids":[]}],
        }
        a,b,c=workflow_links(brief)
        self.assertEqual(a["workflows"][0]["direct_control_ids"],["exclusive"])
        self.assertEqual(a["workflows"][0]["broader_control_ids"],["shared","function"])
        self.assertEqual(b["workflows"][0]["direct_control_ids"],[])
        self.assertEqual(b["workflows"][0]["broader_control_ids"],["shared"])
        self.assertEqual(a["workflows"][0]["risk_ids"],["r1"])
        self.assertEqual(b["workflows"][0]["risk_ids"],[])
        self.assertEqual(b["unallocated_risk_ids"],["r1"])
        self.assertEqual(a["unallocated_risk_ids"],["r2"])
        self.assertEqual(a["unallocated_control_ids"],["unallocated"])
        self.assertEqual(a["unallocated_capability_ids"],["c3"])
        self.assertEqual(a["workflows"][0]["request_ids"],["q1"])
        self.assertEqual(c["workflows"],[])
        self.assertEqual(c["request_ids"],["q2"])
        for key in ("functions","agents","workflows","capabilities","controls","risks"):
            for row in brief[key]:row["confidence"]={"score":2,"basis":"source"}
        for row in brief["risks"]:row["exposure_confidence"]={"score":0,"basis":"unknown"}
        brief.update(confidence_rubric=RUBRIC,function_assessments=workflow_links(brief))
        validate_links(brief)
        wrong=copy.deepcopy(brief)
        wrong["function_assessments"][1]["workflows"][0]["direct_control_ids"]=["exclusive"]
        with self.assertRaisesRegex(EvidenceError,"linkage"):validate_links(wrong)
        wrong=copy.deepcopy(brief);wrong["controls"][0]["confidence"]["score"]=3
        with self.assertRaisesRegex(EvidenceError,"corroborated"):validate_links(wrong)
        wrong=copy.deepcopy(brief);wrong["risks"][0]["exposure_confidence"]["score"]=2
        with self.assertRaisesRegex(EvidenceError,"unassessed"):validate_links(wrong)
