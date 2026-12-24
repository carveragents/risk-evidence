"""Scope-aware inspection and refinement commands, shared by API and harness runs."""
import json
import sys
from pathlib import Path

from . import assessment as a
from .assessment_report import brief, questions_lines
from .contracts import EvidenceError
from .findings_markdown import plain
from .workflow import Workflow, require


def add_parser(commands, format_arg):
    p = commands.add_parser("assessment", help="Build, inspect, validate and refine portable three-scope assessments")
    p.add_argument("operation", choices=("build", "show", "report", "brief", "information-request", "requests", "template", "refine", "history", "validate", "logs"))
    selector = p.add_mutually_exclusive_group(required=True)
    selector.add_argument("--system", "--system-name", dest="system")
    selector.add_argument("--config", help="Explicit system.yaml path")
    selector.add_argument("--path", help="Standalone portable bundle directory (validate only)")
    p.add_argument("--run", help="Run ID; default latest snapshot (logs: latest run)")
    p.add_argument("--assessment", help="Assessment revision ID; default latest refinement")
    p.add_argument("--input", help="Local assessment-intake JSON file (refine)")
    p.add_argument("--scope", choices=a.SCOPES, help="Filter follow-up requests")
    p.add_argument("--question", help="Question ID for an intake template")
    p.add_argument("--finding", action="append", help="Explicit affected finding IDs for an intake template")
    format_arg(p)
    return p


def _emit(args, value, readable=None):
    if args.format == "json" or readable is None:
        print(json.dumps(value, indent=2, ensure_ascii=False))
    else:
        print(readable, end="" if readable.endswith("\n") else "\n")


def _paths_text(paths):
    return "# Assessment files\n\n" + "\n".join(f"- **{plain(k)}:** {plain(v)}" for k,v in paths.items())


def handle(args, select_run):
    operation = args.operation
    require(not args.input or operation=="refine", "--input requires refine")
    require(not args.scope or operation=="requests", "--scope requires requests")
    require(not (args.question or args.finding) or operation=="template", "--question/--finding require template")
    require(not args.assessment or operation not in ("build","history"), "--assessment does not apply to build/history")
    if args.path:
        require(operation=="validate" and not args.run and not args.assessment, "--path is standalone validation only")
        doc, _, _ = a.load_bundle(args.path)
        result = {"valid": True, "assessment_id": doc["assessment_id"], "system_id": doc["system_id"],
                  "scope_summary": doc["scope_summary"], "qualification": "Structural and digest validation, not verification of business or runtime claims."}
        _emit(args,result,brief(doc)+"\nBundle structure and digests: valid.\n")
        return 0
    with Workflow(args.config, historical=True, readonly=operation not in ("build","refine")) as w:
        rid = select_run(w,args,snapshot=operation!="logs")
        if operation=="build":
            paths=a.result_paths(a.baseline(w,rid))
            _emit(args,paths,_paths_text(paths))
            return 0
        if operation=="history":
            revisions=[]
            for path in a.revision_paths(w,rid):
                doc,_,_=a.load_bundle(path)
                revisions.append({"assessment_id":doc["assessment_id"],"created_at":doc["created_at"],"parent":doc["parent"],"path":str(path)})
            _emit(args,revisions,"# Assessment revisions\n\n" + "\n".join(f"- {plain(r['assessment_id'])} · {plain(r['created_at'])} · {plain(r['path'])}" for r in revisions))
            return 0
        if operation=="logs" and not args.assessment and not a.revision_paths(w,rid):
            events=a._events(w,rid)
            result={"run_id":rid,"state":w.registry.run(rid)["status"],"execution":a._execution(events),"events":events}
            _emit(args,result,"# Live recorded execution\n\n"+"\n".join(f"- {plain(e['timestamp'])} {plain(e['stage'])}: {plain(e['event'])}" for e in events))
            return 0
        if operation=="refine":
            require(args.input,"refine requires --input with an attributed context intake JSON")
            path=a.refine(w,rid,args.input,args.assessment)
            paths=a.result_paths(path)
            _emit(args,paths,_paths_text(paths))
            return 0
        path,doc,events,_=a.select(w,rid,args.assessment)
        if operation=="brief":
            from .underwriting import project,render
            payload=project(doc)
            _emit(args,payload,render(payload,private=True))
        elif operation=="information-request":
            from .underwriting import project
            from .information_request import document,render
            payload=document(project(doc))
            _emit(args,payload,render(payload))
        elif operation=="report":
            _emit(args,doc,(path/"reports/report.md").read_text())
        elif operation=="show":
            _emit(args,doc,brief(doc))
        elif operation=="requests":
            questions=[q for q in doc["open_questions"] if not args.scope or q["scope"]==args.scope]
            _emit(args,questions,"\n".join(questions_lines({**doc,"open_questions":questions})))
        elif operation=="template":
            require(args.question and args.finding,"template requires --question and at least one --finding from assessment requests --format json")
            q=next((q for q in doc["open_questions"] if q["id"]==args.question),None)
            require(q and q["scope"] in a.SCOPES[1:] and set(args.finding)<=set(q["finding_ids"]), "Question/finding mismatch or source-only question")
            template={"schema_version":a.VERSION,"system_id":doc["system_id"],"run_id":rid,"assessment_id":doc["assessment_id"],
                      "entries":[{"scope":q["scope"],"kind":"qa","question_id":q["id"],"finding_ids":list(dict.fromkeys(args.finding)),
                                  "author":"","role":"","as_of":a.now()[:10],"statement":"","stance":"information"}]}
            if q["scope"]=="deployment":
                template["entries"][0].update(environment="unknown",profile="unknown")
            # The intentionally blank template cannot be accepted as evidence.
            print(json.dumps(template,indent=2,ensure_ascii=False))
        elif operation=="validate":
            _emit(args,{"valid":True,"assessment_id":doc["assessment_id"],"assessment":str(path),"scope_summary":doc["scope_summary"]},
                  "Bundle structure and digests: valid. This is not verification of factual claims.\n")
        elif operation=="logs":
            result={"run_id":rid,"assessment_id":doc["assessment_id"],"execution":a._execution(events),"events":events}
            _emit(args,result,(path/"reports/execution.md").read_text())
        else:
            raise EvidenceError("Unknown assessment operation")
    return 0
