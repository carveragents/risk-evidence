"""Traceable projection of assessment and review, without asserting source verification."""
from .contracts import canonical, digest, validate
from .workflow import require
from .security import reject_secrets


def build(payload, review, *, version="1.2"):
    from .automated_review import check
    check(review, payload)
    require(review['schema_version']=='1.1', 'Reconciliation requires review format 1.1')
    require(version in ('1.0','1.1','1.2'), 'Unsupported reconciled assessment version')
    records=[]
    for item in review['items']:
        # A review is not an independent re-check. No model outcome is promoted.
        records.append({'workflow_id':item['workflow_id'], 'claim_id':item['claim_id'],
                        'review_item_sha256':digest(canonical(item)),
                        'review_status':item['status'],
                        **({'reconciliation_status':'not_reviewed'} if version=='1.0' else {'human_review':'recommended' if item['status']=='supported' else 'required'}),
                        **({'source_review_status':'not_reviewed'} if version=='1.2' else {}),
                        'evidence_ids':list(item['evidence_ids']),
                        'source_refs':list(item['source_refs']),
                        'human_review_question':item['human_action']})
    model={'schema_version':version, 'system_id':payload['system_id'], 'run_id':payload['run_id'],
           'assessment_id':payload['assessment_id'], 'assessment_sha256':digest(canonical(payload)),
           'review_sha256':digest(canonical(review)), 'records':records}
    validate('reconciled-assessment-v'+version if version in ('1.0','1.1') else 'reconciled-assessment',model)
    reject_secrets(model)
    return model


def check(model,payload,review):
    version=model.get('schema_version')
    require(version in ('1.0','1.1','1.2'), 'Unsupported reconciled assessment version')
    validate('reconciled-assessment-v'+version if version in ('1.0','1.1') else 'reconciled-assessment',model)
    require(model==build(payload,review,version=version), 'Reconciled assessment differs from recorded assessment and review')
    return model
