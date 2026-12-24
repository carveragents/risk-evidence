"""Deterministic compact, function-centered context for evidence collection.

This is a retrieval aid, not a change to the indexed scope or proof contract.
Every source remains in the exact source catalog and readable with read_source.
"""
from collections import defaultdict

CONTEXT_VERSION = "evidence-context-4"
CONTEXT_INSTRUCTIONS = (
    " Context is a compact retrieval aid. Full source catalog is supplied; use read_source to investigate "
    "any relevant file, including files or shared controls outside the selected function hints. "
    "In prerequisite hints, a location is identified by file_ref (local number in source_catalog) and optional "
    "line_start/line_end. Resolve it to exact source_id, path, content_hash and commit from source_catalog; "
    "the output must use full schema-conformant source anchors, never file_ref numbers. Prior identity keys are only "
    "hints for stability, not proof or evidence of present implementation. Reuse an identity only for the "
    "same independently substantiated claim. Compact notes and inventories are not exhaustive; do not "
    "infer absence or scope completeness from them."
)


def location(ref, file_refs):
    number = file_refs.get((ref.get("source_id"), ref.get("path")))
    if number is None:
        return {k: ref[k] for k in ("source_id", "path", "line_start", "line_end") if k in ref}
    return {"file_ref": number, **{k: ref[k] for k in ("line_start", "line_end") if k in ref}}


def compact_row(row, relevant, file_refs):
    """Preserve relationships and source locations, shorten prose outside scope."""
    result = dict(row)
    for key in ("sources", "dependencies"):
        if key in result:
            result[key] = [location(x,file_refs) for x in result[key]]
    for key in ("description", "rationale", "enforcement"):
        if isinstance(result.get(key), str):
            result[key] = result[key][:320 if relevant else 140]
    if isinstance(result.get("limitations"),list):
        result["limitations"] = [x[:200 if relevant else 120] if isinstance(x,str) else x for x in result["limitations"]]
    return result


def compact_context(context, wanted, templates):
    """Keep all source/graph navigation and focus full details on requested rows."""
    result = {**context, "draft_templates": templates, "requested_findings": [list(k) for k in wanted]}
    fids = {fid for fid, _ in wanted}
    signals = {sid for _, sid in wanted}
    categories = set()
    if "insurer_catalog" in context:
        full = context["insurer_catalog"]
        groups = [{**g, "signals": [s for s in g["signals"] if s["id"] in signals]}
                  for g in full["groups"] if any(s["id"] in signals for s in g["signals"])]
        categories = {g["taxonomy_category"] for g in groups}
        result["insurer_catalog"] = {**full, "groups": groups}

    # No duplicate reference_id string (it repeats path and hash). Exact
    # source identities, content hashes, commits and all paths remain present.
    file_refs = {}
    if "source_catalog" in context:
        result["source_catalog"] = []
        for number, ref in enumerate(context["source_catalog"],1):
            file_refs[(ref["source_id"],ref["path"])] = number
            result["source_catalog"].append({**{k: v for k, v in ref.items() if k != "reference_id"},"file_ref":number})

    prior = context.get("prerequisite_documents", {})
    discover = prior.get("discover", {}).get("function-discovery.json", {})
    actions = prior.get("actions", {}).get("action-inventory.json", {})
    controls = prior.get("controls", {}).get("control-inventory.json", {})
    workflow_ids = {w["id"] for w in discover.get("workflows", []) if fids.intersection(w.get("function_ids", []))}
    agent_ids = {a["id"] for a in discover.get("agents", []) if fids.intersection(a.get("function_ids", []))}
    # Workflows/agents may be shared. Include their linked actions and then
    # controls targeting any of those nodes, plus signal-matched controls even
    # if recorded under a different function (scope hints can be incomplete).
    for w in discover.get("workflows", []):
        if w["id"] in workflow_ids:
            agent_ids.update(w.get("agent_ids", []))
    action_ids = {a["id"] for a in actions.get("actions", [])
                  if fids.intersection(a.get("function_ids", [])) or workflow_ids.intersection(a.get("workflow_ids", []))}
    scope = fids | agent_ids | workflow_ids | action_ids
    control_ids = {c["id"] for c in controls.get("controls", [])
                   if scope.intersection(c.get("target_ids", [])) or signals.intersection(c.get("signal_ids", []))}
    scope |= control_ids
    relevant_paths = set()
    def path_key(ref): return ref.get("source_id"), ref.get("path")
    for doc, keys in ((discover, ("functions", "agents", "workflows")), (actions, ("actions",)), (controls, ("controls",))):
        for key in keys:
            for row in doc.get(key, []):
                if row["id"] in scope:
                    relevant_paths.update(path_key(s) for s in row.get("sources", []))

    sem = prior.get("semantic", {}).get("semantic-index.json", {})
    # Follow dependencies transitively. Keep a short searchable summary and
    # dependency links even for other files; never remove a file from scope.
    dependencies = {path_key(n["source"]): {path_key(d) for d in n.get("dependencies", [])} for n in sem.get("files", [])}
    queue = list(relevant_paths)
    while queue:
        for dep in dependencies.get(queue.pop(), set()) - relevant_paths:
            relevant_paths.add(dep)
            queue.append(dep)
    scoped_prior = {}
    for stage, artifacts in prior.items():
        scoped_prior[stage] = {}
        for filename, doc in artifacts.items():
            if filename == "semantic-index.json":
                notes = []
                for row in doc.get("files", []):
                    relevant = path_key(row["source"]) in relevant_paths
                    notes.append({**row, "source": location(row["source"],file_refs),
                                  "dependencies": [location(d,file_refs) for d in row.get("dependencies", [])],
                                  "limitations": [x[:160 if relevant else 100] for x in row.get("limitations", [])],
                                  "summary": row.get("summary", "")[:240 if relevant else 120]})
                scoped_prior[stage][filename] = {**doc, "files": notes}
            elif filename in {"function-discovery.json", "action-inventory.json", "control-inventory.json"}:
                projection = {k: v for k, v in doc.items() if k not in {"candidates", "topology_review", "sinks"}}
                for key in ("functions", "agents", "workflows", "entities", "actions", "controls", "function_coverage", "workflow_coverage", "perspectives"):
                    if key in projection:
                        projection[key] = [compact_row(r, r.get("id", r.get("function_id", r.get("workflow_id"))) in scope and (key!="controls" or bool(signals.intersection(r.get("signal_ids",[])))),file_refs) for r in projection[key]]
                scoped_prior[stage][filename] = projection
            else:
                scoped_prior[stage][filename] = doc
    if "prerequisite_documents" in context:
        result["prerequisite_documents"] = scoped_prior

    # The full inventory is used locally by validators. The model needs the
    # entity identity list, not a second complete copy of every description.
    if "system_inventory" in context:
        inventory = context["system_inventory"]
        result["system_inventory"] = {**inventory, "entities": [
            {k: e[k] for k in ("id", "type", "name", "repository_ids") if k in e} for e in inventory.get("entities", [])]}

    if "prior_snapshot_hint" in context:
        hint = context["prior_snapshot_hint"]
        identities = defaultdict(list)
        for e in hint.get("evidence", []):
            if e.get("category") in categories and isinstance(e.get("identity_key"), str):
                # Include every identity for requested categories, including
                # shared or historically differently named functions. Do not
                # retransmit claims, hashes or hundreds of historical anchors.
                identities[e["category"]].append(e["identity_key"])
        result["prior_snapshot_hint"] = {"run_id": hint.get("run_id"),
            "note": "Prior identity keys by requested evidence category; reuse only for the same independently verified claim.",
            "identity_keys_by_category": {k: sorted(set(v)) for k, v in sorted(identities.items())}}
    return result
