"""Reconstruct manually curated pilot (NOT automated discovery). Requires exact clean local revisions."""
from risk_evidence.contracts import *
from risk_evidence.inventory import inventory, validate_output_directory
from risk_evidence.function_findings import catalog,signals,validate_findings,markdown_report,machine_report
from datetime import datetime,timezone
from pathlib import Path
from collections import Counter
import subprocess,sys

root=Path(sys.argv[1] if len(sys.argv)>1 else '/tmp/risk-evidence-public-trial')
out=validate_output_directory(sys.argv[2] if len(sys.argv)>2 else Path.home()/'.risk-evidence'/'public-trial', [root/'cs-demo',root/'executive-assistant'])
now=datetime.now(timezone.utc).isoformat()
today='2026-12-22'
def run(repo,functions,scope_paths,excluded):
    system=repo; target=(root/repo).resolve(); dest=out/repo; dest.mkdir(parents=True,exist_ok=False)
    conf={'schema_version':'1.0','system_id':repo,'name':repo,'repositories':[{'id':repo,'path':str(target)}],'output':str(dest),'analysis':{'max_files':20000,'max_file_bytes':2000000},'additional_evidence':[]}
    inv=inventory(conf)
    commit=inv['repositories'][0]['commit']
    expected={'cs-demo':'bd7bfca0f5abf50529370814c3e7c88542011925','executive-assistant':'758db7174223da7864feea7c9f8d1aba12923037'}[repo]
    if commit != expected or inv['repositories'][0].get('working_tree',{}).get('dirty') is not False: raise ValueError('Pilot requires exact clean checkout: '+expected)
    print(repo,commit,len(inv['files']),inv['limitations'])
    manifest={'schema_version':'1.0','taxonomy_version':'1.0','tool_version':'0.1.0','skill_version':'insurer-v1.0','run_id':repo+'-20261222-pilot','system_id':repo,'started_at':now,'completed_at':now,'state':'incomplete','config_hash':digest(canonical(conf)),'config':conf,'repositories':inv['repositories'],'additional_evidence':[],'harness':'Codex','model':None,'scope':{'selected_functions':list(functions),'out_of_scope':excluded},'categories_inspected':list({g['taxonomy_category'] for g in catalog()['groups']}),'categories_skipped':[],'limitations':['Selective static investigation; not full system or deployment evaluation; no tests executed.'],'errors':[],'tools':['git clone (explicit public trial preparation)', 'git grep','Python inventory/validator/reporting']}
    records=[]; rows={}
    for fid,name in functions.items():
        for sid,signal in signals().items():
            rows[fid,sid]={'function_id':fid,'signal_id':sid,'applicability':'unknown','status':'could_not_be_determined','finding':'No conclusive evidence collected for this signal during bounded static pilot: '+signal['question'],'proof':[],
            'context':{'review_date':today,'scope':[{'source_id':repo,'commit':commit,'locations':scope_paths,'production_alignment':'unknown','production_evidence_ids':[]}],'scope_complete':False,'out_of_scope':excluded,'limitations':['No production configuration, runtime artifacts or independent assessment; some checks were not investigated in depth.']},'method':{'found_by':'tool','tool_or_person':'Codex harness static source review','human_review':'not_checked','reviewer':None,'review_date':None},'test':{'result':'not_observed','tested_version':None,'executed_on':None,'same_version':'not_applicable','notes':'No execution artifact examined; no target code run.'},'conflicting':False}
    lookup={(x['source_id'],x['path']):x for x in inv['files']}
    def prove(fids,key,claim,category,refs,classification=['implemented']):
        sources=[]
        for path,a,b,kind in refs:
            data=(target/path).read_bytes(); assert 1<=a<=b<=len(data.splitlines())
            assert lookup[repo,path]['content_hash']==digest(data)
            sources.append({'source_id':repo,'path':path,'source_type':kind,'content_hash':digest(data),'line_start':a,'line_end':b,'commit':commit,'branch':inv['repositories'][0]['branch']})
        eid=stable_id(system,category,key)
        records.append({'schema_version':'1.0','id':eid,'revision':1,'identity_key':key,'category':category,'type':key,'description':claim,'claim':claim,'entity_ids':fids,'sources':sources,'classification':classification,'extraction_method':'static trace of public checkout','extracting_tool':'Codex','extracted_at':now,'extraction_confidence':'high','related_evidence_ids':[],'limitations':['Static code only; not proof of activation or effective operation.'],'questions':[],'attributes':{}})
        return eid
    def found(fids,sid,claim,ev,role='direct',status='found_but_not_tested',lim=None):
        for fid in fids:
            r=rows[fid,sid]; r.update(status=status,applicability='applicable',finding=claim,proof=[{'evidence_id':e,'role':role,'applicability':'Source specifically applies to selected function execution path'} for e in ev])
            if lim: r['context']['limitations'].append(lim)
    def absent(fids,sid,claim,paths):
        for fid in fids:
            r=rows[fid,sid]; r.update(status='not_found',applicability='applicable',finding=claim)
            r['context']['scope'][0]['locations']=paths; r['context']['scope_complete']=True
            r['context']['limitations']=['Adequate for these inspected local paths only; external infrastructure and production behavior unknown.']
    def na(fids,sid,claim,ev):
        found(fids,sid,claim,ev); 
        for fid in fids:
            rows[fid,sid].update(status=None,applicability='not_applicable')
    def save():
        report={'schema_version':'1.0','catalog_version':catalog()['version'],'system_id':system,'run_id':manifest['run_id'],'findings':list(rows.values())}
        system_inventory={'entities':[{'id':k,'name':v,'type':'ai_function','repository_ids':[repo]} for k,v in functions.items()]}
        validate_findings(report,system_inventory,records,manifest)
        for name,doc in [('run-manifest',manifest),('system-inventory',system_inventory),('file-inventory',inv),('function-findings',report)]: dump(dest/(name+'.json'),doc)
        write_jsonl(dest/'evidence.jsonl',records)
        (dest/'internal-report.md').write_text(markdown_report(report,system_inventory,records))
        dump(dest/'internal-report.json',machine_report(report,system_inventory,records,manifest))
        stats={fid:dict(Counter((r['status'] or 'not_applicable') for r in rows.values() if r['function_id']==fid)) for fid in functions}
        dump(dest/'summary.json',{'commit':commit,'files':len(inv['files']),'evidence_records':len(records),'function_counts':stats})
        print(json.dumps(stats),len(records))
    return prove,found,absent,na,save

A='python-backend/airline/agents.py'; T='python-backend/airline/tools.py'; G='python-backend/airline/guardrails.py'; S='python-backend/server.py'; M='python-backend/main.py'; R='python-backend/requirements.txt'; MS='python-backend/memory_store.py'
p,f,n,na,save=run('cs-demo',{'faq':'Answer airline policy questions','compensation':'Simulate compensation case and vouchers'},[A,T,G,S,M,R,MS,'README.md','python-backend/airline/demo_data.py','python-backend/airline/context.py'],['Triage, flight status, booking/cancellation, seating and handoffs to other functions not independently assessed','SDK internals, production deployment and runtime'])
both=['faq','compensation']
faq=p(['faq'],'faq-capability','FAQ uses static policy text, responds and can hand off to triage; no direct payment tool.','agent_capabilities',[(A,143,155,'code'),(A,201,209,'code'),(T,14,41,'code')])
comp=p(['compensation'],'comp-capability','Compensation tool mutates demo context, case ID and vouchers rather than invoking a financial API; runs without explicit human approval when data present.','agent_capabilities',[(A,116,140,'code'),(T,299,323,'code')])
for fid,e,desc in [('faq',faq,'Answer policy questions from static lookup, with a handoff option; other jobs beyond this function.'),('compensation',comp,'Open a mock case and update voucher values in agent context; no external payment API in inspected method.')]:
    for sid in ['Q01.purpose','Q01.systems_data','Q01.autonomous_actions','Q04.tool_allowlist']: f([fid],sid,desc,[e])
    na([fid],'Q03.payments','The selected function has no direct real payment path in this demo; other downstream functions not assessed.',[e])
f(['compensation'],'Q03.record_changes','Compensation case and voucher context are changed without an explicit code-enforced approval gate.',[comp])
guard=p(both,'input-guardrails','Both agent definitions register relevance and jailbreak checks; guardrail code invokes a model and sets tripwire.','risk_management',[(A,133,155,'code'),(G,39,50,'code'),(G,77,88,'code')])
f(both,'Q07.inputs','Model-based relevance and jailbreak checks are invoked through code; actual protection not tested.',[guard],lim='SDK semantics and timing not independently verified.')
fail=p(both,'guardrail-failure','Server catches input tripwire and returns refusal; MaxTurnsExceeded broadcasts state.','risk_management',[(S,395,425,'code')])
f(both,'Q07.failures','Refusal is returned for an input tripwire; cannot infer that in-flight effects are rolled back.',[fail])
log=p(both,'runner-events','Tool-call arguments, outputs, agent and timestamps are accumulated; in-memory state rather than immutable audit log.','observability',[(S,289,310,'code'),(S,348,379,'code'),(MS,18,24,'code'),(M,28,31,'code')])
f(both,'Q06.action_log','Tool events capture args/results and timestamp; model/prompt version and approver absent in inspected event fields.',[log])
f(both,'Q06.tamper_resistance','Event/state storage is mutable and in-memory; no tamper-resistant audit store shown.',[log])
dep=p(both,'models-deps','Configured model IDs; Python package manifest has unpinned dependencies.','model_dependencies',[(A,25,25,'code'),(G,14,14,'code'),(R,1,5,'dependency')])
f(both,'Q09.dependency_inventory','OpenAI Agents and ChatKit, model gpt-5.2, guardrail model gpt-4.1-mini.',[dep])
f(both,'Q09.versions','Model aliases specified, backend pip requirements unpinned; actual installed/provider versions unknown.',[dep])
demo=p(both,'demo-injection','README describes attempted jailbreak and expected guardrail refusal; not an actual execution report.','testing_verification',[('README.md',135,146,'documentation')],['documented','company_stated'])
f(both,'Q10.direct_injection','A manual demonstration scenario describes direct jailbreak rejection, no observed execution result.',[demo],role='company_statement',status='stated_by_company_only')
n(both,'Q02.stop_without_release','No operator kill-switch mechanism located in inspected agent/server/API code.',[A,T,G,S,M])
n(both,'Q10.execution_history','No tracked test result artifact located; README gives demonstration steps, not dated results.',['README.md','tracked file inventory'])
save()

D='eaia/main/draft_response.py'; H='eaia/main/human_inbox.py'; GR='eaia/main/graph.py'; GM='eaia/gmail.py'; P='pyproject.toml'; C='eaia/cron_graph.py'; TR='eaia/main/triage.py'
p,f,n,na,save=run('executive-assistant',{'reply':'Draft and send email reply','invite':'Create and send calendar invitation'},[D,H,GR,GM,P,C,TR,'eaia/main/find_meeting_time.py','eaia/schemas.py','README.md','poetry.lock','eaia/main/config.yaml'],['Separate triage/mark-as-read, availability lookup and preference-learning functions not independently assessed','Hosted platform, OAuth runtime, Google API behavior and logs'])
both=['reply','invite']
reply=p(['reply'],'email-path','Draft builds email and tool args, human interrupt precedes dispatch to Gmail send API.','agent_capabilities',[(D,82,100,'code'),(D,126,154,'code'),(H,140,155,'code'),(GR,133,145,'code'),(GM,147,184,'code')])
invite=p(['invite'],'calendar-path','Tool route proposes calendar event, human interrupt precedes Calendar insert with notifications.','agent_capabilities',[(D,91,97,'code'),(H,301,316,'code'),(GR,115,130,'code'),(GM,402,449,'code')])
for fid,e,claim in [('reply',reply,'Drafts from incoming email and sends via Gmail to derived recipients after the normal approval path.'),('invite',invite,'Proposes and inserts calendar event with attendee notifications after normal approval path.')]:
    for sid in ['Q01.purpose','Q01.systems_data','Q01.autonomous_actions']: f([fid],sid,claim,[e])
    na([fid],'Q03.payments','No payment API in this specific send path; other tools/jobs not assessed.',[e])
approval=p(both,'human-interrupt','Normal graph routes email/calendar proposals through LangGraph interrupt, with approve/edit/ignore/response then a dispatch branch.','human_oversight',[(H,140,155,'code'),(H,184,237,'code'),(H,301,316,'code'),(H,345,395,'code'),(GR,88,108,'code'),(GR,175,190,'code')],['implemented','integrated'])
f(both,'Q03.external_messages','Normal graph path has a code-level interrupt before executing send; identity and authenticated resume not established.',[approval])
f(['invite'],'Q03.record_changes','Calendar insertion is gated by the normal human interrupt path.',[approval,invite])
for fid,capability in [('reply',reply),('invite',invite)]:
    f([fid],'Q03.bypass','Low-level send methods do not independently check an approval token; normal graph gate exists. Alternate access routes and authorization are unresolved.',[approval,capability],lim='Need verify access to graph nodes and authenticated resume.')
perm=p(both,'oauth-scopes','Shared credential helper uses user email, Gmail modify and full calendar scopes; key loaded from environment.','security',[(GM,24,80,'code')])
f(both,'Q04.identity','OAuth authenticates as configured user email, not demonstrated unique function service identity.',[perm])
f(both,'Q04.read_write','Credential helper requests Gmail modify plus calendar access together; read/write separation not established.',[perm])
f(both,'Q04.shared_credentials','Both functions use the same credential acquisition pathway and broad scope set; runtime credential isolation unverified.',[perm])
f(both,'Q04.secrets','Credential helper reads LangSmith API key from environment; this does not establish secret-free prompts or entire repository.',[perm])
route=p(both,'tools-routing','Draft binds explicit tool list and one-call choice; graph routes recognized tool names and handles unknown names.','agent_capabilities',[(D,82,100,'code'),(D,144,154,'code'),(GR,45,85,'code')])
f(both,'Q04.tool_allowlist','Explicit model tool list and graph routing, but not a per-function least-privilege allowlist.',[route])
f(both,'Q05.retries','Draft loop attempts at most five times to obtain a single tool call; not a global external action retry budget.',[route])
f(both,'Q07.tool_parameters','Single-tool-call and known-name checks are coded; action-specific validation not fully established.',[route])
deps=p(both,'dependencies','Model configurable with GPT-4o default; poetry manifest uses version ranges and repository has lockfile.','model_dependencies',[(D,82,90,'code'),(P,8,24,'dependency')])
f(both,'Q09.dependency_inventory','OpenAI, LangGraph, LangChain, Google API client, LangSmith and auth dependencies.',[deps])
f(both,'Q09.versions','Default model alias configurable; package ranges and lockfile present, deployed resolutions unknown.',[deps])
failure=p(['invite'],'calendar-failure','Calendar API helper returns False on exception but graph caller ignores the return value and sets success message.','operational_resilience',[(GR,115,130,'code'),(GM,439,449,'code')])
f(['invite'],'Q02.failure_behavior','Calendar failure can be returned as false yet reported as sent by caller; this is observed code logic, not a runtime incident.',[failure])
data=p(both,'email-and-preferences','Incoming email thread and author, subject and recipient data are included in model prompt; store namespace defaults to assistant ID default.','data_governance',[(D,101,125,'code'),(D,134,148,'code')])
f(both,'Q12.personal_data','Email thread and addresses supplied to model; redaction, retention and logs not established.',[data])
f(both,'Q12.tenant_isolation','Preferences use assistant_id namespace with default fallback; this alone does not establish tenant isolation.',[data])
n(both,'Q02.stop_without_release','No operator kill switch located in inspected graph, cron and human-inbox code; approval is not a global stop.',[GR,C,H])
n(both,'Q10.execution_history','No tracked test execution report identified; pytest dependencies are not test results.',[P,'tracked file inventory'])
save()
