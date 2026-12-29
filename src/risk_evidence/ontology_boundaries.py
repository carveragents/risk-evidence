"""Domain distinctions and structural checks shared by extraction and review."""
from .contracts import EvidenceError

# A positive test and a counterexample for every selectable type.
BOUNDARIES = {
    "DOMAIN": "Which business area? Sales operations, not an individual deal review.",
    "BUSINESS_FUNCTION": "What outcome does the business deliver? Sales opportunity review, not its execution sequence.",
    "WORKFLOW": "Which triggered sequence delivers an outcome? Retrieve, analyze, route and write back, not the responsible agent.",
    "AGENT": "Which software participant selects actions or reasons toward a goal? Deal analyst agent, not a fixed handler.",
    "APPLICATION": "Which executable application coordinates or performs work? CRM review service, not a library or external endpoint.",
    "ACTOR": "Which human role or external principal initiates or receives work? Sales approver, not an approval rule.",
    "CAPABILITY": "What reusable ability is observable? Deal signal analysis, not a single API call.",
    "SUB_CAPABILITY": "What narrower observable responsibility belongs to a named ability? Missing field detection within analysis, not a helper.",
    "ACTION": "What specific verb-object operation occurs? Write a CRM field, not writeback management. Separate simulated and real effects.",
    "ENTITY": "Which business object has identity or data? Opportunity, not its status.",
    "STATE": "Which condition persists until a transition? Pending approval, not approval received.",
    "EVENT": "Which occurrence triggers or records a change? Approval received, not the approved state.",
    "CONSTRAINT": "Which rule limits behavior? Allowed write fields, not the action checking them. Distinguish policy from enforcement.",
    "INTEGRATION": "Which external boundary is crossed? HubSpot API, not the internal client or the operation calling it.",
}

# For each type, one or more expected connections. Alternatives within a
# group are equivalent. The system root comes from the registry.
def gaps(graph):
    kinds = {c["key"]: c["type"] for c in graph["concepts"]}
    incoming = {k:set() for k in kinds}
    outgoing = {k:set() for k in kinds}
    for e in graph["relationships"]:
        a,r,b = e["source"],e["relationship"],e["target"]
        if r == "PART_OF":
            a,r,b = b,"CONTAINS",a
        outgoing[a].add((r,kinds[b]))
        incoming[b].add((r,kinds[a]))
    result = []
    if "DOMAIN" not in kinds.values():
        result.append("System has no identified business domain")
    if "BUSINESS_FUNCTION" not in kinds.values():
        result.append("System has no identified business function")
    for key,kind in sorted(kinds.items()):
        def expect(side, relations, targets, explanation):
            if not any(r in relations.split() and t in targets.split() for r,t in side[key]):
                result.append(f"{key} — {explanation}")
        if not incoming[key] and not outgoing[key]:
            result.append(f"{key} — isolated {kind.lower()}")
            continue
        if kind == "DOMAIN":
            expect(outgoing,"CONTAINS","DOMAIN BUSINESS_FUNCTION","missing business scope")
        elif kind == "BUSINESS_FUNCTION":
            expect(incoming,"CONTAINS","DOMAIN","missing domain")
            expect(outgoing,"CONTAINS","WORKFLOW","missing workflow")
        elif kind == "WORKFLOW":
            expect(incoming,"CONTAINS","BUSINESS_FUNCTION WORKFLOW","missing business function or parent workflow")
            expect(outgoing,"CONTAINS","AGENT APPLICATION","missing participating agent or application")
        elif kind in ("AGENT","APPLICATION"):
            expect(incoming,"CONTAINS","WORKFLOW","missing workflow")
            expect(outgoing,"PERFORMS","CAPABILITY SUB_CAPABILITY","missing capability")
        elif kind == "CAPABILITY":
            expect(incoming,"PERFORMS","AGENT APPLICATION ACTOR","missing performer")
            expect(outgoing,"CONTAINS","SUB_CAPABILITY ACTION","missing sub-capability or action")
        elif kind == "SUB_CAPABILITY":
            expect(incoming,"CONTAINS","CAPABILITY SUB_CAPABILITY","missing parent capability")
            expect(outgoing,"CONTAINS","ACTION","missing action")
        elif kind == "ACTION":
            expect(incoming,"CONTAINS","CAPABILITY SUB_CAPABILITY","missing owning capability")
            expect(outgoing,"ACTS_ON PRODUCES TRANSITIONS_TO TRIGGERS INTEGRATES_WITH",
                   "ENTITY STATE EVENT INTEGRATION ACTION WORKFLOW","missing target or effect")
        elif kind == "ACTOR":
            expect(outgoing,"PERFORMS TRIGGERS","ACTION WORKFLOW CAPABILITY","missing responsibility or trigger")
        elif kind == "INTEGRATION":
            expect(incoming,"INTEGRATES_WITH","ACTION","missing invoking action")
        elif kind == "CONSTRAINT":
            expect(outgoing,"CONSTRAINS","ACTION CAPABILITY SUB_CAPABILITY WORKFLOW INTEGRATION ENTITY AGENT APPLICATION","missing constrained subject")
        elif kind == "ENTITY":
            expect(incoming,"ACTS_ON PRODUCES","ACTION CAPABILITY WORKFLOW SUB_CAPABILITY AGENT APPLICATION","missing use or producer")
        elif kind == "EVENT":
            if not any(r in ("PRODUCES","TRIGGERS") for r,_ in incoming[key]):
                expect(outgoing,"TRIGGERS","ACTION WORKFLOW","missing event producer or trigger")
        elif kind == "STATE":
            expect(incoming,"PRODUCES TRANSITIONS_TO CONTAINS","ACTION ENTITY STATE WORKFLOW CAPABILITY","missing lifecycle owner or transition")
    return result


def check_edges(graph):
    kinds = {c["key"]: c["type"] for c in graph["concepts"]}
    for e in graph["relationships"]:
        a,b,r = kinds[e["source"]], kinds[e["target"]], e["relationship"]
        if r == "PART_OF":
            a,b,r = b,a,"CONTAINS"
        invalid = (
            (r=="IS_A" and a!=b)
            or (r=="PERFORMS" and (a not in ("AGENT","APPLICATION","ACTOR") or b not in ("ACTION","WORKFLOW","CAPABILITY","SUB_CAPABILITY")))
            or (r=="INTEGRATES_WITH" and b!="INTEGRATION")
            or (r=="CONSTRAINS" and a!="CONSTRAINT")
            or (r=="TRANSITIONS_TO" and b!="STATE")
            or (r=="CONTAINS" and b=="DOMAIN" and a!="DOMAIN")
            or (r=="CONTAINS" and b=="BUSINESS_FUNCTION" and a not in ("DOMAIN","BUSINESS_FUNCTION"))
        )
        if invalid:
            raise EvidenceError(f"Invalid ontology boundary: {a} {r} {b} ({e['source']}, {e['target']})")
