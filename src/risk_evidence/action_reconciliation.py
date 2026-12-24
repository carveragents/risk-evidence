"""Preserve index-owned action sink identities and anchors in API drafts."""
from .discovery import anchor, surfaces, require


def reconcile_action_sinks(document, structural):
    """Restore exact anchors; omitted dispositions stay unresolved.

    Never infer a disposition or an action mapping from an anchor. Keep model
    citations as additional references, subject to the regular source validator.
    Duplicate IDs are ambiguous and must be rejected, not silently merged.
    """
    expected = {sid: anchor(f, s) for sid, (f, s) in
                surfaces(structural, {"action_sink"}).items()}
    rows = document["sinks"]
    require(isinstance(rows, list), "Action sinks must be an array")
    seen = set()
    restored = 0
    reconciled = []
    for row in rows:
        require(isinstance(row, dict) and isinstance(row.get("id"), str),
                "Action sink requires an ID")
        sid = row["id"]
        require(sid not in seen, "Duplicate action sink ID")
        seen.add(sid)
        if sid in expected:
            refs = row.get("sources", [])
            require(isinstance(refs, list), "Action sink sources must be an array")
            original = expected[sid]
            if original not in refs:
                restored += 1
                row = {**row, "sources": [original, *refs]}
        reconciled.append(row)
    missing = set(expected) - seen
    for sid in sorted(missing):
        reconciled.append({"id": sid, "sources": [expected[sid]],
                           "disposition": "unresolved", "action_ids": [],
                           "rationale": "API omitted this indexed action sink; review required."})
    document["sinks"] = reconciled
    return {"indexed_sinks": len(expected), "anchors_restored": restored,
            "omitted_sinks": len(missing)}


def reconcile_capability_scope(document, discovery):
    """Conservatively narrow conflicting API nominations against committed topology.

    Discovery is immutable at this stage. Do not add edges, infer alternate
    performers, or silently drop uncertainty. Retain the original nomination in
    the API audit; mark every affected function, workflow and sink unresolved.
    Unknown identities and malformed/duplicate IDs remain hard errors.
    """
    from .topology import rows_by_id, validate_capability_scope

    agents = rows_by_id(discovery["agents"])
    workflows = rows_by_id(discovery["workflows"])
    functions = rows_by_id(discovery["functions"])
    rows_by_id(document["actions"])
    related = {"agent_ids": agents, "workflow_ids": workflows, "function_ids": functions}
    accepted, review = [], []
    affected_functions, affected_workflows, affected_actions, quarantined = set(), set(), set(), set()
    for action in document["actions"]:
        for field, known in related.items():
            ids = action[field]
            require(isinstance(ids,list) and bool(ids) and all(isinstance(i,str) for i in ids),
                    f"{action['id']}: invalid {field}")
            require(len(ids)==len(set(ids)), f"{action['id']}: duplicate {field}")
            require(set(ids)<=known.keys(), f"{action['id']}: unknown capability {field}")
        # Keep only explicitly nominated workflows containing at least one
        # nominated agent, and explicitly nominated agents in those workflows.
        nominated_agents = set(action["agent_ids"])
        kept_workflows = [wid for wid in action["workflow_ids"]
                          if nominated_agents.intersection(workflows[wid]["agent_ids"])]
        linked_agents = {aid for wid in kept_workflows for aid in workflows[wid]["agent_ids"]}
        kept_agents = [aid for aid in action["agent_ids"] if aid in linked_agents]
        # A function must be served by a nominated agent and a nominated
        # workflow; intersect only, never broaden the model's asserted scope.
        linked_functions = {fid for wid in kept_workflows for fid in workflows[wid]["function_ids"]}
        agent_functions = {fid for aid in kept_agents for fid in agents[aid]["function_ids"]}
        kept_functions = [fid for fid in action["function_ids"] if fid in linked_functions & agent_functions]
        narrowed = {**action, "agent_ids":kept_agents, "workflow_ids":kept_workflows,
                    "function_ids":kept_functions}
        if all(narrowed[field]==action[field] for field in related):
            validate_capability_scope(action,discovery)
            accepted.append(action)
            continue
        aid = action["id"]
        affected_actions.add(aid)
        affected_functions.update(action["function_ids"])
        affected_workflows.update(action["workflow_ids"])
        removed = {k:[v for v in action[k] if v not in narrowed[k]] for k in related}
        retain = all(narrowed[k] for k in related)
        if retain:
            validate_capability_scope(narrowed,discovery)
            note = ("Capability scope was narrowed to committed discovery links; "
                    "omitted relationships require investigation.")
            narrowed["description"] += " " + note
            accepted.append(narrowed)
        else:
            quarantined.add(aid)
            note = "Capability nomination had no valid remaining scope and was quarantined for review."
        # Raw original remains an unverified nomination, not accepted scope.
        review.append({"capability_id":aid,"disposition":"narrowed" if retain else "quarantined",
                       "original_nomination":action,"removed_links":removed,
                       "retained_links":{k:narrowed[k] for k in related} if retain else {},
                       "reason":note})
        document["limitations"].append(f"{aid}: {note} Removed links: " +
            "; ".join(f"{k}={', '.join(v)}" for k,v in removed.items() if v))
    document["actions"] = accepted
    for coverage_key, id_key, affected in (
        ("function_coverage","function_id",affected_functions),
        ("workflow_coverage","workflow_id",affected_workflows)):
        for row in document[coverage_key]:
            if row[id_key] in affected:
                row["status"]="unresolved"
                row["rationale"] += " Capability scope conflict requires review; see inventory limitations and API scope reconciliation."
    affected_sinks = 0
    for sink in document["sinks"]:
        if affected_actions.intersection(sink["action_ids"]):
            sink["action_ids"] = [aid for aid in sink["action_ids"] if aid not in quarantined]
            sink["disposition"]="unresolved"
            sink["rationale"] += " Capability scope conflict requires review; original source anchors retained."
            affected_sinks += 1
    return {"narrowed":sum(r["disposition"]=="narrowed" for r in review),
            "quarantined":len(quarantined),"affected_sinks":affected_sinks,
            "reviews":review}
