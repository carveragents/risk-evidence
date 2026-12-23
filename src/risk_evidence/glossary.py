"""Definitions for CLI display values, separate from persisted evidence contracts."""

RUN_STATES = {
    "running": "Draft in progress; no accepted output yet.",
    "complete": "Accepted under this stage's completeness rules; not proof of correctness.",
    "incomplete": "Census or stage has unresolved coverage gaps; downstream continuation requires explicit partial approval.",
    "sealed": "All stages accepted as complete; historical assessment recorded.",
    "provisional": "Historical assessment recorded with incomplete stage coverage.",
    "open": "Run is available for further analysis.",
    "stale": "Source or configuration changed; a new index run is required.",
}

PARSER_METHODS = {
    "python_ast": "Python abstract syntax tree extraction of symbols and candidate calls.",
    "lexical": "Heuristic text/keyword matching; not a syntax or reachability proof.",
    "documentation": "Document headings and heuristic keyword extraction; not semantic reading.",
    "empty": "No non-whitespace content to parse.",
    "binary": "Binary or non-UTF-8 content; no structural candidates extracted.",
    "excluded_sensitive": "Potential sensitive content detected; structural extraction suppressed.",
    "none": "No parser result, for example because the source was unavailable or changed.",
}

STRUCTURAL_STATES = {
    "complete": "The selected structural method completed; this is not semantic coverage.",
    "fallback": "Heuristic extraction only (documentation, unsupported syntax/language or failed Python AST parsing).",
    "not_analyzed": "Structural extraction intentionally skipped, e.g. binary or sensitive content.",
    "failed": "Structural extraction could not complete because the source was unavailable or changed.",
}

SEMANTIC_STATES = {
    "interpreted": "Harness recorded an interpretation of the file.",
    "not_relevant": "Harness determined the file is not relevant and recorded why.",
    "not_inspected": "Awaiting harness analysis.",
    "inconclusive": "Inspected, but meaning could not be established.",
    "external_only": "Meaning depends on an external source or system not inspected.",
}

CANDIDATE_KINDS = {
    "entrypoint": "Possible route, handler, job or other entry into the system.",
    "agent_registration": "Possible agent, graph or agent-framework registration.",
    "tool_registration": "Possible tool registration or tool binding.",
    "model_call": "Possible invocation of a model or model-backed component.",
    "action_sink": "Possible operation with an external or state-changing effect; requires tracing.",
    "symbol": "Named code declaration or definition.",
    "import": "Imported code or dependency.",
    "heading": "Document section heading.",
}

FINDING_STATES = {
    "found_and_tested": "Control or behavior found with test execution evidence.",
    "found_but_not_tested": "Implementation evidence found without qualifying test execution evidence.",
    "stated_by_company_only": "Company assertion without corroborating implementation/test evidence.",
    "not_found": "Not found on inspected paths; not proof of global absence.",
    "could_not_be_determined": "Available evidence does not establish the finding.",
    "null": "Finding has not yet been assigned a status.",
}

DISCOVERY_DISPOSITIONS = {
    "mapped": "Linked to a discovered function or action.",
    "duplicate": "Candidate duplicates another accounted-for candidate.",
    "shared_infrastructure": "Shared infrastructure, not a separate AI function.",
    "non_ai": "Not an AI function candidate after investigation.",
    "documented_only": "Mentioned in documentation without matching implementation.",
    "test_only": "Candidate appears only in test code.",
    "unreachable": "Recorded as unreachable under the inspected scope.",
    "excluded": "Explicitly excluded with rationale.",
    "unresolved": "Candidate cannot yet be accounted for.",
    "explained": "Action sink explained without mapping to an action.",
}

AUTONOMY = {
    "autonomous": "Action can be taken without human approval.",
    "human_gated": "Action requires human approval.",
    "mixed": "Human involvement varies by path or conditions.",
    "unknown": "Available evidence does not establish autonomy.",
}

MECHANISM_STATES = {
    "present": "Control or mechanism found.",
    "partial": "Control exists but coverage or enforcement is incomplete.",
    "absent_on_inspected_path": "Control absent on the inspected path.",
    "adverse_behavior": "Observed behavior contrary to the intended control.",
    "unknown": "Available evidence does not establish mechanism state.",
    "not_applicable": "Signal does not apply to this function.",
    "descriptive": "Finding describes a function or dependency rather than a control.",
}

INSPECTION_STATES = {
    "inspected": "Relevant scope was inspected.",
    "not_inspected": "Inspection has not been performed.",
    "inconclusive": "Inspection could not establish a conclusion.",
    "inaccessible": "Relevant material was unavailable for inspection.",
    "external_only": "Relevant behavior lies outside the inspected local scope.",
}

DISCOVERY_COVERAGE = {
    "complete": "Required discovery perspective accounted for under its rules.",
    "partial": "Discovery perspective has unresolved scope.",
    "not_inspected": "Discovery perspective not investigated.",
}

ACTION_COVERAGE = {
    "mapped": "Function's action inventory has been mapped.",
    "no_actions": "No actions identified for the function on the inspected paths.",
    "unresolved": "Function's action coverage is unresolved.",
}

ACTION_EFFECTS = {
    "generate": "Generates content without itself executing an external action.",
    "read": "Reads data without an intentional state change.",
    "write": "Changes or deletes records or other state.",
    "external_message": "Sends a message outside the function.",
    "payment": "Moves money or invokes a payment operation.",
    "permission": "Changes access or privileges.",
    "simulation": "Simulated effect, not a real external operation.",
    "other": "Effect outside the predefined categories.",
    "unknown": "Effect could not be determined.",
}


def glossary(stage):
    common = {"Run/stage status": RUN_STATES}
    by_stage = {
        "index": {"Parser method": PARSER_METHODS, "Structural file status": STRUCTURAL_STATES,
                  "Candidate kind": CANDIDATE_KINDS},
        "semantic": {"Semantic file status": SEMANTIC_STATES},
        "discover": {"Candidate disposition": DISCOVERY_DISPOSITIONS, "Perspective status": DISCOVERY_COVERAGE},
        "actions": {"Action sink disposition": DISCOVERY_DISPOSITIONS, "Function action coverage": ACTION_COVERAGE,
                    "Autonomy": AUTONOMY, "Effect": ACTION_EFFECTS},
        "controls": {"Enforcement": {"code":"Enforced in executable code.", "configuration":"Configured constraint; enforcement path needs examination.",
                                      "prompt":"Instruction only; not an independent enforcement gate.", "operational":"Operational process or external control.",
                                      "mixed":"Combination of enforcement mechanisms.", "unknown":"Enforcement not established."},
                     "Implementation state":{"implemented":"Source-backed mechanism observed; effectiveness not established.",
                                             "stated_only":"Described without implementation proof.", "uncertain":"Implementation could not be established."},
                     "Control coverage":{"inspected":"Control discovery performed for the function; controls may legitimately be absent.",
                                         "incomplete":"Review incomplete.", "not_inspected":"Awaiting review."}},
        "evidence": {"Finding status": FINDING_STATES, "Mechanism state": MECHANISM_STATES,
                     "Inspection state": INSPECTION_STATES},
        "seal": {"Finding status": FINDING_STATES},
    }
    return {**common, **by_stage.get(stage, {})}
