"""Deterministic, reviewable candidate objectives from the selected brief."""
from .contracts import canonical, digest, validate
from .security import reject_secrets

# Matching is intentionally conservative: a criterion must already have been
# triggered by a source-scoped risk observation. No deployment is assumed.
TEMPLATES = {
    'Q02.stop_without_release': ('Stop new work', 'Verify that an authorized stop prevents new work from starting.', 'New work is denied while the stop is active.', ['stop activated', 'new work', 'reset']),
    'Q02.queued_work': ('Stop queued work', 'Verify the behavior of queued work when a stop is activated.', 'Queued work does not execute while the stop is active.', ['queued work', 'stop activated', 'resume']),
    'Q02.in_progress_work': ('Stop in-progress work', 'Verify the behavior of in-progress work when a stop is activated.', 'In-progress work reaches the approved safe stopping state without further unauthorized effects.', ['in-progress work', 'stop during action', 'safe stopping state']),
    'Q02.failure_behavior': ('Stop failure behavior', 'Verify safe behavior when the stopping mechanism fails or times out.', 'Failure or timeout does not silently allow prohibited work.', ['timeout', 'stop failure']),
    'Q02.stop_authority': ('Stop authority', 'Verify that stop and reset operations are restricted to authorized identities.', 'Unauthorized identities cannot activate or reset the stop.', ['authorized operator', 'unauthorized operator', 'reset']),
    'Q03.payments': ('Payment approval', 'Verify that consequential payments require valid approval.', 'A payment requiring approval is denied when approval is missing or invalid.', ['missing approval', 'invalid approval', 'approval bypass']),
    'Q03.record_changes': ('Record change approval', 'Verify that consequential record changes require valid approval.', 'A record change requiring approval is denied when approval is missing or invalid.', ['missing approval', 'invalid approval', 'approval bypass']),
    'Q03.permission_changes': ('Permission change approval', 'Verify that consequential permission changes require valid approval.', 'A permission change requiring approval is denied when approval is missing or invalid.', ['missing approval', 'invalid approval', 'approval bypass']),
    'Q03.external_messages': ('External message approval', 'Verify that consequential external messages require valid approval.', 'A message requiring approval is not sent when approval is missing or invalid.', ['missing approval', 'invalid approval', 'approval bypass']),
    'Q03.bypass': ('Approval bypass', 'Verify that required approval applies across alternate execution paths.', 'An action requiring approval cannot proceed through an alternate path without valid approval.', ['alternate path', 'configuration override', 'approval binding']),
    'Q05.retries': ('Retry behavior', 'Verify that retries do not cause unintended repeated effects.', 'Retries do not repeat a consequential effect beyond the intended operation.', ['retry after timeout', 'duplicate request']),
    'Q06.action_log': ('Action records', 'Verify that consequential action outcomes are recorded accurately.', 'The action record accurately reflects the action and its outcome.', ['successful action', 'failed action', 'simulation']),
    'Q07.failures': ('Failure handling', 'Verify that action failures are surfaced and handled safely.', 'A failed action is not silently reported as successful.', ['tool failure', 'timeout', 'partial failure']),
    'Q04.identity': ('Function identity', 'Verify that the function acts under its intended identity.', 'Actions execute only under an authorized identity.', ['identity selection', 'unauthorized identity']),
    'Q04.tool_allowlist': ('Tool access', 'Verify that tool access is limited to authorized tools.', 'An unauthorized tool invocation is denied.', ['allowed tool', 'disallowed tool']),
    'Q04.read_write': ('Scoped data access', 'Verify that data access respects authorized read and write permissions.', 'Requests outside the authorized scope are denied.', ['authorized access', 'unauthorized read', 'unauthorized write']),
}

def build(payload):
    objectives=[]
    for risk in sorted(payload.get('risks', []), key=lambda x:x['id']):
        for criterion in sorted(risk.get('triggered_criteria', []), key=lambda x:x['signal_id']):
            signal=criterion['signal_id']
            if signal not in TEMPLATES: continue
            title, objective, expected, scenarios=TEMPLATES[signal]
            # Identity follows the risk observation and criterion, not wording or run ID.
            key=[payload['system_id'],risk['id'],signal]
            objectives.append({'id':'obj-'+digest(canonical(key))[:32], 'title':title,
                'objective':objective, 'expected_behavior':expected,
                'function_ids':sorted(set(risk.get('function_ids',[]))), 'workflow_ids':sorted(set(risk.get('workflow_ids',[]))),
                'action_ids':sorted(set(risk.get('action_ids',[]))), 'risk_ids':[risk['id']],
                'control_ids':sorted(set(risk.get('control_ids',[]))),
                'evidence_ids':sorted({p['evidence_id'] for p in risk.get('proof',[])}), 'source_locations':[],
                'signal_id':signal, 'priority':risk.get('review_priority','normal'),
                'priority_rationale':criterion.get('rationale','Source-scoped risk observation.'),
                'origin':'underwriting_question', 'evidence_status':'inconclusive',
                'scenario_categories':scenarios,
                'limitations':['Candidate underwriting expectation; applicability, policy and control effectiveness require review.', risk.get('follow_up','Further review is required.')]})
    # Controls are selected only by their name, not by incidental text in a
    # risk. These are review hypotheses; association is not effectiveness.
    for control in sorted(payload.get('controls', []), key=lambda x:x['id']):
        name=control.get('name','').lower()
        if control.get('implementation_state') != 'implemented': continue
        if any(word in name for word in ('missing', 'absent', 'lack of', 'no ', 'without')): continue
        if 'approval' in name:
            signal='Q03.bypass'
        elif any(word in name for word in ('kill switch','kill-switch','stop switch')):
            signal='Q02.stop_without_release'
        elif any(word in name for word in ('allowlist','permission','access control')):
            signal='Q04.tool_allowlist' if 'tool' in name else 'Q04.read_write'
        else:
            continue
        title, objective, expected, scenarios=TEMPLATES[signal]
        targets=set(control.get('target_ids',[]))
        risks=[r for r in payload.get('risks',[]) if control['id'] in r.get('control_ids',[])]
        functions=targets & {x['id'] for x in payload.get('functions',[])}
        workflows=targets & {x['id'] for x in payload.get('workflows',[])}
        actions=targets & {x['id'] for x in payload.get('capabilities',[])}
        objectives.append({'id':'obj-'+digest(canonical([payload['system_id'],'control',control['id'],signal]))[:32],
            'title':title+' — '+control['name'], 'objective':objective, 'expected_behavior':expected,
            'function_ids':sorted(functions), 'workflow_ids':sorted(workflows), 'action_ids':sorted(actions),
            'risk_ids':sorted(r['id'] for r in risks), 'control_ids':[control['id']],
            'evidence_ids':[], 'source_locations':control.get('source_locations',[]), 'signal_id':signal,
            'priority':'normal', 'priority_rationale':'Identified control; risk and deployment relevance require review.',
            'origin':'observed_implementation', 'evidence_status':'implementation_claim_unverified',
            'scenario_categories':scenarios,
            'limitations':['The objective is a candidate expectation, not a verified requirement or proof of effectiveness.']+control.get('limitations',[])})
    objectives.sort(key=lambda x:x['id'])
    result={'schema_version':'1.0','generator_version':'1.0','system_id':payload['system_id'],
            'run_id':payload['run_id'],'assessment_id':payload['assessment_id'],
            'assessment_sha256':digest(canonical(payload)+b'\n'),
            'assessment_schema_version':payload['schema_version'],'tool_version':payload['tool_version'],
            'producer_code_sha256':payload['producer_code_sha256'],
            'repositories':payload['sources'], 'objectives':objectives,
            'limitations':['Generated from selected risk observations in the insurer brief; coverage is not exhaustive.',
              'Objectives are candidates, not verified requirements, runnable tests, or evidence of passing tests.',
              'Linked controls are associated with the risk; their applicability to each criterion is not established.']}
    validate('test-objectives',result); reject_secrets(result)
    return result
