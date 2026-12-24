"""Render separately retained historical pilot JSON; no network or new analysis."""
from pathlib import Path
from risk_evidence.contracts import read_json
from risk_evidence.function_findings import markdown_report

PILOTS = {
    "cs-demo": ("OpenAI customer service agent demo", "openai/openai-cs-agents-demo", 43, "Airline FAQ and simulated compensation"),
    "executive-assistant": ("LangChain executive AI assistant", "langchain-ai/executive-ai-assistant", 27, "Email reply and calendar invitation"),
}


def render_pilot(name, bundle):
    title, repo, file_count, functions = PILOTS[name]
    repository = bundle["context"]["repositories"][0]
    commit = repository["commit"]
    url = "https://github.com/" + repo
    intro = (
        f"# {title}: selected-function evidence pilot\n\n"
        f"**Scope:** [{repo}]({url}/tree/{commit}) at commit `{commit}`. "
        f"{file_count} inventoried files; selected functions: {functions}.\n\n"
        "**Method:** Earlier manually curated static pilot (2026-12-22), checked against the pinned local checkout. "
        "This is not a full protocol-2 scan or a sealed registry snapshot. No model call, target code execution, "
        "observed test execution, independent review, or production alignment is claimed. "
        "Findings outside the two selected functions are not represented. This is example content drawn only "
        "from public source code; not an approved insurer disclosure.\n\n"
        f"[Detailed JSON]({name}-report.json) · "
        "[Pilot methodology and limitations](../../../docs/public-repo-trial.md) · [Public examples](../README.md)\n\n"
        "---\n\n"
    )
    return intro + markdown_report(
        bundle["function_findings"], bundle["system_inventory"], bundle["evidence"],
        repositories=[{**repository, "url": url}], title=False,
    )


if __name__ == "__main__":
    import argparse
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("report_dir",type=Path,help="Directory of historical pilot JSON files or the output of reproduce_public_pilot.py")
    args=parser.parse_args()
    for name in PILOTS:
        source=args.report_dir/(name+"-report.json")
        if not source.is_file():
            source=args.report_dir/name/"internal-report.json"
        bundle=read_json(source)
        output=source.with_name(name+"-report.md")
        output.write_text(render_pilot(name,bundle),encoding="utf-8")
        print(output)
