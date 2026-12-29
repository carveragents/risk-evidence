"""Portable ontology snapshots for the pinned public examples."""
import re

from .contracts import _check, canonical, schema
from .findings_markdown import plain
from .ontology import check_mapping, get, scan_input
from .ontology_boundaries import gaps
from .ontology_report import ORDER
from .security import reject_secrets
from .workflow import require


def snapshot(db, run_id, doc):
    binding = scan_input(db, run_id)
    require(binding, "No ontology bound to this scan")
    record = get(db, binding["version"])
    data = record["payload"]
    require(data["scope"]["fingerprint"] == doc["source_fingerprint"], "Ontology source differs from assessment")
    graph = data["graph"]
    concepts = [dict(c, id=data["ids"][c["key"]]) for c in graph["concepts"]]
    return dict(schema_version="1.0", system_id=data["system_id"], run_id=run_id,
                ontology_run_id=record["run_id"], version=record["version"], state_at_scan=binding["state"],
                commit=doc["sources"][0]["commit"], source_fingerprint=doc["source_fingerprint"],
                prompt_version=data["audit"]["prompt_version"], graph=dict(graph, concepts=concepts),
                ontology_mapping=doc["ontology"]["discovery"]["ontology_mapping"])


def contract():
    graph = schema("domain-ontology")
    concept = graph["properties"]["concepts"]["items"]
    concept["properties"]["id"] = {"type":"string", "pattern":"^concept-[a-f0-9]{32}$"}
    concept["required"].append("id")
    fields = {k: {"type":"string","minLength":1} for k in (
        "system_id", "run_id", "ontology_run_id", "commit", "source_fingerprint", "prompt_version", "state_at_scan")}
    fields.update(schema_version={"type":"string","enum":["1.0"]}, version={"type":"integer","minimum":1}, graph=graph,
                  ontology_mapping=schema("business-discovery")["properties"]["ontology_mapping"])
    return dict(type="object", properties=fields, required=list(fields), additionalProperties=False)


def artifacts(data, brief, manifest):
    rule = contract()
    _check(data, rule, "ontology")
    reject_secrets(data)
    require(brief["source_locations_included"] and len(manifest["repositories"]) == 1
            and data["commit"] == manifest["repositories"][0]["commit"]
            and all(data[k] == brief[k] for k in ("system_id", "run_id")), "Ontology scope mismatch")
    graph = data["graph"]
    nodes = graph["concepts"]
    keys = {c["key"] for c in nodes}
    require(len(keys) == len(nodes) == len({c["id"] for c in nodes}), "Duplicate ontology concept")
    require(all(e["source"] in keys and e["target"] in keys for e in graph["relationships"]),
            "Unknown ontology endpoint")
    check_mapping(dict(brief, ontology_mapping=data["ontology_mapping"]), dict(version=data["version"], concepts=nodes))
    return {"ontology.json":canonical(data)+b"\n", "ontology.md":markdown(data, brief).encode(),
            "ontology.schema.json":canonical(rule)+b"\n"}


def overview(data):
    graph = data["graph"]
    nodes = {c["key"]:c for kind in ORDER[:3] for c in graph["concepts"] if c["type"] == kind}
    ids = {key:f"n{i}" for i,key in enumerate(nodes)}
    lines = [f"Version {data['version']} · {data['state_at_scan'].replace('_',' ').lower()} at scan time · "
             f"{len(graph['concepts'])} concepts · {len(graph['relationships'])} relationships", "",
             "Arrows show containment from domain to business function to workflow. A standalone node has no direct parent shown here.", "",
             "```mermaid", "flowchart TD"]
    for key,c in nodes.items():
        label = re.sub(r"[^\w .,/()-]", " ", c["canonical_name"])
        kind = c["type"].replace("_", " ").title()
        lines.append(f'    {ids[key]}["{kind} · {label}"]')
    edges = set()
    for e in graph["relationships"]:
        a,b = e["source"],e["target"]
        if e["relationship"] == "PART_OF":
            a,b = b,a
        elif e["relationship"] != "CONTAINS":
            continue
        if a in nodes and b in nodes and ORDER.index(nodes[b]["type"]) == ORDER.index(nodes[a]["type"])+1:
            edges.add(f"    {ids[a]} --> {ids[b]}")
    return lines + sorted(edges) + ["```", ""]


def markdown(data, brief):
    graph = data["graph"]
    names = {c["key"]:plain(c["canonical_name"]) for c in graph["concepts"]}
    by_id = {c["id"]:names[c["key"]] for c in graph["concepts"]}
    lines = [f"# {plain(data['system_id'])} ontology", "", *overview(data),
             f"Source commit {data['commit']} · [Full evidence and identifiers](ontology.json) · [Schema](ontology.schema.json)", "",
             "## Review questions", ""]
    for field in ("ambiguities", "contradictions", "limitations", "hierarchy gaps"):
        items = gaps(graph) if field == "hierarchy gaps" else graph[field]
        lines.extend([f"### {field.title()} ({len(items)})", ""])
        lines.extend("- " + plain(re.sub(r"@[a-f0-9]{64}", "", t)) for t in items)
        lines.append("")
    lines.extend([f"Unmapped evidence references in the JSON file — {len(graph['unmapped_evidence'])}.", "",
                  "## How the assessment uses these concepts", "",
                  "| Assessment node | Ontology concepts | Reason |", "| --- | --- | --- |"])
    for link in data["ontology_mapping"]["links"]:
        node = next(n for n in brief[link["group"]] if n["id"] == link["node_id"])
        targets = ", ".join(by_id[i] for i in link["concept_ids"]) or "Unmatched"
        lines.append(f"| {plain(node['name'])} | {targets} | {plain(link['rationale'])} |")

    def sources(row):
        refs = []
        for ref in row["evidence"]:
            path = ref["reference_id"].rsplit("@",1)[0].split(":",1)[-1]
            if "line_start" in ref:
                path += f":{ref['line_start']}-{ref['line_end']}"
            refs.append(plain(path))
        return ", ".join(dict.fromkeys(refs))

    for kind in ORDER:
        group = [c for c in graph["concepts"] if c["type"] == kind]
        if group:
            lines.extend(["", "## "+kind.replace("_"," ").title(), "",
                          "| Concept | Definition | Evidence status | Sources |", "| --- | --- | --- | --- |"])
        for c in group:
            status = c["evidence_status"].lower().replace("_"," ")
            lines.append(f"| {names[c['key']]} | {plain(c['definition'])} | {status} | {sources(c)} |")
    lines.extend(["", "## Relationships", "", "| From | Relationship | To | Sources |", "| --- | --- | --- | --- |"])
    for e in graph["relationships"]:
        rel = e["relationship"].replace("_"," ").lower()
        lines.append(f"| {names[e['source']]} | {rel} | {names[e['target']]} | {sources(e)} |")
    return "\n".join(lines)+"\n"
