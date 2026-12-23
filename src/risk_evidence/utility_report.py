"""Small readable renderer for administrative outputs, with JSON available explicitly."""
from .index_report import cell, table


def markdown_utility(command, description, result):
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
            lines.extend(["#" * min(level, 6) + " " + cell(label), "", "Recorded values for this section.", ""])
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
