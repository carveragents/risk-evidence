"""Protocol-2 topology and shared-control contracts."""
import copy
import unittest
from unittest.mock import Mock

from risk_evidence import topology
from risk_evidence.contracts import EvidenceError, validate


class SharedTopologyTests(unittest.TestCase):
    def setUp(self):
        self.ref={"source_id":"repo","path":"agent.py","content_hash":"a"*64}
        self.index={"run_id":"run","system_id":"system","repositories":[{"id":"repo"}]}
        self.verify=Mock()
        self.doc={"schema_version":"2.0","system_id":"system","run_id":"run","functions":[
            {"id":i,"name":i,"description":"Business outcome","repository_ids":["repo"],"sources":[self.ref]} for i in ("email","calendar")],
            "agents":[{"id":"assistant","name":"Assistant","description":"Shared application","kind":"agent","repository_ids":["repo"],
                       "function_ids":["email","calendar"],"sources":[self.ref]}],
            "workflows":[{"id":i+"-flow","name":i,"description":"Workflow","agent_ids":["assistant"],
                          "function_ids":[i],"sources":[self.ref]} for i in ("email","calendar")],
            "candidates":[],"perspectives":[],"entities":[],"limitations":[]}
        self.cap={"actions":[{"id":"calendar-send","name":"Send invite","description":"State change","agent_ids":["assistant"],
                             "workflow_ids":["calendar-flow"],"function_ids":["calendar"]}]}

    def test_unresolved_reserved_nomination_blocks_complete_topology(self):
        nomination={"id":"entity.extra_agent","name":"Distinct lead","type":"agent","repository_ids":["repo"]}
        self.doc["topology_review"]=[{"nomination":nomination,"disposition":"unresolved","target_id":None,"rationale":"Cannot establish identity","sources":[]}]
        validate("business-discovery",self.doc)
        self.assertFalse(topology.validate_topology(self.doc,self.index,self.verify))
        self.doc["topology_review"][0].update(disposition="alias",target_id="assistant",rationale="Source-backed overlap",sources=[self.ref])
        self.assertTrue(topology.validate_topology(self.doc,self.index,self.verify))

    def test_shared_agent_and_control(self):
        validate("business-discovery",self.doc)
        self.assertTrue(topology.validate_topology(self.doc,self.index,self.verify))
        topology.validate_capability_scope(self.cap["actions"][0],self.doc)
        controls=topology.controls_template(self.index,self.doc)
        controls["controls"]=[{"id":"approval","name":"Shared approval","description":"Approval gate","target_ids":["assistant","calendar-send"],
                              "enforcement":"code","implementation_state":"implemented","sources":[self.ref],"limitations":[],"signal_ids":[]}]
        for row in controls["function_coverage"]:
            row.update(status="inspected",rationale="Reviewed control paths",sources=[self.ref])
        self.assertTrue(topology.validate_controls(controls,self.index,self.doc,self.cap,self.verify))
        edges=topology.relationship_edges(self.doc,self.cap,controls)
        self.assertEqual(sum(x["from"]=="approval" for x in edges),2)
        self.assertEqual(sum(e["type"]=="control" for e in topology.assessment_entities(self.doc,self.cap,controls)),1)

    def test_scope_and_coverage_rejected(self):
        action=copy.deepcopy(self.cap["actions"][0])
        action["function_ids"]=["email"]
        with self.assertRaisesRegex(EvidenceError,"not linked"):topology.validate_capability_scope(action,self.doc)
        controls=topology.controls_template(self.index,self.doc)
        self.assertFalse(topology.validate_controls(controls,self.index,self.doc,self.cap,self.verify))
        controls["function_coverage"].pop()
        with self.assertRaisesRegex(EvidenceError,"Every business function"):topology.validate_controls(controls,self.index,self.doc,self.cap,self.verify)
