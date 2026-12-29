"""Terminal and Markdown views of stored ontology versions."""
from shutil import get_terminal_size
from textwrap import fill

from .ontology_boundaries import gaps
from .contracts import EvidenceError
from .index_report import cell, table

ORDER = "DOMAIN BUSINESS_FUNCTION WORKFLOW AGENT APPLICATION ACTOR CAPABILITY SUB_CAPABILITY ACTION CONSTRAINT ENTITY STATE EVENT INTEGRATION".split()


def changes(data):
    lines = []
    for field, items in data.items():
        if field == "same_snapshot" or not items:
            continue
        lines.append("## " + field.replace("_", " ").capitalize())
        for item in items:
            lines.append("- " + cell(" → ".join(item) if isinstance(item, (tuple,list)) else item))
    return lines or ["No ontology changes."]


def render(result, args):
    if args.operation == "history":
        return "\n".join(table(["Version","State","Base","Created (UTC)","Run"], [
            [r["version"],r["state"],r["base_version"],r["created"][:19],r["run_id"]] for r in result
        ])) if result else "No ontology versions yet."
    if args.operation == "compare":
        return "\n".join([f"# Ontology v{args.version} → v{args.other}",
                          "Same source snapshot: " + cell(result["same_snapshot"]), *changes(result)])
    if args.operation == "catalog":
        return "\n".join(table(["Source","Path","Bytes"],[
            [r["source_id"],r["path"],r["bytes"]] for r in result]))
    data = result["payload"]
    graph = data["graph"]
    nodes = {c["key"]: c for c in graph["concepts"]}
    edges = graph["relationships"]
    focus = args.concept
    if focus and focus not in nodes:
        raise EvidenceError("Unknown concept. Use a key listed by ontology show.")
    width = max(48,min(105,get_terminal_size().columns))
    def paragraph(text, prefix="- "):
        return fill(cell(text), width=width, initial_indent=prefix, subsequent_indent=" "*len(prefix))

    def citations(item):
        for ref in item["evidence"]:
            source = ref["reference_id"].rsplit("@",1)[0]
            if "line_start" in ref:
                source += f":{ref['line_start']}-{ref['line_end']}"
            if ref.get("symbol"):
                source += "  " + ref["symbol"]
            yield paragraph(source, "    - ")
            yield paragraph(ref["evidence_type"].lower() + " · " + ref["explanation"], "      ")

    lines = [f"# {cell(data['system_id'])} · Ontology v{result['version']} · {result['state']}",
             f"Run {cell(result['run_id'])}",
             f"{len(nodes)} concepts · {len(edges)} relationships · {len(graph['unmapped_evidence'])} unmapped references"]
    if not focus:
        conflicts = sum(c["evidence_status"]=="CONFLICTING" for c in nodes.values())
        lines.append(f"Review: {len(graph['contradictions'])} contradictions · {len(graph['ambiguities'])} ambiguities · {conflicts} conflicting concepts")
        issues = gaps(graph)
        lines.append(f"{len(issues)} hierarchy gaps · Use --details for review or --concept KEY for sources.")
        lines.extend(["","## Hierarchy and responsibilities"])
        links = []
        for edge in edges:
            a,b,r = edge["source"],edge["target"],edge["relationship"]
            if r=="PART_OF":
                a,b,r=b,a,"CONTAINS"
            if r in ("CONTAINS","PERFORMS","INTEGRATES_WITH","ACTS_ON","PRODUCES","TRANSITIONS_TO"):
                links.append((ORDER.index(nodes[a]["type"]),a,r,b))
        for _,a,r,b in sorted(links):
            lines.append(paragraph(f"{nodes[a]['canonical_name']} → {r.lower().replace('_',' ')} → {nodes[b]['canonical_name']}"))
        if not links:
            lines.append("No hierarchy links recorded.")
        if args.details and issues:
            lines.extend(["","## Hierarchy gaps",*(paragraph(t) for t in issues)])
    for kind in ORDER:
        group = [c for k,c in nodes.items() if c["type"]==kind and (not focus or k==focus)]
        if not group:
            continue
        lines.extend(["", "## " + kind.replace("_"," ").title()])
        for c in group:
            lines.append(paragraph(f"{c['canonical_name']} · {c['evidence_status'].lower().replace('_',' ')} · {c['key']}"))
            if args.details or focus or kind in ("BUSINESS_FUNCTION","WORKFLOW"):
                lines.append(paragraph(c["definition"],"  "))
            if args.details or focus:
                if c["aliases"]:
                    lines.append(paragraph("Aliases: "+", ".join(c["aliases"]),"  "))
                lines.extend(citations(c))
    if args.details or focus:
        lines.extend(["","## Relationships"])
        for edge in edges:
            a,b = edge["source"],edge["target"]
            if focus and focus not in (a,b):
                continue
            relation = edge["relationship"].replace("_"," ").lower()
            lines.append(paragraph(f"{nodes[a]['canonical_name']} → {relation} → {nodes[b]['canonical_name']}"))
            lines.extend(citations(edge))
        if lines[-1]=="## Relationships":
            lines.append("None recorded.")
    if not focus:
        for field in ("contradictions","ambiguities","limitations"):
            if graph[field] and (field=="contradictions" or args.details):
                lines.extend(["","## "+field.title(),*(paragraph(t) for t in graph[field])])
        if args.details:
            for a,b in data["possible_duplicates"]:
                lines.append(paragraph(f"Possible duplicate: {a} / {b}"))
            lines.extend(paragraph(t) for t in data["scope"]["limitations"])
            if result["base_version"]:
                lines.extend(["",f"Changes from v{result['base_version']}",*changes(data["changes"])])
            for event in result["events"]:
                lines.append(paragraph(f"{event['state']} · {event['reviewer']} · {event['reason']}"))
    return "\n".join(lines)
