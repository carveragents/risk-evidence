"""Business topology, capability scope and control coverage for protocol 2."""
import re
from .contracts import validate, EvidenceError
from .function_findings import signals


def require(condition, message):
    if not condition:
        raise EvidenceError(message)


def rows_by_id(rows, key="id"):
    result = {r[key]: r for r in rows}
    require(len(result) == len(rows), "Duplicate " + key)
    return result


def checked_refs(refs, verifier, required=True):
    require(bool(refs) or not required, "Source references required")
    for ref in refs:
        verifier.check(ref)


def supported_workflow_scope(workflow, agents, functions):
    """Only retain nominated IDs that agree with the registered topology."""
    aids = [aid for aid in workflow["agent_ids"] if aid in agents]
    reachable = {fid for aid in aids for fid in agents[aid]["function_ids"]}
    fids = [fid for fid in workflow["function_ids"] if fid in reachable and fid in functions]
    return {**workflow, "agent_ids": aids, "function_ids": fids}


def reconcile_workflow_scope(doc):
    """Preserve incompatible nominations, never synthesize missing links."""
    validate("business-discovery", doc)
    agents = rows_by_id(doc["agents"])
    functions = rows_by_id(doc["functions"])
    rows_by_id(doc["workflows"])
    review = doc.get("workflow_scope_review", [])
    accepted = []
    quarantined = set()
    for workflow in doc["workflows"]:
        narrowed = supported_workflow_scope(workflow, agents, functions)
        if narrowed == workflow:
            accepted.append(workflow)
            continue
        retain = bool(narrowed["agent_ids"] and narrowed["function_ids"])
        review.append({"original_nomination": workflow, "disposition": "narrowed" if retain else "quarantined"})
        if retain:
            accepted.append(narrowed)
        else:
            quarantined.add(workflow["id"])
        removed = [key + "=" + ", ".join(v for v in workflow[key] if v not in narrowed[key])
                   for key in ("agent_ids", "function_ids") if workflow[key] != narrowed[key]]
        doc["limitations"].append(workflow["id"] + ": workflow scope requires review (" + "; ".join(removed) + "). No missing links inferred.")
    doc["workflows"] = accepted
    if review:
        doc["workflow_scope_review"] = review
    for row in doc.get("topology_review", []):
        if row["target_id"] in quarantined:
            row.update(disposition="unresolved", target_id=None,
                       rationale=row["rationale"] + " Target workflow quarantined for incompatible scope.")
    return {"narrowed": sum(r["disposition"] == "narrowed" for r in review),
            "quarantined": sum(r["disposition"] == "quarantined" for r in review),
            "reviews": review}


def validate_topology(doc, index, verifier):
    """Cross-check graph identities and multi-parent relationships."""
    functions = rows_by_id(doc["functions"])
    agents = rows_by_id(doc["agents"])
    workflows = rows_by_id(doc["workflows"])
    entities = rows_by_id(doc.get("entities", []))
    all_ids = list(functions) + list(agents) + list(workflows) + list(entities)
    require(len(all_ids) == len(set(all_ids)), "Topology identifiers must be unique across entity kinds")
    require(not any(e["type"] in ("ai_function","business_function","agent","application","workflow","capability","control") for e in entities.values()),
            "Business functions, agents, workflows, capabilities and controls belong in their dedicated collections")
    repos = {r["id"] for r in index["repositories"]}
    for agent in agents.values():
        require(set(agent["function_ids"]) <= functions.keys(), "Agent references unknown business function")
        require(set(agent["repository_ids"]) <= repos, "Agent references unknown repository")
        checked_refs(agent["sources"], verifier)
    for workflow in workflows.values():
        require(set(workflow["agent_ids"]) <= agents.keys(), "Workflow references unknown agent/application")
        reachable = {fid for aid in workflow["agent_ids"] for fid in agents[aid]["function_ids"]}
        require(set(workflow["function_ids"]) <= reachable, "Workflow business function not served by its agents")
        checked_refs(workflow["sources"], verifier)
    # Reserved generic nominations are preserved in a review ledger rather than
    # counted as additional topology nodes. Distinct/uncertain leads block completeness.
    review_complete=True; seen_nominations=set()
    target_groups={"ai_function":functions,"business_function":functions,"agent":agents,"application":agents,"workflow":workflows}
    for row in doc.get("topology_review",[]):
        n=row["nomination"]; require(n["id"] not in seen_nominations,"Duplicate topology nomination")
        seen_nominations.add(n["id"])
        require(n["type"] in (*target_groups,"capability","control"),"Unexpected review nomination type")
        if row["disposition"]=="alias":
            target=target_groups.get(n["type"],{}).get(row["target_id"])
            require(target is not None,"Topology alias references unknown or incompatible dedicated node")
            checked_refs(row["sources"],verifier)
        elif row["disposition"]=="deferred":
            require(n["type"] in ("capability","control") and row["target_id"] is None,"Only capability/control nominations may be deferred")
            checked_refs(row["sources"],verifier,required=False)
        else:
            require(row["target_id"] is None,"Unresolved topology nomination cannot have a target")
            checked_refs(row["sources"],verifier,required=False);review_complete=False
    workflow_reviews = doc.get("workflow_scope_review", [])
    seen_workflow_reviews = set()
    for row in workflow_reviews:
        original = row["original_nomination"]
        wid = original["id"]
        require(wid not in seen_workflow_reviews, "Duplicate workflow scope nomination")
        seen_workflow_reviews.add(wid)
        checked_refs(original["sources"], verifier)
        narrowed = supported_workflow_scope(original, agents, functions)
        require(narrowed != original, "Workflow scope nomination has no incompatibility")
        retains_scope = bool(narrowed["agent_ids"] and narrowed["function_ids"])
        if retains_scope:
            require(row["disposition"] == "narrowed" and workflows.get(wid) == narrowed,
                    "Workflow scope review does not match retained links")
        else:
            require(row["disposition"] == "quarantined" and wid not in all_ids,
                    "Quarantined workflow must not be an active topology node")
    if workflow_reviews:
        review_complete = False
    # A genuinely discovered business function must be linked to one or more
    # agents and workflows; running drafts may remain incomplete.
    return (review_complete and bool(functions) and
            {f for a in agents.values() for f in a["function_ids"]} == set(functions) and
            {a for w in workflows.values() for a in w["agent_ids"]} == set(agents) and
            {f for w in workflows.values() for f in w["function_ids"]} == set(functions))


def validate_capability_scope(action, discovery):
    agents = rows_by_id(discovery["agents"])
    workflows = rows_by_id(discovery["workflows"])
    require(set(action["agent_ids"]) <= agents.keys(), "Capability references unknown agent/application")
    require(set(action["workflow_ids"]) <= workflows.keys(), "Capability references unknown workflow")
    linked_agents = {a for wid in action["workflow_ids"] for a in workflows[wid]["agent_ids"]}
    require(set(action["agent_ids"]) <= linked_agents, "Capability agent not linked to workflow")
    linked_functions = {f for wid in action["workflow_ids"] for f in workflows[wid]["function_ids"]}
    agent_functions = {f for aid in action["agent_ids"] for f in agents[aid]["function_ids"]}
    require(set(action["function_ids"]) <= linked_functions & agent_functions, "Capability function not linked to workflow and agent")
    require(all(set(workflows[wid]["agent_ids"]) & set(action["agent_ids"]) for wid in action["workflow_ids"]),
            "Capability workflow must include a declared performing agent")


def functions_for(action):
    return action["function_ids"] if "function_ids" in action else [action["function_id"]]


def controls_template(index, discovery):
    return {"schema_version":"2.0","system_id":index["system_id"],"run_id":index["run_id"],"controls":[],
            "function_coverage":[{"function_id":f["id"],"status":"not_inspected","rationale":"Awaiting control discovery","sources":[]} for f in discovery["functions"]],
            "limitations":[]}


TECHNICAL_TARGET_TYPES = frozenset({"component", "service", "external_dependency"})


def technical_targets(discovery):
    return {e["id"]: e for e in discovery.get("entities", []) if e["type"] in TECHNICAL_TARGET_TYPES}


def reconcile_control_scope(document, discovery, capabilities):
    """Keep supported targets and preserve unsupported nominations separately."""
    # API proposals can name paths such as .github/workflows/ci.yml.
    # Preserve them as observations before validating confirmed identifier fields.
    rows = document.get("controls")
    if isinstance(rows, list):
        for row in rows:
            if not isinstance(row, dict) or not isinstance(row.get("unresolved_targets", []), list):
                continue
            for field in ("target_ids", "technical_target_ids"):
                values = row.get(field)
                if not isinstance(values, list) or not all(isinstance(v,str) for v in values):
                    continue
                invalid = [v for v in values if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.:-]*",v)]
                if invalid:
                    row[field] = [v for v in values if v not in invalid]
                    row["unresolved_targets"] = row.get("unresolved_targets", []) + [
                        {"target_id":v,"proposed_field":field} for v in invalid]
    validate("control-inventory", document)
    technical = set(technical_targets(discovery))
    business = {r["id"] for key in ("functions", "agents", "workflows") for r in discovery[key]}
    business.update(r["id"] for r in capabilities["actions"])
    moves, unresolved = [], []
    for row in document["controls"]:
        moved = [t for t in row["target_ids"] if t in technical]
        if moved:
            row["target_ids"] = [t for t in row["target_ids"] if t not in technical]
            row["technical_target_ids"] = list(dict.fromkeys(row.get("technical_target_ids", []) + moved))
            moves.append({"control_id": row["id"], "technical_target_ids": moved})
        nominations = list(row.get("unresolved_targets", []))
        for key, known in (("target_ids", business), ("technical_target_ids", technical)):
            if key not in row:
                continue
            for target in row[key]:
                if target not in known:
                    entry = {"target_id": target, "proposed_field": key}
                    if entry not in nominations:
                        nominations.append(entry)
            row[key] = [target for target in row[key] if target in known]
        if nominations:
            row["unresolved_targets"] = nominations
            note = "Unresolved control applicability: " + ", ".join(n["target_id"] for n in nominations) + ". Target relationships not established by discovery."
            if note not in row["limitations"]:
                row["limitations"].append(note)
            unresolved.append({"control_id": row["id"], "nominations": nominations})
    return {"moved_target_count": sum(len(m["technical_target_ids"]) for m in moves), "moves": moves,
            "unresolved_target_count": sum(len(r["nominations"]) for r in unresolved), "unresolved": unresolved}


def validate_control_scope(row, business_ids, technical_ids):
    unknown = sorted(set(row["target_ids"]) - business_ids)
    require(not unknown, "Control scope references unknown or non-business target: "+row["id"]+" — "+", ".join(unknown))
    unknown = sorted(set(row.get("technical_target_ids", [])) - technical_ids)
    require(not unknown, "Control scope references unknown or non-technical target: "+row["id"]+" — "+", ".join(unknown))
    unresolved = row.get("unresolved_targets", [])
    require(bool(row["target_ids"] or row.get("technical_target_ids") or unresolved), "Control scope requires at least one supported target or explicit unresolved nomination: "+row["id"])
    seen = set()
    for n in unresolved:
        field, target = n["proposed_field"], n["target_id"]
        require(field in ("target_ids", "technical_target_ids"), "Invalid unresolved control field")
        # A technical target proposed in the business field must be moved, not quarantined.
        require(target not in (business_ids | technical_ids if field == "target_ids" else technical_ids),
                "Supported control target cannot be unresolved: "+target)
        require((field, target) not in seen, "Duplicate unresolved control nomination")
        seen.add((field, target))
    if unresolved:
        require(bool(row["limitations"]), "Unresolved control scope requires limitations")


def validate_controls(document, index, discovery, capabilities, verifier, catalog_version=None):
    validate("control-inventory", document)
    require((document["system_id"], document["run_id"]) == (index["system_id"], index["run_id"]), "Control inventory run/system mismatch")
    controls = rows_by_id(document["controls"])
    functions = rows_by_id(discovery["functions"])
    nodes = [x["id"] for key in ("functions","agents","workflows") for x in discovery[key]] + [a["id"] for a in capabilities["actions"]]
    require(len(nodes) == len(set(nodes)), "Capability identifiers collide with topology")
    require(not set(controls) & (set(nodes) | {e["id"] for e in discovery.get("entities", [])}), "Control identifiers collide with scoped entities")
    coverage = rows_by_id(document["function_coverage"], "function_id")
    require(set(coverage) == set(functions), "Every business function needs control discovery coverage")
    for row in controls.values():
        validate_control_scope(row,set(nodes),set(technical_targets(discovery)))
        checked_refs(row["sources"], verifier)
        require(set(row["signal_ids"]) <= set(signals(catalog_version)), "Unknown insurer signal reference")
        if row["implementation_state"] != "implemented":
            require(bool(row["limitations"]), "Uncertain or stated-only control requires limitations")
    for row in coverage.values():
        checked_refs(row["sources"], verifier, required=row["status"]=="inspected")
    return all(r["status"]=="inspected" for r in coverage.values()) and all(c["implementation_state"]!="uncertain" and not c.get("unresolved_targets") for c in controls.values())


def assessment_entities(discovery, capabilities=None, controls=None):
    def entity(row, typ):
        result = {"id":row["id"],"type":typ,"name":row["name"],"description":row["description"]}
        if "repository_ids" in row:
            result["repository_ids"] = row["repository_ids"]
        return result
    nodes = [entity(f,"business_function") for f in discovery["functions"]]
    nodes += [entity(a,a["kind"]) for a in discovery["agents"]]
    nodes += [entity(w,"workflow") for w in discovery["workflows"]]
    if capabilities:
        nodes += [entity(a,"capability") for a in capabilities["actions"]]
    if controls:
        nodes += [entity(c,"control") for c in controls["controls"]]
    return nodes + discovery.get("entities", [])


def relationship_edges(discovery, capabilities, controls):
    def link(source, target, kind):
        return {"from":source,"to":target,"type":kind,"evidence_ids":[],"unresolved":False}
    result = [link(a["id"], f, "implements") for a in discovery["agents"] for f in a["function_ids"]]
    result += [link(a, w["id"], "performs") for w in discovery["workflows"] for a in w["agent_ids"]]
    result += [link(w["id"], f, "supports") for w in discovery["workflows"] for f in w["function_ids"]]
    result += [link(w, a["id"], "contains") for a in capabilities["actions"] for w in a["workflow_ids"]]
    result += [link(agent, a["id"], "performs") for a in capabilities["actions"] for agent in a["agent_ids"]]
    result += [link(c["id"], target, "constrains") for c in controls["controls"] for target in c["target_ids"]+c.get("technical_target_ids",[]) if c["implementation_state"]=="implemented"]
    return result
