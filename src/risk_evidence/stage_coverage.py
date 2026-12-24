"""Explain recorded coverage gaps without reinterpreting source or running models.

These projections mirror the completeness predicates, not the integrity checks.
A valid stage can have local gaps, inherited gaps, or deliberately bounded scope.
"""
from collections import Counter

STAGE_ORDER = ("index", "semantic", "discover", "actions", "controls", "evidence")


def stage_name(name):
    return "capabilities" if name == "actions" else name


def local_gaps(name, docs):
    gaps = []

    def add(code, message, **details):
        gaps.append({"code": code, "scope": "stage", "message": message, **details})

    def count(code, affected, total, label, **details):
        if affected:
            add(code, f"{affected}/{total} {label}", count=affected, total=total, **details)

    def states(code, rows, field, accepted, label):
        unresolved = Counter(row[field] for row in rows if row[field] not in accepted)
        if unresolved:
            breakdown = ", ".join(f"{n} {state}" for state, n in sorted(unresolved.items()))
            redundant = len(unresolved)==1 and label.endswith(next(iter(unresolved)))
            count(code, sum(unresolved.values()), len(rows), label if redundant else f"{label} ({breakdown})",
                  statuses=dict(unresolved))

    if name == "index":
        structural = docs["structural-index.json"]
        census = docs["source-index.json"]
        errors = len(structural["errors"])
        if errors:
            add("structural_errors", f"{errors} structural parser error(s)", count=errors)
        sources = census["repositories"] + census["additional_evidence"]
        count("source_census_incomplete", sum(not x["complete"] for x in sources),
              len(sources), "source locations have incomplete census coverage")
    elif name == "semantic":
        states("semantic_files_unresolved", docs["semantic-index.json"]["files"], "status",
               {"interpreted", "not_relevant"}, "indexed files not fully interpreted")
    elif name == "discover":
        doc = docs["function-discovery.json"]
        functions = {f["id"] for f in doc["functions"]}
        candidates = doc["candidates"]
        states("candidate_dispositions_unresolved", candidates, "disposition",
               {c["disposition"] for c in candidates} - {"unresolved"}, "discovery candidates unresolved")
        perspectives = [p["perspective"] for p in doc["perspectives"] if p["status"] != "complete"]
        count("discovery_perspectives_incomplete", len(perspectives), len(doc["perspectives"]),
              "discovery perspectives incomplete (" + ", ".join(sorted(perspectives)) + ")",
              perspectives=sorted(perspectives))
        mapped = {fid for c in candidates if c["disposition"] == "mapped" for fid in c["function_ids"]}
        if not functions:
            add("no_business_functions", "No business functions identified; discovery remains unresolved.",
                count=0)
        count("functions_without_mapped_candidates", len(functions - mapped), len(functions),
              "business functions not linked to a mapped candidate")
        if doc.get("schema_version") == "2.0":
            agents = doc["agents"]
            workflows = doc["workflows"]
            states("topology_nominations_unresolved", doc.get("topology_review", []), "disposition",
                   {"alias", "deferred"}, "topology nominations unresolved")
            reviews = doc.get("workflow_scope_review", [])
            if reviews:
                add("workflow_scope_unresolved", f"{len(reviews)} workflow nominations have incompatible scope; original links retained for review.", count=len(reviews))
            count("functions_without_agents", len(functions - {f for a in agents for f in a["function_ids"]}),
                  len(functions), "business functions not linked to an agent/application")
            count("functions_without_workflows", len(functions - {f for w in workflows for f in w["function_ids"]}),
                  len(functions), "business functions not linked to a workflow")
            count("agents_without_workflows", len({a["id"] for a in agents} - {a for w in workflows for a in w["agent_ids"]}),
                  len(agents), "agents/applications not linked to a workflow")
    elif name == "actions":
        doc = docs["action-inventory.json"]
        sinks = doc["sinks"]
        states("action_sinks_unresolved", sinks, "disposition",
               {s["disposition"] for s in sinks} - {"unresolved"}, "potential action sinks unresolved")
        for key, label in (("function_coverage", "business functions"), ("workflow_coverage", "workflows")):
            states(key + "_unresolved", doc.get(key, []), "status", {"mapped", "no_actions"},
                   label + " with unresolved capability coverage")
    elif name == "controls":
        doc = docs["control-inventory.json"]
        states("control_coverage_incomplete", doc["function_coverage"], "status", {"inspected"},
               "business functions without complete control inspection")
        controls = doc["controls"]
        count("control_scope_unresolved", sum(bool(c.get("unresolved_targets")) for c in controls), len(controls), "controls have unregistered or incompatible target nominations")
        states("control_implementation_uncertain", controls, "implementation_state",
               {c["implementation_state"] for c in controls} - {"uncertain"},
               "controls with uncertain implementation")
    elif name == "evidence":
        doc = docs["function-findings.json"]
        if doc.get("analysis_mode") == "flow_first":
            scenarios = [r["attributes"]["flow_risk"] for r in docs["evidence.jsonl"]
                         if "flow_risk" in r.get("attributes", {})]
            links = sum(len(r["triggered_signals"]) for r in scenarios)
            add("bounded_light_profile",
                f"Light profile: {len(scenarios)} source-backed scenarios/inquiries, {links} criterion relevance links; exhaustive criterion inspection was not performed.",
                risk_scenarios=len(scenarios), criterion_links=links)
            count("criteria_mapping_unavailable",
                  sum(r.get("criteria_mapping_state") == "unavailable" for r in scenarios),
                  len(scenarios), "risk scenarios with unavailable criteria mapping (no relevance conclusion)")
        else:
            states("criterion_inspection_incomplete", doc["findings"], "inspection_state",
                   {"inspected", "external_only"}, "function-criterion findings without resolved inspection")
    return gaps


def coverage_gaps(w, rid, name, docs, inputs, *, complete):
    if complete:
        return []
    gaps = local_gaps(name, docs)
    inherited = [stage_name(prior) for prior in STAGE_ORDER if prior in inputs
                 if w.registry.stage(rid, prior)["status"] == "incomplete"]
    if inherited:
        gaps.append({"code": "inherited_incomplete", "scope": "prerequisite", "stages": inherited,
                     "message": "Inherited incomplete coverage from: " + ", ".join(inherited)})
    if not gaps:
        gaps.append({"code": "other_coverage_gap", "scope": "stage",
                     "message": "Coverage is incomplete; inspect the recorded stage documents for details."})
    return gaps


def committed_gaps(w, rid, name, stage):
    """Use only committed artifacts, including historical and resumed stages."""
    if stage["status"] != "incomplete":
        return []
    if name == "index":
        docs = {key: w.json_artifact(rid, name, key)
                for key in ("source-index.json", "structural-index.json")}
    else:
        docs = w.stage_documents(rid, name, stage)
    return coverage_gaps(w, rid, name, docs, stage["inputs"], complete=False)
