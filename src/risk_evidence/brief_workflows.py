"""Deterministic, source-scoped workflow projection and evidence confidence.

A confidence score describes the support for a recorded claim, not the
probability that an AI interpretation is correct, nor loss likelihood.
"""
from pathlib import PurePosixPath
from .contracts import EvidenceError
from .findings_markdown import plain
from .materiality import FAILURE, LABELS

RUBRIC = {
    "0": "Unassessed: no indexed source support or necessary context is unavailable.",
    "1": "Limited: indexed reference, documentation, test definition or other indirect support; no line-anchored implementation reference.",
    "2": "Source-anchored: indexed implementation/configuration reference with line range; interpretation has not been independently checked.",
    "3": "Independently corroborated: relevant claim checked against additional evidence for the same version; reserved, never assigned by this source-only projection.",
}
IMPLEMENTATION_SUFFIXES = {
    ".py",".ts",".tsx",".js",".jsx",".mjs",".cjs",".rs",".go",".java",".kt",
    ".cs",".fs",".vb",".rb",".php",".swift",".c",".cpp",".h",".sh",".sql",
    ".yaml",".yml",".json",".toml",".ini",".xml",".tf",".cfg",".conf",".ps1",
    ".scala",".ex",".exs",".dart",".lua",".vue",".svelte",
}


def _implementation(path):
    p = PurePosixPath(path)
    parts = {x.lower() for x in p.parts}
    stem = p.stem.lower()
    return (not parts.intersection({"docs", "doc", "tests", "test", "__tests__", "fixtures", "examples"})
            and not stem.startswith(("test_", "test-", "readme"))
            and not stem.endswith(("_test", ".test", "_spec", ".spec"))
            and (p.suffix.lower() in IMPLEMENTATION_SUFFIXES or p.name == "Dockerfile"))


def indexed_sources(doc):
    return {(r["id"], f["path"]): f["content_hash"]
            for r in doc["sources"] if r["kind"] == "repository" for f in r["files"]}


def evidence_confidence(sources, index):
    matched = [s for s in sources if index.get((s["source_id"], s["path"])) == s["content_hash"]]
    if any(_implementation(s["path"]) and isinstance(s.get("line_start"), int)
           and isinstance(s.get("line_end"), int) and 0 < s["line_start"] <= s["line_end"]
           for s in matched):
        return {"score": 2, "basis": "Indexed implementation/configuration line reference; semantic interpretation and effectiveness not independently checked."}
    if matched:
        return {"score": 1, "basis": "Indexed reference without a qualifying implementation line anchor; documentation or test definitions do not establish execution."}
    return {"score": 0, "basis": "No matching indexed source reference available for this claim."}


def locations(sources, include):
    return [{k:s[k] for k in ("source_id","path","commit","line_start","line_end","content_hash") if k in s}
            for s in sources] if include else []


def claims(rows, keys, index, include):
    return [{**{k:r[k] for k in keys if k in r},
             "confidence": evidence_confidence(r.get("sources", []), index),
             "source_locations": locations(r.get("sources", []), include)} for r in rows]


def workflow_links(brief):
    """Link by recorded IDs only. Broader control targets are not workflow-level proof."""
    functions, workflows, agents, capabilities, controls, risks, requests = (
        brief[k] for k in ("functions","workflows","agents","capabilities","controls","risks","requests"))
    result = []
    for function in functions:
        fid = function["id"]
        fs_actions = [a for a in capabilities if fid in a.get("function_ids", [])]
        fs_risks = [r for r in risks if fid in r["function_ids"]]
        fs_agents = [a["id"] for a in agents if fid in a.get("function_ids", [])]
        wf_rows = []
        for wf in workflows:
            wid = wf["id"]
            if fid not in wf.get("function_ids", []):
                continue
            action_ids = [a["id"] for a in fs_actions if wid in a.get("workflow_ids", [])]
            direct = {wid, *action_ids}
            broad = {fid, *wf.get("agent_ids", [])}
            risk_ids = [r["id"] for r in fs_risks if wid in r["workflow_ids"]]
            wf_rows.append({
                "workflow_id": wid,
                "capability_ids": action_ids,
                "direct_control_ids": [c["id"] for c in controls if direct.intersection(c.get("target_ids", []))],
                "broader_control_ids": [c["id"] for c in controls if broad.intersection(c.get("target_ids", []))
                                       and not direct.intersection(c.get("target_ids", []))],
                "risk_ids": risk_ids,
                "request_ids": [q["id"] for q in requests if set(risk_ids).intersection(q["risk_ids"])],
            })
        used_actions = {i for w in wf_rows for i in w["capability_ids"]}
        used_risks = {i for w in wf_rows for i in w["risk_ids"]}
        used_controls = {i for w in wf_rows for k in ("direct_control_ids","broader_control_ids") for i in w[k]}
        remaining_actions = [a["id"] for a in fs_actions if a["id"] not in used_actions]
        result.append({
            "function_id": fid, "workflows": wf_rows,
            "unallocated_capability_ids": remaining_actions,
            "unallocated_control_ids": [c["id"] for c in controls if c["id"] not in used_controls
                                        and {fid, *fs_agents, *remaining_actions}.intersection(c.get("target_ids", []))],
            "unallocated_risk_ids": [r["id"] for r in fs_risks if r["id"] not in used_risks],
            "request_ids": [q["id"] for q in requests if fid in q["function_ids"]],
        })
    return result


def validate_links(brief):
    if brief.get("schema_version") not in ("1.3","1.4","1.5"):
        return
    if brief["confidence_rubric"] != RUBRIC or brief["function_assessments"] != workflow_links(brief):
        raise EvidenceError("Workflow assessment linkage or confidence rubric mismatch")
    if brief["schema_version"]=="1.5":
        from .control_assessment import validate_projection
        validate_projection(brief)
    # Source-only confidence cannot attest to an effective production control or a loss.
    for key in ("functions","agents","workflows","capabilities","controls","risks"):
        if any(r["confidence"]["score"] > 2 for r in brief[key]):
            raise EvidenceError("Source-only claim cannot be independently corroborated")
    if any(r["exposure_confidence"]["score"] != 0 for r in brief["risks"]):
        raise EvidenceError("Insurance exposure remains unassessed in the source-only projection")


def render(brief, *, private=False, portable=False):
    """Present recorded relationships by workflow without inventing links."""
    import re
    from .flow_risk import MAPPING_UNAVAILABLE

    names = {key: {row["id"]: row for row in brief[key]} for key in
             ("functions", "agents", "workflows", "capabilities", "controls", "risks")}
    control_ids = {row["id"]: f"C{i}" for i, row in enumerate(brief["controls"], 1)}
    risk_ids = {row["id"]: f"R{i}" for i, row in enumerate(brief["risks"], 1)}
    request_ids = {row["id"]: f"Q{i}" for i, row in enumerate(brief["requests"], 1)}

    def label(value):
        return plain(str(value).replace("_", " "))

    def refs(ids, mapping):
        return ", ".join(mapping[i] for i in ids if i in mapping) or "None linked"

    def titles(ids, collection):
        return "; ".join(names[collection][i]["name"] for i in ids if i in names[collection]) or "Not mapped"

    def diagram_label(value):
        # Source names are untrusted: do not allow Mermaid syntax or directives.
        cleaned = re.sub(r"[^\w\s().,/-]", " ", str(value), flags=re.UNICODE)
        return " ".join(cleaned.split())[:100] or "Unnamed"

    notice = ("Private review draft." if private else
              "Prepared for " + plain(brief["recipient"] or "review") +
              (". Review before sharing." if portable else ". Share only after approval of the exact package."))
    lines = ["# AI risk evidence — underwriting brief", "",
             f"**System:** {plain(brief['system_id'])} · **Run:** {plain(brief['run_id'])} · **Assessment:** {plain(brief['assessment_id'])}",
             f"**Snapshot:** {label(brief['snapshot_status'])} · **Method:** {label(brief['mode'])} · **Catalog:** {plain(brief['catalog_version'])}", "",
             notice, "",
             "> **Reading this brief:** This machine-generated, source-scoped assessment is not independently verified. Production behavior, control effectiveness and insurability are not established.", "",
             "## Assessment at a glance", "", "| Assessment scope | Coverage |", "|---|---|"]
    for scope in brief["scope_summary"]:
        lines.append(f"| {label(scope['scope'])} | {label(scope['state'])} |")
    lines += ["", f"**Coverage:** {len(brief['functions'])} business functions · {len(brief['workflows'])} workflows · {len(brief['risks'])} selected observations out of {brief['available_risk_observations']} available · {len(brief['requests'])} information requests.",
              "Review priority is not loss severity; insurance materiality not established. Missing evidence or a missing link does not establish absence.", "",
              "## Source-derived workflow map", "",
              "Recorded business-function-to-workflow links, not a verified production architecture or execution sequence."]
    assessed = brief.get("schema_version")=="1.5"
    if assessed:
        from .control_assessment import summary, render_links
        position=lines.index("## Source-derived workflow map")
        lines[position:position]=[summary(brief),""]
    # Limit diagram size; tables below always retain every workflow and link.
    functions, workflows = brief["functions"], brief["workflows"]
    if functions and workflows and len(functions) <= 5 and len(workflows) <= 5:
        lines += ["", "```mermaid", "flowchart TB"]
        for i, function in enumerate(functions, 1):
            lines.append(f'    F{i}["{diagram_label(function["name"])}"]')
        for i, workflow in enumerate(workflows, 1):
            lines.append(f'    W{i}["{diagram_label(workflow["name"])}"]')
        wf_indexes = {workflow["id"]: i for i, workflow in enumerate(workflows, 1)}
        fn_indexes = {function["id"]: i for i, function in enumerate(functions, 1)}
        for function in brief["function_assessments"]:
            for workflow in function["workflows"]:
                lines.append(f"    F{fn_indexes[function['function_id']]} --> W{wf_indexes[workflow['workflow_id']]}")
        lines.append("```")
    else:
        lines += ["", "Diagram omitted for this scope; recorded links are listed in the workflow sections below."]

    lines += ["", "## Business functions and workflows", "",
              "Direct controls target a workflow or a mapped capability. Broader controls target a function or agent; their applicability to the workflow is not established. Control and risk references point to the registers below."]
    if assessed:
        lines[-1] = "Scope shows where a control is registered. A workflow or function link alone cannot establish enforcement on an action. See the risk register for each control reference."
    linked = {key: set() for key in ("capabilities", "controls", "risks")}
    for wf in workflows:
        links = [(names["functions"][f["function_id"]], w)
                 for f in brief["function_assessments"] for w in f["workflows"]
                 if w["workflow_id"] == wf["id"]]
        lines += ["", f"### {plain(wf['name'])}", "",
                  f"**Agents/applications:** {plain(titles(wf.get('agent_ids', []), 'agents'))}", "",
                  plain(wf.get("description", ""))]
        if not links:
            lines += ["", "No business function linked to this workflow."]
        for function, workflow in links:
            lines += ["", f"#### {plain(function['name'])}", "", "| Type | Item | Detail |", "|---|---|---|"]
            for i in workflow["capability_ids"]:
                capability = names["capabilities"][i]
                lines.append(f"| Capability | {plain(capability['name'])} | Autonomy: {label(capability.get('autonomy', 'unknown'))} |")
                linked["capabilities"].add(i)
            for key, kind in (("direct_control_ids", "Direct control"), ("broader_control_ids", "Broader control")):
                for i in workflow[key]:
                    if assessed:
                        kind = "Workflow / action scope" if key=="direct_control_ids" else "Function / agent scope"
                    lines.append(f"| {kind} | {plain(names['controls'][i]['name'])} | {control_ids[i]} |")
                    linked["controls"].add(i)
            for i in workflow["risk_ids"]:
                lines.append(f"| Risk | {plain(names['risks'][i]['title'])} | {risk_ids[i]} |")
                linked["risks"].add(i)
            if not any(workflow[k] for k in ("capability_ids", "direct_control_ids", "broader_control_ids", "risk_ids")):
                lines.append("| — | No linked items recorded | — |")
    for function in brief["function_assessments"]:
        if not function["workflows"]:
            lines += ["", f"### {plain(names['functions'][function['function_id']]['name'])}", "", "No workflow mapped in this scan; this is a discovery gap."]
        for key, collection in (("unallocated_capability_ids", "capabilities"), ("unallocated_control_ids", "controls"), ("unallocated_risk_ids", "risks")):
            for i in function[key]:
                row = names[collection][i]
                title = row["title"] if collection == "risks" else row["name"]
                lines += ["", f"- **{plain(names['functions'][function['function_id']]['name'])} — {plain(title)}:** recorded at function level; no workflow link established."]

    lines += ["", "## Risk register", "",
              "Associations are recorded links. Consequences are conditional; priority is not severity, and evidence support is not loss probability.", "",
              "| ID / priority | Risk and source observation | Conditional consequence | What to confirm |", "|---|---|---|---|"]
    for risk in brief["risks"]:
        u = risk["underwriting"]
        classification = ("Classification pending — underwriting inquiry" if u["classification_method"] == "conservative_default" else LABELS[u["classification"]])
        related = [request_ids[q["id"]] for q in brief["requests"] if risk["id"] in q["risk_ids"]]
        observation = (f"**{plain(risk['title'])}** — {plain(risk['observation'])} "
                       f"Functions: {plain(titles(risk['function_ids'], 'functions'))}. "
                       f"Workflows: {plain(titles(risk['workflow_ids'], 'workflows'))}. "
                       f"{plain(classification)}; source support {risk['confidence']['score']}/3; ID {plain(risk['id'])}.")
        if assessed:
            observation += " Related controls: " + refs(risk["control_ids"],control_ids) + "."
            paths = risk["control_assessments"]
            if paths:
                states = sorted({l["enforcement"].replace("_"," ") for l in paths})
                observation += " Enforcement: " + ", ".join(states) + "."
        follow_up = plain(risk["follow_up"]) + " Requests: " + (", ".join(related) if related else "No request linked") + "."
        lines.append(f"| {risk_ids[risk['id']]} / {label(risk['review_priority'])} | {observation} | {plain(risk['conditional_consequence'])} | {follow_up} |")
    if not brief["risks"]:
        lines.append("| — | No observations selected | This does not establish absence of risk. | — |")

    if assessed:
        lines.extend(render_links(brief,risk_ids,control_ids,names))
    lines += ["", "## Control register", "",
              "All recorded limitations are included. An implemented control is not proof of deployment, applicability on every route, or effectiveness. Prompt guidance is not a hard enforcement boundary."]
    mechanism_label = "Mechanism" if assessed else "Enforcement"
    for control in brief["controls"]:
        state = control.get("implementation_state", "unknown")
        if state == "implemented" and control.get("enforcement") == "prompt":
            state = "prompt guidance present"
        mapping = " · **Workflow mapping:** not established" if control["id"] not in linked["controls"] else ""
        lines += ["", f"### {control_ids[control['id']]} — {plain(control['name'])}", "",
                  f"**Recorded state:** {label(state)} · **{mechanism_label}:** {label(control.get('enforcement', 'unknown'))} · **Evidence support:** {control['confidence']['score']}/3{mapping} · **ID:** {plain(control['id'])}", "",
                  plain(control.get("description", "")), "", "**Recorded limitations:**"]
        if assessed:
            from .control_assessment import register_scope
            lines[-1:-1] = [register_scope(control,names),""]
        lines += ["- " + plain(item) for item in control.get("limitations", [])] or ["- None recorded; this does not establish that there are no limitations."]
    unlinked_caps = [row for row in brief["capabilities"] if row["id"] not in linked["capabilities"]]
    if unlinked_caps:
        lines += ["", "## Capabilities without workflow attribution", "", "These do not have a recorded workflow link."]
        lines += [f"- **{plain(row['name'])}** — {plain(row.get('description', ''))}" for row in unlinked_caps]
    # Older packages must retain their original bytes. New briefs include the
    # deployment questions themselves, not just an index into another file.
    from .contracts import stable_id
    deployment_keys = ("deployment-permissions", "deployment-approval", "deployment-stop", "deployment-control-verification")
    by_request_id = {row["id"]: row for row in brief["requests"]}
    deployment_requests = [by_request_id[stable_id(brief["system_id"], "information-request", key)]
                           for key in deployment_keys
                           if stable_id(brief["system_id"], "information-request", key) in by_request_id]
    if deployment_requests:
        lines += ["", "## Deployment questions", "",
                  "Answer for each applicable workflow and environment. These questions do not establish whether a control is present or effective.", ""]
        for request in deployment_requests:
            lines.append(f"- **{request_ids[request['id']]}:** {plain(request['question'])}")
    lines += ["", "## Information request", "",
              "The standalone information request contains full questions, candidate artifacts, rationale and response guidance.", "",
              "| ID | Priority / scope | Related observations | Suggested respondent |", "|---|---|---|---|"]
    for request in brief["requests"]:
        lines.append(f"| {request_ids[request['id']]} ({plain(request['id'])}) | {label(request['priority'])} / {label(request['scope'])} | {refs(request['risk_ids'], risk_ids)} | {plain(request['suggested_owner_role'])} |")
    lines += ["", "## Scope and evidence notes", "",
              "**Evidence confidence:** 0 unassessed; 1 limited or indirect; 2 source-anchored; 3 independently corroborated (not assigned by the source-only assessment). This is not control effectiveness or loss probability.",
              "**Source revisions:** " + plain("; ".join(s["id"] + ": " + str(s["commit"] or "local bytes") for s in brief["sources"])),
              "**Stage coverage:** " + plain("; ".join(s["stage"] + ": " + s["status"] for s in brief["stage_coverage"])),
              "Criterion links indicate possible relevance, not assessed compliance."]
    if MAPPING_UNAVAILABLE in brief["limitations"]:
        lines.append("**Criteria mapping unavailable.** Source observations and information requests are retained.")
    lines += ["", "**Assessment limitations:**"] + ["- " + plain(item) for item in brief["limitations"]]
    if brief.get("schema_version") in ("1.4","1.5"):
        quality = brief["evidence_quality"]
        lines += ["", "## Evaluation evidence consistency", "",
                  f"Recognized {quality['recognized_report_count']} stored reports and {quality['recognized_comparison_count']} comparisons; {len(quality['observations'])} discrepancies. No discrepancy does not establish evidence integrity."]
        for item in quality["observations"]:
            lines.append(f"- **{plain(item['title'])}** — {plain(item['observation'])} Follow up: {plain(item['follow_up'])}")
        lines += ["- " + plain(item) for item in quality["limitations"]]
    lines += ["", "Detailed source anchors, confidence rationales, criterion links, stable IDs and structured relationships are preserved in the matching assessment JSON. Full questions are in the information request.", ""]
    return "\n".join(lines)
