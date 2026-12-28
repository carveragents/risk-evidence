import copy
import json
import unittest
from pathlib import Path
from risk_evidence.contracts import canonical, digest, validate
from risk_evidence.test_objectives import build

class TestObjectives(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.payload=json.loads(Path('examples/public/reports/crm-risk/assessment.json').read_text())

    def test_generation_and_linking(self):
        result=build(self.payload)
        validate('test-objectives',result)
        self.assertTrue(result['objectives'])
        risks={r['id']:r for r in self.payload['risks']}
        for o in result['objectives']:
            if o['origin']=='underwriting_question':
                r=risks[o['risk_ids'][0]]
                self.assertEqual(o['evidence_ids'],sorted(p['evidence_id'] for p in r['proof']))
                self.assertEqual(o['control_ids'],sorted(r['control_ids']))
            else:
                self.assertEqual(len(o['control_ids']),1)
                self.assertEqual(o['evidence_ids'],[])
        self.assertEqual(result['assessment_sha256'],digest(canonical(self.payload)+b'\n'))

    def test_stable_ids_and_serialize(self):
        original=build(self.payload)
        changed=copy.deepcopy(self.payload)
        changed['run_id']='another-run'
        changed['risks'].reverse()
        for risk in changed['risks']: risk['triggered_criteria'].reverse()
        self.assertEqual([o['id'] for o in original['objectives']], [o['id'] for o in build(changed)['objectives']])
        self.assertEqual(json.loads(canonical(original)), original)
        changed['system_id']='another-system'
        self.assertNotEqual([o['id'] for o in original['objectives']], [o['id'] for o in build(changed)['objectives']])

    def test_no_unsupported_control_or_signal(self):
        p=copy.deepcopy(self.payload)
        p['controls']=[]
        for risk in p['risks']:
            risk['control_ids']=[]
            risk['triggered_criteria']=[{'signal_id':'Q99.unknown','rationale':'unknown'}]
        self.assertEqual(build(p)['objectives'],[])
