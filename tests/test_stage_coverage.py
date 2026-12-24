"""Deterministic coverage explanations; no provider or target execution."""
import unittest
from unittest.mock import Mock
from io import StringIO
from contextlib import redirect_stderr

from risk_evidence.stage_coverage import local_gaps, coverage_gaps
from risk_evidence.scan import _print_stage


class CoverageTests(unittest.TestCase):
    def test_discovery_reports_all_local_gaps(self):
        doc={"schema_version":"2.0","functions":[{"id":"f"}],
             "candidates":[{"disposition":"unresolved","function_ids":[]}],
             "perspectives":[{"perspective":"intent","status":"incomplete"},
                             {"perspective":"backward","status":"complete"}],
             "agents":[{"id":"a","function_ids":[]}],
             "workflows":[],"topology_review":[{"disposition":"unresolved"}]}
        gaps=local_gaps("discover",{"function-discovery.json":doc})
        by_code={g["code"]:g for g in gaps}
        self.assertEqual(set(by_code),{"candidate_dispositions_unresolved","discovery_perspectives_incomplete",
            "functions_without_mapped_candidates","functions_without_agents","functions_without_workflows",
            "agents_without_workflows","topology_nominations_unresolved"})
        self.assertEqual(by_code["candidate_dispositions_unresolved"]["count"],1)
        self.assertEqual(by_code["discovery_perspectives_incomplete"]["perspectives"],["intent"])

    def test_locally_complete_capabilities_inherit_discovery_gap(self):
        w=Mock()
        w.registry.stage.side_effect=lambda rid,name: {"status":"incomplete" if name=="discover" else "complete"}
        doc={"sinks":[{"disposition":"mapped"}],
             "function_coverage":[{"status":"mapped"}],"workflow_coverage":[{"status":"no_actions"}]}
        gaps=coverage_gaps(w,"run","actions",{"action-inventory.json":doc},
                           {"discover":{},"semantic":{}},complete=False)
        self.assertEqual([g["code"] for g in gaps],["inherited_incomplete"])
        self.assertEqual(gaps[0]["stages"],["discover"])
        stream=StringIO()
        with redirect_stderr(stream):
            _print_stage("actions","incomplete",gaps,reused=True)
        self.assertIn("capabilities: already committed (incomplete)",stream.getvalue())
        self.assertIn("Inherited incomplete coverage from: discover",stream.getvalue())

    def test_semantic_controls_and_evidence_distinguish_states(self):
        semantic=local_gaps("semantic",{"semantic-index.json":{"files":[
            {"status":"interpreted"},{"status":"not_relevant"},{"status":"inconclusive"}]}})
        self.assertEqual(semantic[0]["count"],1)
        self.assertEqual(semantic[0]["total"],3)
        controls=local_gaps("controls",{"control-inventory.json":{
            "controls":[{"implementation_state":"uncertain"},{"implementation_state":"stated"}],
            "function_coverage":[{"status":"inspected"},{"status":"incomplete"}]}})
        self.assertEqual([g["count"] for g in controls],[1,1])
        evidence=local_gaps("evidence",{"function-findings.json":{"analysis_mode":"flow_first","findings":[]},
            "evidence.jsonl":[{"attributes":{"flow_risk":{"triggered_signals":[],"criteria_mapping_state":"unavailable"}}}]})
        self.assertEqual([g["code"] for g in evidence],["bounded_light_profile","criteria_mapping_unavailable"])
        self.assertEqual(evidence[0]["risk_scenarios"],1)
        evidence=local_gaps("evidence",{"function-findings.json":{"findings":[
            {"inspection_state":"external_only"},{"inspection_state":"not_inspected"},{"inspection_state":"inspected"}]}})
        self.assertEqual(evidence[0]["count"],1)
        self.assertEqual(evidence[0]["statuses"],{"not_inspected":1})
