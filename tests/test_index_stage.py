import json
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from risk_evidence.contracts import EvidenceError, digest
from risk_evidence.index_stage import build_index
from risk_evidence.inventory import eligible, inventory, load_config


class IndexStageTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root=Path(self.temp.name).resolve()
        self.repo=self.root/"repo"
        self.repo.mkdir()
        (self.repo/"main.py").write_text("print('never execute target code')\n")
        (self.repo/"data.txt").write_text("data\n")
        (self.repo/".env").write_text("SECRET=excluded")
        self.config={"schema_version":"1.0","system_id":"example","name":"Example",
                     "repositories":[{"id":"app","path":"repo"}]}
        self.config_path=self.root/"system.yaml"

    def write_config(self):
        self.config_path.write_text(json.dumps(self.config))

    def test_default_is_external(self):
        self.write_config()
        with patch("risk_evidence.inventory.Path.home",return_value=self.root/"home"):
            config=load_config(self.config_path)
        self.assertEqual(Path(config["output"]),self.root/"home"/".risk-evidence"/"systems"/"example")
        self.assertFalse(Path(config["output"]).exists())

    def test_private_storage_directories_are_excluded(self):
        for name in (".risk-evidence",".risk-intelligence"):
            self.assertFalse(eligible(f"{name}/systems/example/system.yaml",{}))
            self.assertFalse(eligible(f"nested/{name}/registry.sqlite",{}))

    def test_override_and_read_only_output(self):
        self.config["output"]="state"
        self.write_config()
        before={p.name:p.read_bytes() for p in self.repo.iterdir()}
        result=build_index(self.config_path)
        self.assertEqual(result["status"],"complete")
        source_path=Path(result["source_index"])
        self.assertTrue(source_path.is_relative_to(self.root/"state"))
        index=json.loads(source_path.read_text())
        manifest=json.loads(Path(result["index_manifest"]).read_text())
        self.assertEqual(index["repositories"][0]["census"]["enumerated"],3)
        self.assertEqual(index["repositories"][0]["census"]["excluded"],1)
        self.assertEqual(index["repositories"][0]["census"]["indexed"],2)
        self.assertEqual(manifest["artifact"]["sha256"],digest(source_path.read_bytes()))
        self.assertEqual({p.name:p.read_bytes() for p in self.repo.iterdir()},before)
        self.assertNotEqual(build_index(self.config_path)["run_id"],result["run_id"])

    def test_reject_source_overlap(self):
        for path in ("repo/output","."):
            self.config["output"]=path
            self.write_config()
            with self.assertRaisesRegex(EvidenceError,"overlap"):
                load_config(self.config_path)

    def test_reject_application_checkout(self):
        # Isolate the source-checkout guard from the location where this test
        # happens to run (source tree or installed wheel).
        application=self.root/"application"
        assets=application/"src"/"risk_evidence"
        assets.mkdir(parents=True)
        (application/"pyproject.toml").write_text("[project]\nname = 'risk-evidence'\n")
        self.config["output"]=str(application/"output")
        self.write_config()
        with patch("risk_evidence.inventory.ASSETS",assets):
            with self.assertRaisesRegex(EvidenceError,"application checkout"):
                load_config(self.config_path)
        self.assertFalse((application/"output").exists())

    def test_reject_git_worktree_with_installed_package(self):
        # An installed package cannot infer the original application checkout
        # from its own path. The independent Git worktree guard must still apply.
        checkout=self.root/"unrelated-checkout"
        checkout.mkdir()
        subprocess.run(["git","init","-q",str(checkout)],check=True)
        assets=self.root/"venv"/"lib"/"site-packages"/"risk_evidence"
        assets.mkdir(parents=True)
        self.config["output"]=str(checkout/"output")
        self.write_config()
        with patch("risk_evidence.inventory.ASSETS",assets):
            with self.assertRaisesRegex(EvidenceError,"Git working trees"):
                load_config(self.config_path)
        self.assertFalse((checkout/"output").exists())

    def test_budget_is_an_explicit_gap(self):
        self.config["output"]="state"
        self.config["analysis"]={"max_files":1}
        self.write_config()
        result=build_index(self.config_path)
        self.assertEqual(result["status"],"incomplete")
        index=json.loads(Path(result["source_index"]).read_text())
        counts=index["repositories"][0]["census"]
        self.assertEqual(counts["eligible"],2)
        self.assertEqual(counts["indexed"],1)
        self.assertEqual(counts["unindexed"],1)
        self.assertEqual(index["gaps"][0]["reason"],"budget")

    def test_git_root_alias_preserves_commit(self):
        subprocess.run(["git","init","-q",str(self.repo)],check=True)
        subprocess.run(["git","-C",str(self.repo),"add","main.py"],check=True)
        subprocess.run(["git","-C",str(self.repo),"-c","user.name=Test","-c","user.email=test@example.invalid","commit","-qm","fixture"],check=True)
        alias=self.root/"alias"
        alias.symlink_to(self.repo, target_is_directory=True)
        config={"repositories":[{"id":"app","path":str(alias)}],
                "additional_evidence":[],"analysis":{"max_files":100,"max_file_bytes":10000}}
        result=inventory(config)
        self.assertTrue(result["repositories"][0]["git"])
        self.assertIsNotNone(result["repositories"][0]["commit"])

    def test_git_clean_filter_is_not_executed(self):
        def git(*args):
            subprocess.run(["git","-C",str(self.repo),*args],check=True,capture_output=True)
        git("init","-q")
        git("add","main.py")
        git("-c","user.name=Test","-c","user.email=test@example.invalid","commit","-qm","fixture")
        marker=self.root/"filter-executed"
        (self.repo/".gitattributes").write_text("*.py filter=fixture\n")
        git("config","filter.fixture.clean",f"touch '{marker}'; cat")
        (self.repo/"main.py").write_text("print('changed')\n")
        self.config["output"]="state"
        self.write_config()
        first=build_index(self.config_path)
        repo=json.loads(Path(first["source_index"]).read_text())["repositories"][0]
        self.assertFalse(marker.exists())
        self.assertTrue(repo["working_tree"]["dirty"])
        self.assertEqual(repo["working_tree"]["basis"],"raw_eligible_bytes_vs_head_blobs")

if __name__ == "__main__":
    unittest.main()
