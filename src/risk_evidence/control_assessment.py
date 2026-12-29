"""Source support for a control on a particular risk path, separate from inventory scope."""
from .contracts import EvidenceError
from .findings_markdown import plain

INSTRUCTIONS = """
For each risk add "control_assessments": a list of objects shaped as follows:
{"control_id":"existing risk control ID","action_id":"existing risk action ID",
"purpose":"prevent|detect|contain|recover|unknown",
"applicability":"applies|conditional|does_not_apply|unknown",
"enforcement":"on_path|conditional|bypassed|guidance_only|unknown",
"conditions":"route, timing, settings, exceptions or missing facts",
"rationale":"what the cited path actually shows and what failure remains possible",
"source_refs":["exact excerpt ID"]}.
Choose one value per enum. Include these excerpts in the risk's source_refs.
Assess each relevant control against specific affected actions. Separate distinct
routes and roles. Scope alone never proves applicability. Do not multiply every
control by every action. Trace the decision, effect, failure response and alternate
paths. For prevention, a check after the effect is too late. Distinguish detection
from blocking, and containment from recovery. Use on_path only for a check traced
in implementation on the specified path. Never infer that deployment enables it.
A prompt alone is guidance_only. For conflicting or missing support use unknown
and explain the uncertainty. Omit unsupported pairs. Use [] if none can be assessed.
Keep explanations concise. Do not copy paths, raw excerpts or secret values."""

def check_links(risk, controls, *, sources=None):
    """Draft citations are excerpt IDs. Committed citations use one-based proof positions."""
    for link in risk.get("control_assessments", []):
        cid = link["control_id"]
        if cid not in risk["control_ids"] or cid not in controls or link["action_id"] not in risk["action_ids"]:
            raise EvidenceError("Control assessment refers outside its risk")
        if sources is None:
            if not set(link["source_refs"]) <= set(risk["source_refs"]):
                raise EvidenceError("Control assessment requires citations from its risk")
        elif any(i < 1 or i > len(sources) for i in link["source_positions"]):
            raise EvidenceError("Control assessment citation outside evidence record")
        if link["enforcement"] == "on_path":
            control = controls[cid]
            if (control.get("implementation_state") != "implemented" or
                    control.get("enforcement") not in ("code","mixed","configuration") or
                    link["applicability"] not in ("applies","conditional")):
                raise EvidenceError("On-path enforcement requires applicable implementation evidence")
        if link["enforcement"] == "bypassed" and link["applicability"] == "applies":
            raise EvidenceError("A bypassed path cannot assert unqualified applicability")


def commit_links(risk):
    return [{**{k:v for k,v in link.items() if k!="source_refs"},
             "source_positions":[risk["source_refs"].index(ref)+1 for ref in link["source_refs"]]}
            for link in risk.get("control_assessments",[])]


def project_links(risk, sources, controls, index):
    from .brief_workflows import evidence_confidence
    result = []
    for link in risk.get("control_assessments",[]):
        refs = [sources[i-1] for i in link["source_positions"]]
        support = evidence_confidence(refs,index)["score"]
        # Only score support for this association. A well-documented control
        # does not imply that its application to this action was established.
        item = dict(link)
        if support < 2 and item["enforcement"] in ("on_path","bypassed"):
            item.update(enforcement="unknown", applicability="unknown",
                        rationale="No indexed implementation line supports this path conclusion. Verify the route.")
        if item["applicability"]=="unknown" or item["enforcement"]=="unknown":
            support = min(support,1)
        result.append({**item,"confidence":support})
    for cid in risk["control_ids"]:
        if not any(item["control_id"]==cid for item in result):
            result.append({"control_id":cid,"action_id":None,"purpose":"unknown",
                           "applicability":"unknown","enforcement":"unknown","confidence":0,
                           "conditions":"No action-specific assessment recorded.",
                           "rationale":"Confirm which routes invoke this control and what happens if it fails.",
                           "source_positions":[]})
    for item in result:
        c = controls[item["control_id"]]
        item["scope_ids"] = c["target_ids"] + c.get("technical_target_ids",[])
        item["unresolved_targets"] = len(c.get("unresolved_targets",[]))
    return result


def summary(brief):
    rows = [link for r in brief["risks"] for link in r["control_assessments"]]
    assessed = [l for l in rows if l["action_id"] is not None]
    if not assessed:
        return (f"**Control coverage** — {len(rows)} risk–control links. No action-specific enforcement "
                "assessment was recorded. Review the control register before relying on these links.")
    uncertain = sum("unknown" in (l["applicability"],l["enforcement"]) for l in assessed)
    bypasses = sum(l["enforcement"]=="bypassed" for l in assessed)
    no_path = sum(not any(l["action_id"] for l in r["control_assessments"]) for r in brief["risks"])
    return (f"**Control coverage** — {len(assessed)} action-specific assessments, {uncertain} inconclusive, "
            f"{bypasses} reporting a bypass. {no_path} of {len(brief['risks'])} risks lack an action-specific assessment. "
            "See Control assessment by risk for conditions and evidence.")


def render_links(brief, risk_ids, control_ids, names):
    lines = ["","## Control assessment by risk","",
             "Scope identifies the targets in the control register. Applicability asks whether the control governs this action. "
             "Enforcement describes the inspected route. An on-path check can still fail or be bypassed elsewhere.",
             "", "Confidence measures evidence for the link. 0 means unassessed, 1 limited and 2 supported by indexed implementation lines. "
             "No score establishes production effectiveness."]
    if not any(l["action_id"] for r in brief["risks"] for l in r["control_assessments"]):
        lines += ["", "All links below are unassessed (0/3). Confirm the actions, conditions and failure behavior with the owner.",
                  "", "| Risk | Related controls |", "|---|---|"]
        for risk in brief["risks"]:
            refs = ", ".join(control_ids[c] for c in risk["control_ids"]) or "None linked"
            lines.append(f"| {risk_ids[risk['id']]} {plain(risk['title'])} | {refs} |")
        return lines
    for risk in brief["risks"]:
        lines += ["",f"### {risk_ids[risk['id']]} — {plain(risk['title'])}",""]
        rows = risk["control_assessments"]
        if not rows:
            lines.append("No control linked. Confirm which safeguards govern this outcome.")
            continue
        missing = [control_ids[l["control_id"]] for l in rows if l["action_id"] is None]
        if missing:
            lines.append("**Unassessed links** — " + ", ".join(missing) +
                         ". Action, purpose, applicability and enforcement are unknown (0/3).")
        assessed = [l for l in rows if l["action_id"] is not None]
        if assessed:
            lines += ["","| Control and action | Purpose and applicability | Enforcement and confidence | Conditions and remaining uncertainty |",
                      "|---|---|---|---|"]
        for link in assessed:
            cid = link["control_id"]
            action = names["capabilities"][link["action_id"]]["name"]
            locations = risk["proof"][0]["locations"]
            citations = []
            for pos in link["source_positions"]:
                if locations:
                    source = locations[pos-1]
                    citations.append(f"{source['source_id']}/{source['path']}:{source['line_start']}-{source['line_end']}")
            proof = " Sources: "+plain(", ".join(citations)) if citations else ""
            lines.append(f"| {control_ids[cid]} {plain(names['controls'][cid]['name'])} → {plain(action)} "
                         f"| {link['purpose']} · {link['applicability'].replace('_',' ')} "
                         f"| {link['enforcement'].replace('_',' ')} · {link['confidence']}/3 "
                         f"| {plain(link['conditions'])} {plain(link['rationale'])}{proof} |")
        lines += ["", "**What to verify** — "+plain(risk["follow_up"])]
    return lines


def register_scope(control, names):
    targets = []
    for group,label in (("functions","Function"),("workflows","Workflow"),("agents","Agent/application"),("capabilities","Action")):
        targets.extend(f"{label} — {names[group][t]['name']}" for t in control["target_ids"] if t in names[group])
    count = control["unresolved_target_count"]
    if count:
        targets.append(f"{count} unresolved target" + ("s" if count!=1 else ""))
    return "**Recorded scope** — " + plain(" · ".join(targets) or "No business target recorded")


def validate_projection(brief):
    controls = {c["id"]:c for c in brief["controls"]}
    actions = {a["id"] for a in brief["capabilities"]}
    for risk in brief["risks"]:
        links = risk["control_assessments"]
        if {l["control_id"] for l in links} != set(risk["control_ids"]) or not set(risk["control_ids"]) <= controls.keys():
            raise EvidenceError("Control assessment coverage mismatch")
        for item in links:
            control = controls[item["control_id"]]
            if item["scope_ids"] != control["target_ids"] + control["technical_target_ids"] or item["unresolved_targets"] != control["unresolved_target_count"]:
                raise EvidenceError("Control scope differs from the register")
            if item["action_id"] is None:
                if item["confidence"] or item["source_positions"] or any(item[k]!="unknown" for k in ("purpose","applicability","enforcement")):
                    raise EvidenceError("Unassessed control cannot claim enforcement")
                continue
            if item["action_id"] not in actions or item["action_id"] not in risk["action_ids"] or not item["source_positions"]:
                raise EvidenceError("Invalid control assessment action or evidence")
            if brief["source_locations_included"] and max(item["source_positions"]) > len(risk["proof"][0]["locations"]):
                raise EvidenceError("Control assessment citation outside proof")
            if item["confidence"]>1 and "unknown" in (item["applicability"],item["enforcement"]):
                raise EvidenceError("Unresolved control assessment exceeds limited support")
            if item["enforcement"]=="on_path":
                control = controls[item["control_id"]]
                if (item["confidence"]!=2 or control["implementation_state"]!="implemented"
                        or control["enforcement"] not in ("code","mixed","configuration")
                        or item["applicability"] not in ("applies","conditional")):
                    raise EvidenceError("Unsupported on-path control assertion")
