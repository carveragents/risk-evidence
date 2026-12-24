"""Separate a source-scoped failure hypothesis from insurance materiality.

Classification is about the available evidence, never a loss rating or an
underwriting conclusion. Materiality cannot be established from an isolated
source scan. Historical observations must not be heuristically upgraded.
"""

FAILURE = "source_supported_failure_hypothesis"
INQUIRY = "underwriting_inquiry"
UNKNOWN = "not_established"
DEFAULT_QUESTION = (
    "Which approved business outcomes or obligations depend on this behavior, "
    "and what frequency, impact, exposure limits and recovery arrangements would make a failure material?"
)
LABELS = {
    FAILURE: "Source-supported failure hypothesis",
    INQUIRY: "Underwriting inquiry",
}


def from_draft(draft):
    if draft is None:
        return {
            "classification": INQUIRY,
            "basis": "The existing source-only analysis did not explicitly distinguish a direct outcome failure from a context-dependent inquiry.",
            "materiality_question": DEFAULT_QUESTION,
            "materiality_state": UNKNOWN,
            "classification_method": "conservative_default",
        }
    return {**draft, "materiality_state": UNKNOWN, "classification_method": "model_source_analysis"}


def for_flow(scenario):
    return scenario.get("underwriting") or from_draft(None)


def for_legacy(control_state):
    if control_state == "adverse_behavior":
        return {
            "classification": FAILURE,
            "basis": "The existing source finding records adverse behavior, not verified production harm.",
            "materiality_question": DEFAULT_QUESTION,
            "materiality_state": UNKNOWN,
            "classification_method": "recorded_adverse_behavior",
        }
    return from_draft(None)
