"""Smoke test for the bundled multi-repository and documentation fixtures."""
from pathlib import Path
from collections import Counter
import re
import tempfile
import runpy
import unittest

from risk_evidence.contracts import read_json, read_yaml, validate
from risk_evidence.index_stage import build_index
from risk_evidence.function_findings import signals, assessed_functions
from risk_evidence.systems import init_system

ROOT = Path(__file__).resolve().parents[1]


class ExampleTests(unittest.TestCase):
    def test_sample_config_contract(self):
        validate("system-config", read_yaml(ROOT / "examples/system.example.yaml"))

    def test_multi_repo_index_includes_docs_and_code(self):
        roots = [ROOT / "tests/fixtures/multi-repo" / name for name in ("marketing", "shared")]
        with tempfile.TemporaryDirectory() as temp:
            config = init_system("example", "Example", roots, Path(temp) / "store")["config"]
            initial = build_index(config)
            self.assertEqual(initial["status"], "complete")
            self.assertEqual(initial["indexed_files"], 4)
            entries = read_json(initial["source_index"])["files"]
            self.assertEqual(len({entry["source_id"] for entry in entries}), 2)
            self.assertEqual({entry["path"] for entry in entries}, {"README.md", "agent.ts", "controls.py"})
            later = build_index(config)
            self.assertEqual(later["structural_stats"]["reused"], 4)
            self.assertEqual(read_json(later["delta"])["unchanged"], 4)

    def test_public_pilot_bundles(self):
        reports=ROOT/"examples/public/reports"
        revisions={"cs-demo":"bd7bfca0f5abf50529370814c3e7c88542011925",
                   "executive-assistant":"758db7174223da7864feea7c9f8d1aba12923037"}
        for name,commit in revisions.items():
            with self.subTest(repo=name):
                report=read_json(reports/(name+"-report.json"))
                self.assertEqual(report["report_kind"],"internal_evidence_report")
                self.assertFalse(report["disclosure_approved"])
                self.assertEqual(report["context"]["state"],"incomplete")
                self.assertEqual(report["context"]["repositories"][0]["commit"],commit)
                inventory=validate("system-inventory",report["system_inventory"])
                findings=validate("function-findings",report["function_findings"])
                records={record["id"]:validate("evidence",record) for record in report["evidence"]}
                self.assertEqual(len(records),len(report["evidence"]))
                expected={(fid,sid) for fid in assessed_functions(inventory) for sid in signals()}
                actual=Counter((f["function_id"],f["signal_id"]) for f in findings["findings"])
                self.assertEqual(actual,Counter(expected))
                self.assertEqual(len(actual),92)
                for finding in findings["findings"]:
                    self.assertNotEqual(finding["status"],"found_and_tested")
                    for ref in finding["proof"]:
                        self.assertIn(finding["function_id"],records[ref["evidence_id"]]["entity_ids"])
                for record in records.values():
                    for source in record["sources"]:
                        self.assertEqual(source["commit"],commit)
                        self.assertFalse(Path(source["path"]).is_absolute())
                self.assertIn(commit,(reports/(name+"-report.md")).read_text())

    def test_public_markdown_reports_are_compact_and_reproducible(self):
        module=runpy.run_path(str(ROOT/"tools/render_public_reports.py"))
        for name in module["PILOTS"]:
            with self.subTest(repo=name):
                root=ROOT/"examples/public/reports"
                bundle=read_json(root/(name+"-report.json"))
                report=module["render_pilot"](name,bundle)
                self.assertEqual(report,(root/(name+"-report.md")).read_text())
                self.assertEqual(len(re.findall(r"(?m)^# ",report)),1)
                body,appendix=report.split("## Evidence register",1)
                self.assertIn("## Assessment at a glance",body)
                self.assertNotIn("SHA-256:",body)
                self.assertEqual(len(re.findall(r"(?m)^\| .*\[R\d+\]\(#r\d+\) \|$",body)),92)
                self.assertLess(max(map(len,body.splitlines())),800)
                anchors=set(re.findall(r"(?m)^### ([ER]\d+)$",appendix))
                links={key.upper() for key in re.findall(r"\(#([er]\d+)\)",body)}
                self.assertTrue(links)
                self.assertLessEqual(links,anchors)
                for record in bundle["evidence"]:
                    self.assertIn(record["id"],appendix)
                    for source in record["sources"]:
                        self.assertIn(source["content_hash"],appendix)
                        self.assertIn(source["commit"],appendix)
                self.assertIn("/blob/"+bundle["context"]["repositories"][0]["commit"]+"/",appendix)

    def test_generate_provisional_sample_reports(self):
        module=runpy.run_path(str(ROOT/"tests/fixtures/generate_reports.py"))
        with tempfile.TemporaryDirectory() as temp:
            for name,spec in module["EXAMPLES"].items():
                output=Path(temp)/(name+"-report.md")
                module["generate"](name,spec,output,Path(temp)/name)
                report=output.read_text()
                self.assertIn("provisional sample",report)
                self.assertIn("92 expected findings",report)
                self.assertIn("Function-level insurer evidence review",report)
                self.assertIn(spec["gap"],report)



if __name__ == "__main__":
    unittest.main()
