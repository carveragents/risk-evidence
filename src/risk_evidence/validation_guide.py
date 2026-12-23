"""Describe actual validation checks without changing their acceptance rules."""

CHECK_MEANINGS = {
    "artifact_hashes": "Recompute each registered index artifact's SHA-256 and compare it with the registry.",
    "index_identity": "Match the index and manifest run/system IDs and configuration hash to the registered run.",
    "file_coverage": "Check that the source and structural indexes name exactly the same files, without duplicates, and agree on file hashes.",
    "manifest_linkage": "Check the index manifest's artifact names and hashes against the registered artifacts and the structural index's source fingerprint.",
    "structural_counts": "Check parsed, reused and failed counts, error records, per-source census counts and recorded completeness against the artifacts.",
    "prerequisite_artifact_hashes": "Read and hash every accepted prerequisite artifact; reject missing, unsafe or modified files.",
    "input_linkage": "Check that the prerequisites used by the stage are the same artifact references recorded when it began.",
    "live_source_freshness": "Re-enumerate current in-scope source and compare its fingerprint (file bytes, revision, scope and gaps), plus the system configuration hash, to the original index.",
    "commit_validation_rules": "Run the same document/content acceptance rules as stage commit, including the stage-specific checks listed above.",
    "snapshot_artifact_hashes": "Recompute the registered snapshot manifest and all snapshot artifact hashes.",
    "stage_artifact_hashes": "Recompute accepted stage artifact hashes against the registry.",
    "stage_input_linkage": "Check that each accepted stage points to the registered predecessor artifacts.",
    "schema_and_finding_linkage": "Check manifest, evidence, findings, relationships and coverage schemas/linkage.",
    "registry_observations": "Check snapshot evidence records against registry observations.",
}

STAGE_RULES = {
    "index": {
        "opening": "Validate the existing file census and structural index against the registry and current checkout. This does not rebuild the index or run a model.",
        "checks": [
            "Compare file identities and content hashes across the source index and structural index.",
            "Check registered manifests, counts, errors, completeness and live source/configuration freshness.",
        ],
        "complete_when": "No structural extraction failures and all registered source censuses complete. Heuristic fallback and intentionally unparsed files can still be present.",
        "not_checked": "Semantic interpretation, candidate correctness, undiscovered runtime functions and out-of-scope files are not verified.",
        "next_stage": "Begin semantic analysis and ask the harness to interpret the indexed files.",
    },
    "semantic": {
        "opening": "Validate the semantic draft or committed semantic index. Check that every indexed file has exactly one well-formed interpretation record, that referenced files and hashes match the indexed source, and that review statuses are resolved. No LLM is called and nothing is committed.",
        "checks": [
            "Check the semantic JSON schema (required fields, permitted statuses and reference shape) and match its system ID and run ID to the index.",
            "Require exactly one semantic record for every indexed file: no duplicates, omitted files or extra out-of-scope files.",
            "Verify each file reference and every recorded dependency against indexed source IDs, paths and SHA-256 content hashes, including current source bytes and valid line ranges when supplied.",
            "Require explicit limitations for unresolved statuses (not_inspected, inconclusive, external_only).",
            "Apply configured document validation, including heuristic secret-pattern screening; ensure prerequisite completeness is propagated.",
        ],
        "complete_when": "Every indexed file is labelled interpreted or not_relevant, and all prerequisite stages are complete. A structurally valid draft containing not_inspected records is incomplete.",
        "not_checked": "Whether the interpretation or not_relevant judgement is correct, whether all real dependencies were identified, and whether the AI behaves as described in production. No target tests or independent LLM review are run.",
        "next_stage": "Begin function discovery, then have the harness identify and reconcile the distinct AI functions.",
    },
    "discover": {
        "opening": "Validate the function-discovery records and their traceability to indexed evidence. This checks candidate accounting, not whether the AI identified every function.",
        "checks": [
            "Check schema and run identity, unique function/entity/candidate IDs, repository IDs and indexed source references.",
            "Require every indexed structural discovery candidate to retain its source anchor and be accounted for; protocol 2 also checks distinct business functions, agent/application and workflow IDs and their relationships.",
            "Require intent, forward and backward discovery perspectives; check their recorded sources.",
            "Check mappings to known functions and require every discovered function to have mapped candidate evidence.",
            "Apply heuristic secret-pattern screening and propagate prerequisite completeness.",
        ],
        "complete_when": "All three perspectives are complete, all candidates resolved, at least one AI function discovered, and all prerequisites complete.",
        "not_checked": "Whether candidate dispositions or function boundaries are correct, or whether hidden/dynamic/external functions were missed.",
        "next_stage": "Begin action inventory and ask the harness to trace each discovered function's actions.",
    },
    "actions": {
        "opening": "Validate the action inventory, function coverage and accounting for indexed action sinks.",
        "checks": [
            "Check schema, run identity, unique IDs and action source references.",
            "Require every indexed action-sink candidate to retain its original source anchor and be accounted for.",
            "Require one action-coverage record per discovered function, valid function/action mappings and consistency between mapped/no_actions statuses and recorded actions.",
            "Apply heuristic secret-pattern screening and propagate prerequisite completeness.",
        ],
        "complete_when": "Action sinks and function coverage are resolved and all prerequisites complete.",
        "not_checked": "Whether the action, effect or autonomy classification is accurate or maps every possible runtime route.",
        "next_stage": "Begin controls discovery (protocol 2), then collect evidence.",
    },
    "controls": {
        "opening": "Validate the control inventory and scope links to business functions, agents, workflows and capabilities.",
        "checks": ["Check control schemas, unique IDs, indexed source references, enforcement and implementation state.",
                   "Check scope links against the discovered topology and capabilities, optional insurer signal mappings, and explicit control-discovery coverage for each business function."],
        "complete_when":"Every business function has inspected control coverage, no control has an uncertain implementation state, and all prerequisites are complete. A function may legitimately have no observed controls.",
        "not_checked":"Control effectiveness, bypass resistance, runtime deployment, or whether all applicable controls were discovered.",
        "next_stage":"Begin source-backed evidence collection and evaluate insurer signal applicability.",
    },
    "evidence": {
        "opening": "Validate the insurer finding matrix and supporting evidence records against source references and the discovered function inventory.",
        "checks": [
            "Check evidence schemas, stable unique evidence IDs, source hashes, revision and line references; check excerpts against configured limits and indexed bytes.",
            "Check uncertainty and limitations for unsupported evidence, required finding fields, function/signal coverage and evidence linkage.",
            "Check inspection and mechanism states, applicability, and the rules distinguishing absence from uncertainty.",
            "Apply heuristic secret-pattern screening and propagate prerequisite completeness.",
        ],
        "complete_when": "All required findings are inspected, none has could_not_be_determined status, and all prerequisites are complete. This is not an insurance approval.",
        "not_checked": "Whether evidence substantiates every claim in context or controls actually work in production. No external system or target test is run.",
        "next_stage": "Seal the reviewed assessment.",
    },
    "seal": {
        "opening": "Validate the recorded historical snapshot and its links to accepted stages and registry records. This does not check the current checkout.",
        "checks": [
            "Check stored artifact digests, manifest identity, accepted stage input linkage, required schemas and registry observation consistency.",
        ],
        "complete_when": "The snapshot is recorded as sealed rather than provisional, and all integrity checks pass.",
        "not_checked": "Current source freshness, production deployment, runtime safety or the factual accuracy of interpretations.",
        "next_stage": "Review the internal report and gaps. Use the separate approval workflow for external disclosure.",
    },
}


def describe_validation(stage, validation, output_kind=None):
    rule = STAGE_RULES[stage]
    complete = validation["complete"]
    if not complete:
        next_step = "Resolve the recorded gaps and run validate again. Do not treat incomplete coverage as complete."
    elif output_kind == "draft":
        next_step = f"Review the actual {stage} output, then run stage commit {stage}. Commit rechecks the draft and records its accepted artifact hashes."
    else:
        next_step = rule["next_stage"]
    return {
        **validation,
        "check_explanations": {key: CHECK_MEANINGS.get(key, key) for key in validation["checks"]},
        "stage_specific_checks": rule["checks"],
        "complete_when": rule["complete_when"],
        "not_checked": rule["not_checked"],
        "next_step": next_step,
    }
