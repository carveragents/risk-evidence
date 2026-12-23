"""Smoke test for the bundled multi-repository and documentation fixtures."""
from pathlib import Path
import tempfile
import unittest

from risk_evidence.contracts import read_json, read_yaml, validate
from risk_evidence.index_stage import build_index
from risk_evidence.systems import init_system

ROOT = Path(__file__).resolve().parents[1]


class ExampleTests(unittest.TestCase):
    def test_sample_config_contract(self):
        validate("system-config", read_yaml(ROOT / "examples/system.example.yaml"))

    def test_multi_repo_index_includes_docs_and_code(self):
        roots = [ROOT / "examples/multi-repo" / name for name in ("marketing", "shared")]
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


if __name__ == "__main__":
    unittest.main()
