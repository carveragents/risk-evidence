"""Traceability projection and input binding, entirely offline."""
import copy
import json
from pathlib import Path
import unittest
from risk_evidence import reconciled_assessment as reconciled
from risk_evidence.automated_review import required_claims
from risk_evidence.contracts import canonical,digest,EvidenceError


class ReconciledAssessmentTests(unittest.TestCase):
    def setUp(self):
        self.payload=json.loads((Path(__file__).resolve().parents[1]/'examples/public/reports/trading-risk/assessment.json').read_text())
        self.review={'schema_version':'1.1','assessment_id':self.payload['assessment_id'],
                     'assessment_sha256':digest(canonical(self.payload)), 'created_at':'2026-01-01',
                     'provider':'mock','requested_model':'mock','actual_models':['mock'],
                     'requests':1,'source_reads':0,'sources':[],'items':[
                         {'workflow_id':w['id'],'claim_id':cid,'status':'inconclusive',
                          'rationale':'Not enough information','human_action':'Inspect the source',
                          'source_refs':[],'issue_key':'','issue_title':'','evidence_ids':['ev-1']}
                         for w in self.payload['workflows'] for cid in sorted(required_claims(self.payload,w['id']))]}

    def test_projection_binds_every_item_without_claiming_verification(self):
        model=reconciled.build(self.payload,self.review)
        self.assertEqual(len(model['records']),len(self.review['items']))
        self.assertTrue(all(row['source_review_status']=='not_reviewed' for row in model['records']))
        self.assertTrue(all(row['human_review']=='required' for row in model['records']))
        self.assertEqual(model['records'][0]['review_item_sha256'],digest(canonical(self.review['items'][0])))
        self.assertEqual(model['records'][0]['evidence_ids'],['ev-1'])
        reconciled.check(model,self.payload,self.review)

    def test_human_review_recommendations(self):
        review=copy.deepcopy(self.review)
        row=review['items'][0]
        wid=row['workflow_id']
        review['sources']=[{'ref_id':'source-1','workflow_id':wid,'source_id':'repo','path':'file.py',
                            'content_hash':'a'*64,'start_line':1,'end_line':4}]
        row.update(status='supported',source_refs=['source-1'])
        model=reconciled.build(self.payload,review)
        self.assertEqual(model['records'][0]['human_review'],'recommended')
        self.assertTrue(all(x['human_review']=='required' for x in model['records'][1:]))
        for version in ('1.0','1.1'):
            old=reconciled.build(self.payload,review,version=version)
            reconciled.check(old,self.payload,review)

    def test_changed_model_or_review_rejected(self):
        model=reconciled.build(self.payload,self.review)
        changed=copy.deepcopy(model);changed['records'][0]['evidence_ids']=['ev-2']
        with self.assertRaises(EvidenceError):reconciled.check(changed,self.payload,self.review)
        changed=copy.deepcopy(self.review);changed['items'][0]['human_action']='Different question'
        with self.assertRaises(EvidenceError):reconciled.check(model,self.payload,changed)
