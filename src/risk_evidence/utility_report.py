"""Small readable renderer for administrative outputs, with JSON available explicitly."""
from .index_report import cell, table


def markdown_disclosure_review(result):
    """Show the verified brief, with review metadata outside the ZIP content."""
    from .underwriting import render
    meta=result["manifest"]
    payload=result["payload"]
    lines=["# Disclosure review","",
           "**Approval status:** "+("Approved" if result["already_approved"] else "Pending human approval"),
           f"**Recipient:** {cell(meta['recipient'])}",
           f"**Package ID:** {cell(meta['package_id'])}",
           f"**Draft ZIP:** {cell(result['draft'])}",
           f"**SHA-256:** {cell(meta['sha256'])}",
           "",
           "The brief below matches the verified package. Review the full assessment JSON and information request files inside the ZIP before approving; use `--format json` for the exact brief payload on the terminal.",
           ""]
    # Present the topology links for review with human names, without modifying
    # the recipient-bound package or changing its approved Markdown bytes.
    functions={r["id"]:r["name"] for r in payload["functions"]}
    agents={r["id"]:r["name"] for r in payload["agents"]}
    workflows=payload["workflows"]
    if workflows and payload.get("schema_version") not in ("1.3","1.4","1.5"):
        lines += ["## Workflow relationships (from package JSON)",""]
        lines += table(["Workflow","Business functions","Agents / applications"],
                       [(w["name"],", ".join(functions.get(f,f) for f in w["function_ids"]),
                         ", ".join(agents.get(a,a) for a in w["agent_ids"])) for w in workflows])
        lines.append("")
    lines += ["---","",render(payload,portable="portable_manifest" in result).rstrip(),""]
    return "\n".join(lines)


def markdown_utility(command, description, result):
    if (command=="export" and isinstance(result,dict) and isinstance(result.get("payload"),dict)
            and result["payload"].get("report_kind")=="underwriting_brief"):
        return markdown_disclosure_review(result)
    lines = ["# " + command.capitalize(), "", description, ""]

    if command == "status":
        lines.extend([result["summary"], "", " | ".join(f"{k}: {v}" for k, v in result["status_glossary"].items()), "",
                      "System: " + cell(result["system_id"]), "Storage: " + cell(result["output"]), ""])
        run=result["selected_run"]
        if run:
            lines.extend(["Selected run: " + cell(run["id"]) + " (" + cell(run["status"]) + ")", "",
                          "Latest run: " + cell(result["latest"]["id"]), ""])
            lines.extend(table(["Stage","Status","Model","Started","Completed"],
                               [["capabilities" if s["name"]=="actions" else s["name"],
                                 s["status"],s["model"],s["started"],s["completed"]] for s in result["stages"]]))
        else:
            lines.append("No runs recorded.")
        lines.extend(["", "Run history: `" + result["history_command"] + "`", ""])
        return "\n".join(lines)

    def scalar(value):
        return not isinstance(value, (list, dict))

    def render(value, label=None, level=2):
        if label is not None:
            lines.extend(["#" * min(level, 6) + " " + cell(label), ""])
        if isinstance(value, dict):
            rows = [(k, v) for k, v in value.items() if scalar(v)]
            if rows:
                lines.extend(table(["Field", "Value"], rows))
                lines.append("")
            for key, child in value.items():
                if not scalar(child):
                    render(child, key, level+1)
        elif isinstance(value, list):
            if not value:
                lines.extend(["None.", ""])
            elif all(isinstance(x, dict) and all(scalar(v) for v in x.values()) for x in value):
                columns = list(dict.fromkeys(k for x in value for k in x))
                if columns:
                    lines.extend(table(columns, [[x.get(k) for k in columns] for x in value]))
                    lines.append("")
            elif all(scalar(x) for x in value):
                lines.extend(["- " + cell(x) for x in value])
                lines.append("")
            else:
                for number, child in enumerate(value, 1):
                    render(child, f"Record {number}", level+1)
        else:
            lines.extend([cell(value), ""])

    render(result)
    return "\n".join(lines).rstrip() + "\n"
