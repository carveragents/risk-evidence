"""CLI system selection, with no writes to the real home directory."""
from contextlib import redirect_stdout, redirect_stderr
from io import StringIO
from pathlib import Path
import json
import tempfile
import unittest
from unittest.mock import patch

from risk_evidence.cli import main, parser
from risk_evidence import __version__
from risk_evidence.contracts import dump,read_yaml


class CliSystemTests(unittest.TestCase):
    def setUp(self):
        temp=tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root=Path(temp.name).resolve()
        self.home=self.root/"home"
        self.home.mkdir()
        home=patch("pathlib.Path.home",return_value=self.home)
        home.start()
        self.addCleanup(home.stop)
        self.repo=self.root/"source"
        self.repo.mkdir()
        (self.repo/"README.md").write_text("# Example\n")

    def call(self,*args,expected=0):
        stdout,stderr=StringIO(),StringIO()
        with redirect_stdout(stdout),redirect_stderr(stderr):
            code=main([*args,*([] if "--format" in args else ["--format","json"])])
        self.assertEqual(code,expected,stderr.getvalue())
        return stdout.getvalue() if code==0 else stderr.getvalue()

    def register(self,system,name=None,output=None):
        args=["init","--system",system,"--repo",str(self.repo)]
        if name:args+=["--name",name]
        if output:args+=["--output",str(output)]
        return json.loads(self.call(*args))

    def test_version_command(self):
        stdout=StringIO()
        with redirect_stdout(stdout),self.assertRaises(SystemExit) as exc:
            main(["--version"])
        self.assertEqual(exc.exception.code,0)
        self.assertEqual(stdout.getvalue().strip(),f"risk-evidence {__version__}")

    def test_public_help_hides_legacy_index(self):
        stdout,stderr=StringIO(),StringIO()
        with redirect_stdout(stdout),redirect_stderr(stderr):
            self.assertEqual(main([]),0)
        self.assertEqual(stderr.getvalue(),"")
        help_text=stdout.getvalue()
        self.assertIn("Pipeline: stage run index",help_text)
        self.assertNotRegex(help_text,r"(?m)^ {4}(index|init|repos|config|models|runs|run-show|report|gaps|export|evidence|compare) +")
        self.assertNotIn("{signals,index,",help_text)
        self.assertIn("stage",help_text)
        self.assertIn("status",help_text)
        # Existing scripts can still access the hidden compatibility alias.
        self.assertEqual(parser().parse_args(["index","--system","demo"]).command,"index")

    def test_default_store_by_id_and_display_name(self):
        reg=self.register("example","Example Assistant")
        self.assertFalse(Path(reg["config"]).read_text().lstrip().startswith("{"))
        self.assertEqual(Path(reg["output"]),self.home/".risk-evidence"/"systems"/"example")
        self.assertFalse((self.home/".risk-intelligence").exists())
        listing=json.loads(self.call("systems"))
        self.assertEqual(listing,[{"system_id":"example","name":"Example Assistant","config":reg["config"]}])
        first=json.loads(self.call("index","--system","example"))
        second=json.loads(self.call("index","--system-name","Example Assistant"))
        self.assertEqual(second["structural_stats"]["reused"],1)
        history=json.loads(self.call("runs","--system","example"))
        self.assertEqual(len(history),2)
        self.assertEqual(json.loads(self.call("status","--system","example"))["system_id"],"example")
        self.assertEqual(json.loads(self.call("repos","--system","example","list"))[0]["path"],str(self.repo))
        self.assertEqual(json.loads(self.call("run-show","--system","example","--run",first["run_id"]))["run"]["id"],first["run_id"])

    def test_grouped_commands_and_stage_history(self):
        reg=json.loads(self.call("systems","init","--system","example","--repo",str(self.repo)))
        self.assertEqual(json.loads(self.call("systems","list"))[0]["config"],reg["config"])
        self.assertEqual(json.loads(self.call("systems","repos","--system","example","list"))[0]["path"],str(self.repo))
        self.call("systems","config","--system","example","defaults")
        first=json.loads(self.call("stage","run","index","--system","example"))["run_id"]
        self.call("stage","begin","semantic","--system","example")
        second=json.loads(self.call("stage","run","index","--system","example"))["run_id"]
        all_runs=json.loads(self.call("stage","runs","--system","example"))
        self.assertEqual([r["id"] for r in all_runs],[second,first])
        history=json.loads(self.call("stage","runs","semantic","--system","example"))
        self.assertEqual([r["run_id"] for r in history],[first])
        self.assertEqual(history[0]["status"],"running")
        self.assertEqual(json.loads(self.call("stage","runs","capabilities","--system","example")),[])
        latest=json.loads(self.call("status","--system","example"))
        self.assertEqual(latest["selected_run"]["id"],second)
        older=json.loads(self.call("status","--system","example","--run",first))
        self.assertEqual(older["selected_run"]["id"],first)
        self.assertEqual(older["latest"]["id"],second)
        self.assertIn("stage status",older["summary"])
        self.assertIn("stage runs --system example",older["history_command"])
        status=self.call("status","--system","example","--format","table")
        self.assertIn("Run status describes",status)
        self.assertIn("| Stage",status)
        self.assertIn("stage runs --system example",status)

    def test_index_as_first_stage(self):
        self.register("example")
        first=json.loads(self.call("stage","run","index","--system","example"))
        rid=first["run_id"]
        self.assertEqual(first["status"],"complete")
        latest=json.loads(self.call("status","--system","example"))
        self.assertEqual(latest["latest"]["id"],rid)
        self.assertTrue(any(s["name"]=="index" and s["status"]=="complete" for s in latest["stages"]))
        for op in ("show","validate"):
            canonical=json.loads(self.call("stage",op,"index","--system","example","--run",rid))
            legacy=json.loads(self.call("index",op,"--system","example","--run",rid))
            self.assertEqual(canonical,legacy)
        detail=json.loads(self.call("stage","show","index","--system","example","--file","README.md","--details"))
        self.assertEqual(detail["run_id"],rid)
        self.assertEqual([f["path"] for f in detail["files"]],["README.md"])
        self.assertTrue(detail["files"][0]["surfaces"])
        full=json.loads(self.call("stage","show","index","--system","example","--details"))
        self.assertIn("documents",full)
        self.assertEqual(len(json.loads(self.call("runs","--system","example"))),1)
        second=json.loads(self.call("stage","run","index","--system","example"))
        self.assertEqual(second["structural_stats"]["reused"],1)
        third=json.loads(self.call("stage","run","index","--system","example","--full"))
        self.assertEqual(third["structural_stats"]["reused"],0)
        self.assertIn("Index",self.call("stage","show","index","--system","example","--format","table"))

    def test_index_stage_rejects_inapplicable_operations(self):
        self.register("example")
        for op in ("begin","commit"):
            self.assertIn("Index has no draft",self.call("stage",op,"index","--system","example",expected=1))
        for flag in (("--model","fake"),("--harness","fake"),("--provider","openai"),("--allow-partial",)):
            self.assertIn("Index is deterministic",self.call("stage","run","index","--system","example",*flag,expected=1))
        self.assertIn("--full",self.call("stage","show","semantic","--system","example","--full",expected=1))
        self.assertEqual(json.loads(self.call("runs","--system","example")),[])

    def test_legacy_system_preserves_history_and_is_listed(self):
        legacy=self.home/".risk-intelligence"/"systems"/"legacy"
        reg=self.register("legacy","Legacy Assistant",output=legacy)
        # A handwritten legacy config may omit output.
        config=Path(reg["config"])
        data=read_yaml(config)
        del data["output"]
        dump(config,data)
        first=json.loads(self.call("index","--system","legacy"))
        second=json.loads(self.call("index","--system-name","Legacy Assistant"))
        self.assertEqual(second["structural_stats"]["reused"],1)
        self.assertTrue(Path(first["source_index"]).is_relative_to(legacy))
        self.assertTrue((legacy/"registry.sqlite").is_file())
        self.assertEqual(len(json.loads(self.call("runs","--system","legacy"))),2)
        self.assertIn("already exists",self.call("init","--system","legacy","--repo",str(self.repo),expected=1))
        self.assertFalse((self.home/".risk-evidence").exists())
        self.register("new")
        listing=json.loads(self.call("systems"))
        self.assertEqual([x["system_id"] for x in listing],["legacy","new"])
        self.assertEqual(listing[0]["config"],str(config))

    def test_duplicate_ids_across_roots_require_config(self):
        current=self.register("example")
        legacy=self.register("example",output=self.home/".risk-intelligence"/"systems"/"example")
        self.assertIn("Ambiguous system ID",self.call("status","--system","example",expected=1))
        for reg in (current,legacy):
            status=json.loads(self.call("status","--config",reg["config"]))
            self.assertEqual(status["system_id"],"example")
        self.assertEqual(len(json.loads(self.call("systems"))),2)

    def test_ambiguous_display_name_and_unknown_system(self):
        self.register("first","Same name")
        self.register("second","Same name")
        self.assertIn("Ambiguous system name",self.call("runs","--system","Same name",expected=1))
        self.assertIn("Unknown system",self.call("runs","--system","../first",expected=1))
        self.assertEqual(json.loads(self.call("status","--system","first"))["system_id"],"first")

    def test_explicit_custom_config_and_default_name(self):
        reg=self.register("custom",output=self.root/"custom-store")
        self.assertEqual(json.loads(self.call("status","--config",reg["config"]))["system_id"],"custom")
        self.assertIn("Unknown system",self.call("runs","--system","custom",expected=1))
        default=self.register("default-name")
        self.assertEqual(read_yaml(default["config"])["name"],"default-name")

    def test_format_legacy_and_set_semantic_model(self):
        reg=self.register("example")
        config=Path(reg["config"])
        original=read_yaml(config)
        dump(config,original)
        self.assertTrue(config.read_text().lstrip().startswith("{"))
        self.call("config","--system","example","format")
        self.assertFalse(config.read_text().lstrip().startswith("{"))
        self.assertEqual(read_yaml(config),original)
        self.call("config","--system","example","model","semantic","gpt-5.6-terra")
        self.assertEqual(read_yaml(config)["analysis"]["models"]["semantic"],"gpt-5.6-terra")

    def test_default_analysis_and_multiple_repositories(self):
        other=self.root/"other";other.mkdir();(other/"README.md").write_text("Other source")
        reg=json.loads(self.call("init","--system","multi","--repo",str(self.repo),"--repo",str(other)))
        config=read_yaml(reg["config"])
        self.assertEqual(len(config["repositories"]),2)
        self.assertEqual(config["analysis"]["execution"]["provider"],"openai")
        self.assertEqual(config["analysis"]["execution"]["model"],"gpt-6.1-terra")
        self.assertEqual(config["analysis"]["models"]["semantic"],"inherit")
        self.call("config","--system","multi","model","semantic","openai/example","--provider","openrouter")
        self.assertEqual(read_yaml(reg["config"])["analysis"]["models"]["semantic"],{"provider":"openrouter","model":"openai/example"})
        self.call("config","--system","multi","defaults")
        self.assertEqual(read_yaml(reg["config"])["analysis"]["models"]["semantic"]["provider"],"openrouter")
        self.call("config","--system","multi","provider","openrouter")
        self.assertEqual(read_yaml(reg["config"])["analysis"]["execution"]["provider"],"openrouter")
        self.assertEqual(read_yaml(reg["config"])["analysis"]["execution"]["model"],"inherit")
        self.call("systems","config","--system","multi","model","default","gpt-6.1-terra","--provider","openai")
        updated=read_yaml(reg["config"])["analysis"]
        self.assertEqual(updated["execution"]["model"],"gpt-6.1-terra")
        self.assertEqual(updated["execution"]["provider"],"openai")
        self.assertEqual(updated["models"]["semantic"],{"provider":"openrouter","model":"openai/example"})
        index=json.loads(self.call("index","--system","multi"))
        self.assertTrue(index["run_id"])

    def test_document_intake_is_local_explicit_and_removable(self):
        reg=self.register("documents")
        doc=self.root/"architecture.md";doc.write_text("Architecture: local test only")
        result=json.loads(self.call("systems","documents","--system","documents","add",str(doc),"--id","architecture","--role","architecture"))
        self.assertFalse(result["documents"][0]["allow_api"])
        self.assertEqual(json.loads(self.call("systems","documents","--system","documents","list"))[0]["id"],"architecture")
        rid=json.loads(self.call("stage","run","index","--system","documents"))["run_id"]
        self.assertIn("explicit allow_api",self.call("stage","run","semantic","--system","documents","--run",rid,expected=1))
        self.call("systems","documents","--system","documents","remove","architecture")
        self.assertTrue(doc.is_file())
        result=json.loads(self.call("systems","documents","--system","documents","add",str(doc),"--allow-api"))
        self.assertTrue(result["documents"][0]["allow_api"])

    def test_selector_not_allowed_with_config(self):
        with redirect_stderr(StringIO()),self.assertRaises(SystemExit) as exc:
            parser().parse_args(["index","--system","example","--config","system.yaml"])
        self.assertEqual(exc.exception.code,2)

    def test_mismatched_system_id_rejected(self):
        reg=self.register("example")
        p=Path(reg["config"])
        data=read_yaml(p)
        data["system_id"]="different"
        dump(p,data)
        self.assertIn("does not match",self.call("runs","--system","example",expected=1))

if __name__=="__main__":
    unittest.main()
