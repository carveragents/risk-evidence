"""Smoke test for the bundled multi-repository and documentation fixtures."""
from pathlib import Path
import tempfile
import runpy
import unittest

from risk_evidence.contracts import read_json, read_yaml, validate
from risk_evidence.index_stage import build_index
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

    def test_public_insurer_packages(self):
        from io import BytesIO
        from zipfile import ZipFile
        from risk_evidence.insurer_package import BASE_MEMBERS, EXTRA_MEMBERS, OBJECTIVE_MEMBERS, ONTOLOGY_MEMBERS, verify
        from risk_evidence.brief_workflows import validate_links
        from risk_evidence.security import reject_secrets
        from risk_evidence.underwriting import render
        from risk_evidence.information_request import document, render as render_requests
        from risk_evidence.contracts import schema
        reports=ROOT/"examples/public/reports"
        expected={
            "airline-risk":("7115e7e47a342d98364ff03141e4f1638c9568ef"),
            "executive-risk":("758db7174223da7864feea7c9f8d1aba12923037"),
            "trading-risk":("312f490eaa0b1b6cf2ee902c7f36971618eb205a"),
            "crm-risk":("08d73b26bc71b33561c76451b7758c7ce1d3059f"),
        }
        for name,commit in expected.items():
            with self.subTest(system=name):
                root=reports/name
                names=BASE_MEMBERS+OBJECTIVE_MEMBERS+ONTOLOGY_MEMBERS+EXTRA_MEMBERS
                self.assertEqual(set(p.name for p in root.iterdir()),set(names))
                manifest=validate("insurer-package-manifest",read_json(root/"manifest.json"))
                brief=validate("underwriting-brief-v1.5",read_json(root/"assessment.json"))
                info=validate("information-request",read_json(root/"information-request.json"))
                ontology = read_json(root/"ontology.json")
                self.assertEqual(ontology["version"],ontology["ontology_mapping"]["version"])
                self.assertEqual(ontology["run_id"],brief["run_id"])
                self.assertEqual(ontology["commit"],commit)
                self.assertIn("public/reports/"+name+"/ontology.md",(ROOT/"examples/README.md").read_text())
                for page in (root/"README.md",root/"ontology.md",ROOT/"examples/README.md"):
                    self.assertIn("```mermaid\nflowchart TD",page.read_text())
                self.assertEqual(manifest["system_id"],name)
                self.assertEqual(manifest["snapshot_status"],"provisional")
                self.assertEqual(manifest["human_review"],"not_checked")
                self.assertEqual(manifest["repositories"][0]["commit"],commit)
                self.assertFalse(manifest["repositories"][0]["working_tree_dirty"])
                f,w,r,q,c = (len(brief[k]) for k in ("functions","workflows","risks","requests","controls"))
                links = [link for risk in brief["risks"] for link in risk["control_assessments"]]
                assessed = sum(link["action_id"] is not None for link in links)
                objectives = len(read_json(root/"test-objectives.json")["objectives"])
                self.assertTrue(all((f,w,r,q,c,assessed,objectives)))
                counts = f"| {f} / {w} | {r} / {q} | {c} / {assessed} / {len(links)-assessed} | {objectives} |"
                for page in (ROOT/"README.md",ROOT/"examples/README.md",ROOT/"examples/public/README.md"):
                    row = next(line for line in page.read_text().splitlines() if name+"/brief.md" in line)
                    self.assertIn(counts,row)
                self.assertEqual(read_json(root/"underwriting-brief.schema.json"),schema("underwriting-brief-v1.5"))
                self.assertEqual(read_json(root/"information-request.schema.json"),schema("information-request"))
                validate_links(brief)
                self.assertEqual(info,document(brief))
                self.assertEqual((root/"brief.md").read_text(),render(brief,portable=True))
                self.assertIn("## Deployment questions", (root/"brief.md").read_text())
                self.assertEqual((root/"information-request.md").read_text(),render_requests(info))
                reject_secrets([manifest,brief,info])
                # Repack in the contractual order to exercise the same manifest
                # verification used by the direct export (without target access).
                buffer=BytesIO()
                with ZipFile(buffer,"w") as z:
                    for member in names:z.writestr(member,(root/member).read_bytes())
                with ZipFile(buffer) as z:
                    self.assertEqual(verify(z,brief,{"package_id":manifest["package_id"],"created_at":manifest["packaged_at"]}),manifest)
                self.assertTrue(all(not Path(ref["path"]).is_absolute()
                                    for collection in ("functions","agents","workflows","capabilities","controls","risks")
                                    for row in brief[collection] for ref in row.get("source_locations",[])))

    def test_refresh_reproduces_readmes_from_checked_in_packages(self):
        refresh = runpy.run_path(str(ROOT/"tools/refresh_examples.py"))
        packages = {}
        for system in refresh["SYSTEMS"]:
            folder = refresh["REPORTS"]/system
            files = {p.name:p.read_bytes() for p in folder.glob("*.json")}
            packages[system] = (files, None, refresh["assessment_counts"](files))
        for page in refresh["PAGES"]:
            self.assertEqual(refresh["updated_page"](page, packages), page.read_text())
            if page.parent == refresh["REPORTS"].parent:
                continue
            prefix = refresh["REPORTS"].relative_to(page.parent).as_posix()
            for system in packages:
                for member in ("ontology.md", "ontology.json", "ontology.schema.json"):
                    self.assertIn(f"]({prefix}/{system}/{member})", page.read_text())
            self.assertIn("```mermaid\nflowchart TD", page.read_text().split("<!-- ontology:start -->")[1])

    def test_example_readmes_link_to_current_packages(self):
        from re import findall
        for page in (ROOT/"README.md",ROOT/"examples/README.md",ROOT/"examples/public/README.md"):
            text=page.read_text()
            for name in ("airline-risk","executive-risk","trading-risk","crm-risk"):
                self.assertIn(name,text)
                self.assertIn(name+"/brief.md",text)
                self.assertIn(name+"/assessment.json",text)
            for target in findall(r"\]\(([^)]+)\)",text):
                if "/reports/" in target or target.startswith("reports/"):
                    if "://" not in target:
                        self.assertTrue((page.parent/target.split("#",1)[0]).exists(),f"{page}: broken {target}")

    def test_generate_provisional_sample_reports(self):
        module=runpy.run_path(str(ROOT/"tests/fixtures/generate_reports.py"))
        with tempfile.TemporaryDirectory() as temp:
            for name,spec in module["EXAMPLES"].items():
                output=Path(temp)/(name+"-report.md")
                module["generate"](name,spec,output,Path(temp)/name)
                report=output.read_text()
                self.assertIn("provisional sample",report)
                self.assertIn("132 expected findings",report)
                self.assertIn("Function-level insurer evidence review",report)
                self.assertIn(spec["gap"],report)



if __name__ == "__main__":
    unittest.main()
