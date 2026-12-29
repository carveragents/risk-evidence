"""Control relevance, action-path evidence and confidence are distinct."""
import unittest
from risk_evidence.control_assessment import check_links,commit_links,project_links
from risk_evidence.contracts import EvidenceError


class ControlAssessmentTests(unittest.TestCase):
    def setUp(self):
        self.controls={"approval":{"target_ids":["review"],"implementation_state":"implemented",
                                   "enforcement":"code","unresolved_targets":[{"target_id":"handler"}]}}
        self.link={"control_id":"approval","action_id":"write","source_refs":["S2"],
                   "purpose":"prevent","applicability":"conditional","enforcement":"on_path",
                   "conditions":"Only for live writes.","rationale":"Check precedes remote call."}
        self.risk={"action_ids":["write","simulate"],"control_ids":["approval"],"source_refs":["S1","S2"],
                   "control_assessments":[self.link]}
        self.sources=[{"source_id":"repo","path":p,"line_start":1,"line_end":5,"content_hash":"a"*64}
                      for p in ["README.md","write.py"]]
        self.index={("repo",s["path"]):s["content_hash"] for s in self.sources}

    def test_two_routes_same_control(self):
        self.risk["control_assessments"].append(dict(self.link,action_id="simulate",enforcement="bypassed",
                applicability="does_not_apply",conditions="Simulation only.",rationale="Returns without writing."))
        check_links(self.risk,self.controls)
        self.risk["control_assessments"]=commit_links(self.risk)
        check_links(self.risk,self.controls,sources=self.sources)
        rows=project_links(self.risk,self.sources,self.controls,self.index)
        self.assertEqual([r["enforcement"] for r in rows],["on_path","bypassed"])
        self.assertEqual(rows[0]["confidence"],2)
        self.assertEqual(rows[0]["source_positions"],[2])
        self.assertEqual(rows[0]["unresolved_targets"],1)
        self.assertEqual(rows[0]["scope_ids"],["review"])

    def test_reject_unsupported_links(self):
        for patch in ({"control_id":"other"},{"source_refs":["S3"]},{"action_id":"other"},
                      {"applicability":"unknown"},{"enforcement":"bypassed","applicability":"applies"}):
            with self.subTest(patch=patch),self.assertRaises(EvidenceError):
                check_links(dict(self.risk,control_assessments=[dict(self.link,**patch)]),self.controls)
        self.controls["approval"]["enforcement"]="prompt"
        with self.assertRaises(EvidenceError):
            check_links(self.risk,self.controls)
        with self.assertRaises(EvidenceError):
            check_links(dict(self.risk,control_assessments=[dict(self.link,source_positions=[3])]),
                        self.controls,sources=self.sources)

    def test_do_not_borrow_confidence_from_other_sources(self):
        self.link["source_refs"]=["S1"]
        self.risk["control_assessments"]=commit_links(self.risk)
        row=project_links(self.risk,self.sources,self.controls,self.index)[0]
        self.assertEqual((row["confidence"],row["enforcement"]),(1,"unknown"))
        del self.risk["control_assessments"]
        row=project_links(self.risk,self.sources,self.controls,self.index)[0]
        self.assertEqual((row["confidence"],row["action_id"]),(0,None))
