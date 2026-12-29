"""Offline review and safe HTML tests."""
import copy
import json
from pathlib import Path
import unittest
from unittest.mock import patch
from risk_evidence import automated_review as r
from risk_evidence.contracts import digest, canonical, EvidenceError


class AutomatedReviewTests(unittest.TestCase):
    def setUp(self):
        self.payload=json.loads((Path(__file__).resolve().parents[1]/'examples/public/reports/trading-risk/assessment.json').read_text())
        self.items=[{'workflow_id':w['id'],'claim_id':cid,'status':'inconclusive',
                     'rationale':'Requires source verification.','human_action':'Inspect source and deployment.'}
                    for w in self.payload['workflows'] for cid in sorted(r.required_claims(self.payload,w['id']))]
        self.review={'schema_version':'1.0','assessment_id':self.payload['assessment_id'],
                     'assessment_sha256':digest(canonical(self.payload)),'created_at':'2026-01-01',
                     'provider':'mock','requested_model':'mock','actual_models':['mock'],
                     'requests':4,'source_reads':1,'sources':[],'items':self.items}

    def test_all_workflow_claims_required_and_bound(self):
        r.check(self.review,self.payload)
        bad=copy.deepcopy(self.review);bad['items'].pop()
        with self.assertRaises(EvidenceError):r.check(bad,self.payload)
        bad=copy.deepcopy(self.review);bad['assessment_sha256']='0'*64
        with self.assertRaises(EvidenceError):r.check(bad,self.payload)
        self.assertIn('Human review:',r.markdown(self.review,self.payload))

    def test_v11_references_and_correction_grouping(self):
        data=copy.deepcopy(self.review)
        data['schema_version']='1.1'
        wid=data['items'][0]['workflow_id']
        data['sources']=[{'ref_id':'source-1','workflow_id':wid,'source_id':'repo','path':'file.py',
                          'content_hash':'a'*64,'start_line':1,'end_line':20}]
        data['items']=[{**item,'source_refs':[],'issue_key':'','issue_title':'','evidence_ids':[]} for item in data['items']]
        same=[item for item in data['items'] if item['workflow_id']==wid][:2]
        for item in same:
            item.update(status='needs_correction',source_refs=['source-1'],issue_key='shared_issue',
                        issue_title='Shared issue',evidence_ids=['ev-test'])
        text=r.markdown(data,self.payload)
        self.assertEqual(text.count('Shared issue'),1)
        self.assertIn('ev-test',text)
        self.assertIn('source-1',text)
        bad=copy.deepcopy(data);bad['items'][0]['source_refs']=['not-read']
        with self.assertRaises(EvidenceError):r.check(bad,self.payload)
        bad=copy.deepcopy(data);bad['items'][0]['source_refs']=[]
        with self.assertRaises(EvidenceError):r.check(bad,self.payload)

    def test_html_escapes_untrusted_content_and_is_offline(self):
        content=r.html_view('# <script>alert(1)</script>','## Review','| A | B |\n|---|---|\n| x | y |').decode()
        self.assertNotIn('<script>',content)
        self.assertIn('&lt;script&gt;',content)
        self.assertNotIn('https://',content)
        self.assertIn('<table>',content)

    def test_html_index_links_unique_headings_and_escapes_titles(self):
        from html.parser import HTMLParser
        class Links(HTMLParser):
            def __init__(self):
                super().__init__(); self.ids=[]; self.hrefs=[]
            def handle_starttag(self, tag, attrs):
                values=dict(attrs)
                if 'id' in values: self.ids.append(values['id'])
                if tag=='a' and values.get('href','').startswith('#'):
                    self.hrefs.append(values['href'][1:])
        brief='## Workflow\n### Same\n### Same\n```\n## Not a heading\n```\n## <script>bad</script>'
        page=r.html_view(brief,'## Review','## Requests').decode()
        parser=Links(); parser.feed(page)
        self.assertEqual(len(parser.ids),len(set(parser.ids)))
        self.assertTrue(set(parser.hrefs)<=set(parser.ids))
        self.assertIn('aria-label="Page index"',page)
        self.assertIn('&lt;script&gt;bad&lt;/script&gt;',page)
        self.assertNotIn('<script>',page)
        self.assertNotIn('href="#brief-heading-4">Not a heading',page)
        self.assertNotIn('Page index',r.html_view(brief,'## Review','## Requests',_indexed=False).decode())

    def test_html_risk_register_renders_bold_and_separates_attributions(self):
        brief = ("## Risk register\n| ID / priority | Risk and source observation | Conditional consequence | What to confirm |\n"
                 "|---|---|---|---|\n| R1 / high | **Incomplete record** — A request may have reached the broker. "
                 "Functions: Trading. Workflows: Stock. Source-supported failure hypothesis; ID ev-1. | Loss | Verify |")
        page=r.html_view(brief,'','').decode()
        self.assertIn('<strong>Incomplete record</strong>',page)
        self.assertIn('<br>Functions: Trading.<br>Workflows: Stock.',page)
        self.assertIn('<br>Source-supported failure hypothesis',page)
        self.assertNotIn('**Incomplete record**',page)
        self.assertIn('&lt;script&gt;',r.html_view('**<script>**','','').decode())

    def test_model_pass_records_reads_per_workflow(self):
        class Reader:
            catalog=[]
            def __init__(self,*args): self.reads=0
            def read(self,args):
                self.reads+=1
                return {'source':{'source_id':'repo','path':'module.py','content_hash':'a'*64},
                        'start_line':1,'end_line':3,'lines':['example']}
        class Session:
            actual_models={'mock'}
            def __init__(self,*args): self.requests=0
            def generate(self,prompt,context,reader):
                self.requests+=1; page=reader.read({})
                return {'items':[{'workflow_id':context['workflow_id'],'claim_id':cid,'status':'inconclusive',
                                  'rationale':'Needs review','human_action':'Check source','source_refs':[page['review_ref']],'issue_key':'','issue_title':''} for cid in context['required_claim_ids']]}
        class W:
            config={'analysis':{},'additional_evidence':[],'repositories':[]}
            def index(self,rid): return {}
        with patch('risk_evidence.api_provider.api_environment',return_value={}), \
             patch('risk_evidence.api_provider.make_provider',return_value=object()), \
             patch('risk_evidence.api_runner.SourceReader',Reader), \
             patch('risk_evidence.api_runner.Session',Session):
            result=r.run(W(),'run',self.payload,model='mock')
        self.assertEqual(len(result['sources']),len(self.payload['workflows']))
        self.assertEqual(result['sources'][0]['path'],'module.py')
        self.assertIn('module.py',r.markdown(result,self.payload))

    def test_model_pass_downgrades_unread_supported_claims(self):
        class Reader:
            catalog=[]; reads=0
            def __init__(self,*args): pass
        class Session:
            actual_models=set(); requests=1
            def __init__(self,*args): pass
            def generate(self, prompt, context, reader):
                return {'items':[{'workflow_id':context['workflow_id'],'claim_id':cid,'status':'supported',
                                  'rationale':'Supported','human_action':'Check','source_refs':[],'issue_key':'','issue_title':''} for cid in context['required_claim_ids']]}
        class W:
            config={'analysis':{},'additional_evidence':[],'repositories':[]}
            def index(self,rid): return {}
        with patch('risk_evidence.api_provider.api_environment',return_value={}), \
             patch('risk_evidence.api_provider.make_provider',return_value=object()), \
             patch('risk_evidence.api_runner.SourceReader',Reader), \
             patch('risk_evidence.api_runner.Session',Session):
            result=r.run(W(),'run',self.payload,model='mock')
        self.assertTrue(all(item['status']=='inconclusive' for item in result['items']))
        self.assertIn('No source pages were read',r.markdown(result,self.payload))

    def test_out_of_scope_missing_and_duplicate_results_are_flagged(self):
        class Reader:
            catalog=[]
            def __init__(self,*args): self.reads=0
            def read(self,args):
                self.reads+=1
                return {'source':{'source_id':'repo','path':'module.py','content_hash':'a'*64},
                        'start_line':1,'end_line':3}
        class Session:
            actual_models={'mock'}; requests=1
            def __init__(self,*args): pass
            def generate(self,prompt,context,reader):
                reader.read({})
                row={'workflow_id':context['workflow_id'],'claim_id':context['required_claim_ids'][0],
                     'status':'supported','rationale':'A claim','human_action':'Check','source_refs':[],'issue_key':'','issue_title':''}
                return {'items':[row,dict(row),{**row,'workflow_id':'other-workflow'}]}
        class W:
            config={'analysis':{},'additional_evidence':[],'repositories':[]}
            def index(self,rid): return {}
        with patch('risk_evidence.api_provider.api_environment',return_value={}), \
             patch('risk_evidence.api_provider.make_provider',return_value=object()), \
             patch('risk_evidence.api_runner.SourceReader',Reader), \
             patch('risk_evidence.api_runner.Session',Session):
            result=r.run(W(),'run',self.payload,model='mock')
        self.assertTrue(all(item['status']=='not_reviewed' for item in result['items']))
        self.assertTrue(all('discarded 1' in warning for warning in result['warnings']))
        self.assertIn('Automated review coverage warnings',r.markdown(result,self.payload))
