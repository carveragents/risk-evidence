"""Source-backed evaluation evidence consistency: no target execution or model calls."""
import json
from pathlib import Path
import tempfile
import unittest
from risk_evidence.evidence_quality import inspect
from risk_evidence.contracts import digest


class EvidenceQualityTests(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root=Path(tmp.name)
        (self.root/"results").mkdir()
        self.config={"repositories":[{"id":"repo-test","path":str(self.root)}],"additional_evidence":[]}

    def report(self,path,run,p,total=11):
        self.write(path,{"run_id":run,"total_scenarios":total,"passed_scenarios":p,"pass_rate":round(p/total,3)})

    def write(self,path,data):
        (self.root/path).write_text(json.dumps(data,indent=2)+"\n")

    def check(self):
        files=[]
        for p in sorted(self.root.rglob("*")):
            if not p.is_file():continue
            data=p.read_bytes()
            files.append({"source_id":"repo-test","path":str(p.relative_to(self.root)),"bytes":len(data),
                          "content_hash":digest(data),"commit":None,"text":True})
        return inspect({"system_id":"test","run_id":"run-test","repositories":[{"id":"repo-test"}],"files":files},self.config)

    def test_detects_conflicting_reports_and_docs_without_case_content(self):
        self.report("results/before.json","run-new-baseline",11)
        self.report("results/after.json","run-after",10)
        self.write("results/comparison.json",{"baseline_run_id":"run-old-baseline","new_run_id":"run-after",
                   "baseline_pass_rate":.909,"new_pass_rate":.909,"has_regressions":True,"regressions":["case"]})
        (self.root/"README.md").write_text("before.json: 90.9% pass rate\nafter.json: 100.0% pass rate\ncomparison.json: 0 regressions\n")
        q=self.check()
        self.assertEqual(q["recognized_report_count"],2)
        self.assertEqual(q["recognized_comparison_count"],1)
        self.assertEqual(len(q["observations"]),4)
        self.assertEqual({r["kind"] for r in q["observations"]},{"run_identity_mismatch","documentation_metric_mismatch","documentation_regression_mismatch"})
        self.assertTrue(all(r["sources"] and r["confidence"]["score"]==2 for r in q["observations"]))
        self.assertNotIn("run-old-baseline",json.dumps(q))
        old_ids={r["id"] for r in q["observations"]}
        (self.root/"README.md").write_text("\n\n"+(self.root/"README.md").read_text())
        self.assertEqual(old_ids,{r["id"] for r in self.check()["observations"]})

    def test_matching_reports_are_not_flagged_and_unknown_formats_are_not_assessed(self):
        self.report("results/before.json","run-before",10)
        self.report("results/after.json","run-after",11)
        self.write("results/comparison.json",{"baseline_run_id":"run-before","new_run_id":"run-after",
                   "baseline_pass_rate":.909,"new_pass_rate":1.0,"has_regressions":False})
        self.write("results/unrelated.json",{"accuracy":0.9})
        (self.root/"README.md").write_text("before.json: 90.9% pass rate\nafter.json: 100.0% pass rate\ncomparison.json: zero regressions\n")
        q=self.check()
        self.assertEqual(q["recognized_report_count"],2)
        self.assertEqual(q["observations"],[])
