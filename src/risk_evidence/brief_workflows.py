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
    if brief.get("schema_version") not in ("1.3","1.4"):
        return
    if brief["confidence_rubric"] != RUBRIC or brief["function_assessments"] != workflow_links(brief):
        raise EvidenceError("Workflow assessment linkage or confidence rubric mismatch")
    # Source-only confidence cannot attest to an effective production control or a loss.
    for key in ("functions","agents","workflows","capabilities","controls","risks"):
        if any(r["confidence"]["score"] > 2 for r in brief[key]):
            raise EvidenceError("Source-only claim cannot be independently corroborated")
    if any(r["exposure_confidence"]["score"] != 0 for r in brief["risks"]):
        raise EvidenceError("Insurance exposure remains unassessed in the source-only projection")


def render(brief, *, private=False, portable=False):
    from .information_request import document, section
    from .flow_risk import MAPPING_UNAVAILABLE
    names = {k: {r["id"]: r for r in brief[k]} for k in
             ("functions","agents","workflows","capabilities","controls","risks")}
    def score(row):
        return f"{row['confidence']['score']}/3"
    def label(value):
        return plain(value.replace("_"," "))
    def control(c):
        state=label(c.get("implementation_state","unknown"))
        if c.get("implementation_state")=="implemented" and c.get("enforcement")=="prompt":
            state="prompt guidance present (not a hard control)"
        return (f"- **{plain(c['name'])}** — {state} / "
                f"{label(c.get('enforcement','unknown'))}; confidence {score(c)}. "
                + plain(c.get("description","")) +
                (" **Limitations:** "+plain("; ".join(c["limitations"])) if c.get("limitations") else ""))
    def capability(a):
        return (f"- **{plain(a['name'])}** — {label(a.get('effect','unknown'))}; "
                f"{label(a.get('autonomy','unknown'))}; confidence {score(a)}. "
                + (f"Target: {plain(a['target'])}. " if a.get("target") else "")
                + plain(a.get("description","")))
    def risk(r):
        u=r["underwriting"]
        classification = ("Classification pending — underwriting inquiry" if u["classification_method"]=="conservative_default"
                          else LABELS[u["classification"]])
        return [
            f"- **{plain(r['title'])}** ({classification}; source confidence {score(r)}; review priority {label(r['review_priority'])}).",
            f"  - Observation: {plain(r['observation'])}",
            f"  - Conditional exposure: {plain(r['conditional_consequence'])} (exposure confidence 0/3; insurance materiality not established).",
        ]
    lines=["# AI risk evidence — underwriting brief","",
           f"**System:** {plain(brief['system_id'])} · **Run:** {plain(brief['run_id'])} · **Assessment:** {plain(brief['assessment_id'])}",
           f"**Snapshot:** {label(brief['snapshot_status'])} · **Method:** {label(brief['mode'])} · **Catalog:** {plain(brief['catalog_version'])}",
           "", "Private review draft." if private else "Prepared for "+plain(brief["recipient"] or "review")+(". Review before sharing." if portable else ". Share only after approval of the exact package."),
           "Machine-generated source assessment; no human verification, test execution, production certification or underwriting decision.","",
           "## Scope and summary","","| Scope | Coverage |","|---|---|"]
    for s in brief["scope_summary"]:
        lines.append(f"| {label(s['scope'])} | {label(s['state'])} |")
    failures=sum(r["underwriting"]["classification"]==FAILURE for r in brief["risks"])
    pending=sum(r["underwriting"]["classification_method"]=="conservative_default" for r in brief["risks"])
    lines += ["",f"{len(brief['functions'])} business functions · {len(brief['workflows'])} workflows · {len(brief['capabilities'])} capabilities · {len(brief['controls'])} recorded controls.",
              f"{len(brief['risks'])} selected observations out of {brief['available_risk_observations']} available: {failures} source-supported failure hypotheses, {len(brief['risks'])-failures-pending} underwriting inquiries, {pending} awaiting explicit classification.",
              "Review priority is not loss severity. Unlisted controls or risks are not proof of absence.","",
              "**Source revisions:**"]
    for s in brief["sources"]:
        lines.append(f"- {plain(s['id'])}: {s['commit'] or 'local bytes'} ({s['indexed_files']} indexed files)")
    lines += ["", "**Stage coverage:** "+plain("; ".join(f"{s['stage']}: {s['status']}" for s in brief["stage_coverage"])),
              "", "### Workflow at a glance", "",
              "| Business function / workflow | Capabilities | Direct controls | Selected observations |",
              "|---|---:|---:|---:|"]
    for f in brief["function_assessments"]:
        fn=names["functions"][f["function_id"]]["name"]
        for w in f["workflows"]:
            wf=names["workflows"][w["workflow_id"]]["name"]
            lines.append(f"| {plain(fn)} / {plain(wf)} | {len(w['capability_ids'])} | {len(w['direct_control_ids'])} | {len(w['risk_ids'])} |")
        if not f["workflows"]:
            lines.append(f"| {plain(fn)} / not mapped | — | — | — |")
    lines += ["","Counts are recorded links, not assurance or completeness; shared items may appear in more than one workflow.",
              "", "### Evidence confidence", "",
              "Ordinal evidence-support score per source claim; not a probability, severity or guarantee of correctness. A code reference does not verify that a control works."]
    lines += [f"- **{k}/3:** {v}" for k,v in RUBRIC.items()]
    if brief.get("schema_version")=="1.4":
        q=brief["evidence_quality"]
        lines += ["","## Evaluation evidence consistency","",
                  f"Recognized {q['recognized_report_count']} stored evaluation reports and {q['recognized_comparison_count']} comparisons. {len(q['observations'])} discrepancy/discrepancies recorded.",
                  "These are deterministic checks of stored claims and identifiers, not execution or certification. No discrepancy does not establish sound evaluation evidence.",""]
        for o in q["observations"]:
            lines += [f"- **{plain(o['title'])}** — source confidence {o['confidence']['score']}/3. {plain(o['observation'])}",
                      f"  - Evidence to request: {plain(o['follow_up'])}"]
            for ref in o["sources"]:
                lines.append(f"  - {plain(ref['source_id'])}: {plain(ref['path'])}:{ref['line_start']}–{ref['line_end']}")
        lines += ["- "+plain(l) for l in q["limitations"]]
    lines += ["","## Business functions and workflows","",
              "Capabilities describe possible source behavior and autonomy, not effective deployment permissions. Direct controls target the workflow or one of its mapped actions; broader controls target its function or agents, without proving enforcement on this path. Prompt guidance is not a hard guardrail. Shared observations are listed in each affected workflow; full details appear at their first occurrence."]
    used={k:{} for k in ("capabilities","controls","risks")}
    def rows(key,ids,formatter,where):
        out=[]
        for i in ids:
            item=names[key][i]
            if i in used[key]:
                title=item["title"] if key=="risks" else item["name"]
                out.append(f"- **{plain(title)}** — shared observation; source confidence {score(item)}. See {plain(used[key][i])} for details.")
            else:
                used[key][i]=where
                out.extend(formatter(item) if key=="risks" else [formatter(item)])
        return out
    for f in brief["function_assessments"]:
        fn=names["functions"][f["function_id"]]
        lines += ["",f"### {plain(fn['name'])}","",f"{plain(fn.get('description',''))} (source confidence {score(fn)})."]
        if not f["workflows"]:
            lines += ["","No workflow mapped in this scan; this is a discovery gap."]
        for w in f["workflows"]:
            wf=names["workflows"][w["workflow_id"]]
            lines += ["",f"#### {plain(wf['name'])}","",f"{plain(wf.get('description',''))} (source confidence {score(wf)}).",
                      "**Agents/applications:** "+plain(", ".join(names["agents"][i]["name"]+" ("+score(names["agents"][i])+")" for i in wf.get("agent_ids",[]) if i in names["agents"]) or "Not mapped"),"",
                      "**Capabilities and authority**",""]
            lines += rows("capabilities",w["capability_ids"],capability,wf["name"]) or ["- No capability mapped to this workflow; not an absence finding."]
            lines += ["","**Directly mapped controls**",""]
            lines += rows("controls",w["direct_control_ids"],control,wf["name"]) or ["- No directly mapped control in this scan; enforcement unknown."]
            if w["broader_control_ids"]:
                lines += ["","**Broader function/agent controls (workflow applicability not established)**",""]
                lines += rows("controls",w["broader_control_ids"],control,wf["name"])
            lines += ["","**Issues and conditional risk**",""]
            lines += rows("risks",w["risk_ids"],risk,wf["name"]) or ["- No selected issue linked to this workflow; this is not a clean bill of health."]
        if any(f[k] for k in ("unallocated_capability_ids","unallocated_control_ids","unallocated_risk_ids")):
            lines += ["","#### Function-level observations (workflow not allocated)",""]
            for key,formatter in (("capabilities",capability),("controls",control),("risks",risk)):
                ids=f["unallocated_"+(key[:-1] if key!="capabilities" else "capability")+"_ids"]
                lines += rows(key,ids,formatter,fn["name"]+" — function-level observations")
    if any(set(names[k])-set(used[k]) for k in used):
        lines += ["","## Observations without a function/workflow attribution","",
                  "Retained separately rather than assuming an association."]
        for key,formatter in (("capabilities",capability),("controls",control),("risks",risk)):
            lines += rows(key,[i for i in names[key] if i not in used[key]],formatter,"Observations without a function/workflow attribution")
    lines += [""]+section(document(brief),compact=True)
    lines += ["","## Appendix — source evidence and insurer criteria","",
              "Criterion references indicate possible relevance, not tested control effectiveness or compliance."]
    if MAPPING_UNAVAILABLE in brief["limitations"]:
        lines += ["**Criteria mapping unavailable.** Source observations and information requests are retained."]
    for r in brief["risks"]:
        lines += ["",f"**{plain(r['title'])}** — {plain(r['id'])}",
                  "Criteria: "+(plain("; ".join(c["signal_id"]+" ["+", ".join(c["reference_codes"])+"]" for c in r["triggered_criteria"])) or "Not mapped.")]
        for p in r["proof"]:
            lines.append(f"- Evidence: {plain(p['evidence_id'])} ({plain(', '.join(p['classification']))})")
            for loc in p["locations"]:
                lines.append(f"  - {plain(loc['source_id'])}: {plain(loc['path'])}"+(f":{loc['line_start']}–{loc['line_end']}" if "line_start" in loc and "line_end" in loc else ""))
    lines += ["","Capability, control and topology claim references and confidence rationales are available in the matching JSON. Source locations are included only when selected for disclosure.","","## Limitations",""]
    lines += ["- "+plain(l) for l in brief["limitations"]]
    return "\n".join(lines)+"\n"
