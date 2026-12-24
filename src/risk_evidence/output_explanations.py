"""User-facing explanations for pipeline commands; persisted schemas stay unchanged."""
from .validation_guide import STAGE_RULES, describe_validation

STAGE_PURPOSE = {
    "index": "Enumerate local files, hash their content and extract structural candidates without executing source code. This does not establish meaning or risk.",
    "semantic": "Interpret each indexed file (including code, README, configuration, tests and documentation). Summarize its purpose, dependencies and unresolved questions. The host harness or explicit API runner performs this work.",
    "discover": "Identify business functions (business outcomes), agents/applications and their workflows. Reconcile intent, entry points and backward action traces; coverage is conditional on inspected scope.",
    "actions": "Inventory agent capabilities and actions, systems, effects and autonomy, scoped to business functions and workflows.",
    "controls": "Identify implemented risk-management controls and their enforcement scope; distinguish code, configuration, prompt and operational controls from assertions or unresolved leads.",
    "evidence": "Collect source-backed findings for each AI function against the insurer's signals, distinguishing tested controls, untested controls, assertions, absence and uncertainty.",
    "seal": "Record a historical assessment snapshot and evidence revisions. A sealed snapshot represents accepted evidence, not a certification.",
}

OPERATION_PURPOSE = {
    "create": "This command runs Stage 1 locally, creates a new analysis run and records the index automatically. No model or separate commit is required.",
    "begin": "This command prepares or resumes the draft; it does not perform the analysis. Ask the harness to fill the required draft files or use stage run for API execution.",
    "run": "This command invokes the configured API model on scoped source data, writes a validated draft and pauses before commit.",
    "show": "This command displays existing output without changing it.",
    "validate": "This command checks existing output without committing it. Validity and completeness are separate; validation does not establish the truth of AI interpretations.",
    "commit": "This command accepts validated stage output and locks its artifact hashes for downstream stages.",
    "seal": "This command validates and records the accepted assessment for the run.",
}

INDEX_SECTIONS = {
    "summary": "File coverage and incremental work. Reused means the structural cache matched unchanged content; failed means structural extraction failed.",
    "languages": "Recognized source languages. Unknown includes files without a recognized language, such as documentation and configuration.",
    "methods": "How files were analyzed. AST parsing is language-aware; lexical and documentation extraction use heuristics.",
    "structural_statuses": "Extraction status, not semantic coverage: fallback is heuristic; not_analyzed and failed identify extraction limitations.",
    "candidate_counts": "Occurrences of structural signals such as symbols, entry points and action sinks. These are candidates, not confirmed AI functions.",
    "repositories": "Registered repositories, revisions and scoped file census. Excluded paths are outside scope; unindexed eligible paths are gaps.",
    "additional_evidence": "Separately registered documents or directories considered alongside repositories.",
    "delta": "Comparison with the preceding index run. Not indexed now does not necessarily mean deleted.",
    "files": "Each indexed path, parser method, cache result and candidate count. Candidate line ranges are available with --file or --details.",
    "surfaces": "Candidate names and line ranges located by structural extraction; inspect source context before drawing conclusions.",
    "gaps": "Eligible files not indexed, with reasons. These limit the scope of subsequent analysis.",
    "structural_errors": "Files whose structural extraction failed; the file census may still contain them.",
    "limitations": "Known boundaries of the indexing and extraction method.",
    "artifacts": "Registry-linked output files. JSON artifacts are the canonical machine-readable output.",
    "validation": "Checks that registered artifacts, census, hashes and current source scope agree; a pass does not prove semantic or runtime coverage.",
    "documents": "Full underlying index documents, available in JSON with --details.",
}

STAGE_SECTIONS = {
    "summary": "Record counts and status breakdowns for the displayed stage. Counts are not independent proof of completeness.",
    "documents": "The actual stage records, either editable draft or committed output. Use JSON for all fields and source hashes.",
    "inputs": "Accepted prerequisite artifact references and hashes. They bind this analysis to the preceding stages.",
    "artifacts": "Committed outputs and their registered digests. Drafts do not yet have accepted artifact hashes.",
    "validation": "Deterministic schema, coverage, source-reference and prerequisite checks. Incomplete or unresolved coverage can remain even when records are valid.",
    "draft": "Private draft directory outside the analyzed repositories; the harness edits only the required draft files.",
    "required_files": "Files the harness must populate before validation and commitment.",
    "instruction": "Instructions for the harness and the actual model metadata it must record.",
    "manifest": "Snapshot provenance, scope, versions and accepted artifact references.",
    "snapshot": "Location of the historical snapshot recorded outside source repositories.",
    "semantic_files": "One interpretation status and summary per indexed file. Interpreted means the harness recorded meaning; not_relevant requires a reason. Not_inspected, inconclusive and external_only remain unresolved.",
    "dependencies": "Indexed files cited as dependencies of an interpretation, with source locations when available. Empty means no dependency was recorded, not proof of independence.",
    "limitations": "Uncertainty, uninspected material and other limitations recorded by the harness.",
}

# Non-pipeline utilities keep their established JSON/list/scalar shapes.
UTILITY_PURPOSE = {
    "scan": "Automated API scan and private report generation; accepted machine-validated drafts are not human-reviewed or approved for disclosure.",
    "models": "List model identifiers visible to the selected API provider. Visibility does not guarantee Responses API compatibility.",
    "config": "Format or update the registered system configuration.",
    "init": "Register a system and initialize its private configuration and registry.",
    "systems": "List registered systems and their configuration paths.",
    "documents": "Inspect or register supplemental local evidence; API transmission requires explicit authorization.",
    "requests": "List consolidated evidence requests and scanner follow-up for the selected snapshot.",
    "repos": "Inspect or update the repositories registered in the system's scope.",
    "signals": "Display the versioned insurer signal catalog used by evidence collection.",
    "runs": "List historical runs from newest to oldest; optionally filter to a pipeline stage.",
    "status": "Show the selected run (latest by default) and recorded stage states.",
    "run-show": "Show the selected run and its registered stages.",
    "report": "Render the internal findings report for a sealed or provisional run.",
    "gaps": "List unresolved, absent, conflicting or partially implemented findings; this is not an exhaustive risk list.",
    "compare": "Compare historical snapshots and changes in recorded evidence.",
    "evidence": "List evidence, inspect an individual record or review its revision history.",
    "export": "Export directly without human approval, or prepare, review and approve a recipient-specific disclosure. This never transmits data.",
    "id": "Derive a stable evidence identity from system, category and identity key.",
    "validate-findings": "Validate standalone findings structure and evidence linkage, not factual correctness.",
    "report-findings": "Render standalone draft findings as an internal report.",
}


def explain(stage, operation, result):
    sections = INDEX_SECTIONS if stage == "index" else STAGE_SECTIONS
    explanations = {key: sections[key] for key in result if key in sections}
    if stage == "index" and "summary" not in result:
        explanations["summary"] = sections["summary"]
        explanations["structural_stats"] = sections["summary"]
        for key in ("source_index", "structural_index", "index_manifest", "delta"):
            explanations[key] = sections["artifacts"]
    if stage == "index" and "summary" in result:
        explanations.update({k: sections[k] for k in result["summary"] if k in sections})
        if "files" in result:
            explanations["surfaces"] = sections["surfaces"]
    if stage == "semantic" and "documents" in result:
        explanations.update({k: STAGE_SECTIONS[k] for k in ("semantic_files", "dependencies", "limitations")})
    if "locations" in result:
        explanations["locations"] = "Absolute paths to the run output, original indexed source roots and prerequisites."
    if "glossary" in result:
        explanations["glossary"] = "Definitions of status, parser and other categorical values used in this stage."
    if operation in ("validate", "run") and "validation" in result:
        result = {**result, "validation": describe_validation(stage, result["validation"], result.get("output_kind"))}
    opening = STAGE_RULES[stage]["opening"] if operation == "validate" else OPERATION_PURPOSE[operation] + " " + STAGE_PURPOSE[stage]
    metadata = {"explanation": opening, "section_explanations": explanations}
    if "glossary" in result:
        metadata["glossary"] = result["glossary"]
    return {**metadata, **result}
