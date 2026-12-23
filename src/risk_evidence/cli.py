"""Deterministic command entrypoint. Semantic work is delegated to the host harness."""
import argparse
import json
import sys
from pathlib import Path
from .contracts import EvidenceError,jsonl,read_json,stable_id
from .function_findings import catalog,markdown_report,validate_findings
from .index_stage import build_index
from .workflow import Workflow
from .systems import init_system,repos
from .comparison import compare
from . import disclosure

def printer(value): print(json.dumps(value,indent=2,ensure_ascii=False))
def config_arg(p): p.add_argument("--config",required=True,help="Path to system.yaml")
def run_arg(p): p.add_argument("--run",required=True,help="Run ID")
def parser():
    p=argparse.ArgumentParser(prog="risk-evidence")
    c=p.add_subparsers(dest="command",required=True)
    c.add_parser("signals",help="Versioned insurer questionnaire catalog")
    idx=c.add_parser("index",help="Create run; incremental file/structural index")
    config_arg(idx); idx.add_argument("--full",action="store_true",help="Reparse all eligible files")
    init=c.add_parser("init",help="Register a system from local paths or explicit Git URLs")
    init.add_argument("--system-id",required=True); init.add_argument("--name",required=True)
    init.add_argument("--repo",action="append",required=True,help="Existing local directory or explicit Git URL"); init.add_argument("--output")
    systems=c.add_parser("systems",help="List systems in default local data directory")
    rs=c.add_parser("repos",help="Manage local repo scope"); config_arg(rs)
    sub=rs.add_subparsers(dest="operation",required=True)
    sub.add_parser("list")
    a=sub.add_parser("add"); a.add_argument("path",help="Local directory or Git URL"); a.add_argument("--id"); a.add_argument("--role"); a.add_argument("--url",help="Record Git origin metadata for an existing local directory")
    a=sub.add_parser("remove"); a.add_argument("id")
    a=sub.add_parser("move"); a.add_argument("id"); a.add_argument("path")
    st=c.add_parser("stage",help="Begin or commit a harness-driven stage"); config_arg(st); run_arg(st)
    st.add_argument("operation",choices=("begin","commit")); st.add_argument("name",choices=("semantic","discover","actions","evidence"))
    st.add_argument("--allow-partial",action="store_true"); st.add_argument("--harness"); st.add_argument("--model")
    seal=c.add_parser("seal",help="Seal a validated snapshot"); config_arg(seal);run_arg(seal);seal.add_argument("--allow-partial",action="store_true")
    for name in ("runs","status"):
        x=c.add_parser(name); config_arg(x)
    for name in ("run-show","report","gaps"):
        x=c.add_parser(name);config_arg(x);run_arg(x)
    x=c.add_parser("compare");config_arg(x);x.add_argument("a");x.add_argument("b")
    exp=c.add_parser("export",help="Local summary-only disclosure with explicit human approval");config_arg(exp)
    e=exp.add_subparsers(dest="operation",required=True)
    a=e.add_parser("prepare");run_arg(a);a.add_argument("--recipient",required=True);a.add_argument("--include-evidence",action="append",required=True)
    for name in ("review","approve","generate"):
        a=e.add_parser(name);a.add_argument("package_id")
    e.add_parser("history")
    x=c.add_parser("evidence");config_arg(x)
    y=x.add_subparsers(dest="operation",required=True)
    a=y.add_parser("list");run_arg(a)
    a=y.add_parser("show");run_arg(a);a.add_argument("id")
    a=y.add_parser("history");a.add_argument("id")
    a=c.add_parser("id",help="Derive stable evidence ID");a.add_argument("system");a.add_argument("category");a.add_argument("identity_key")
    for name in ("validate-findings","report-findings"):
        x=c.add_parser(name,help="Standalone draft validator/internal renderer (not a sealed run)")
        for opt in ("findings","inventory","evidence","manifest"):x.add_argument("--"+opt,required=True)
    return p

def main(argv=None):
    args=parser().parse_args(argv)
    try:
        cmd=args.command
        if cmd=="signals": printer(catalog()); return 0
        if cmd=="id": print(stable_id(args.system,args.category,args.identity_key));return 0
        if cmd=="init": printer(init_system(args.system_id,args.name,args.repo,args.output));return 0
        if cmd=="systems":
            root=Path.home()/".risk-intelligence"/"systems"
            printer([{"system_id":p.parent.name,"config":str(p)} for p in sorted(root.glob("*/system.yaml"))]);return 0
        if cmd=="repos":printer(repos(args.config,args.operation,getattr(args,"path",None),getattr(args,"id",None),getattr(args,"role",None),getattr(args,"url",None)));return 0
        if cmd=="index":
            result=build_index(args.config,full=args.full);printer(result);return 0 if result["status"]=="complete" else 2
        if cmd in ("validate-findings","report-findings"):
            f=read_json(args.findings);i=read_json(args.inventory);e=list(jsonl(args.evidence));m=read_json(args.manifest)
            validate_findings(f,i,e,m)
            if cmd=="report-findings":print(markdown_report(f,i,e),end="")
            else:printer({"validated":len(f["findings"]),"scope":"structure and linkage only"})
            return 0
        with Workflow(args.config,historical=cmd not in ("stage","seal")) as w:
            if cmd=="stage":
                if args.operation=="begin": result=w.begin(args.run,args.name,args.harness,args.model,args.allow_partial)
                else: result=w.commit(args.run,args.name,args.allow_partial)
            elif cmd=="seal":result=w.seal(args.run,args.allow_partial)
            elif cmd=="runs":result=w.registry.runs()
            elif cmd=="status":
                runs=w.registry.runs();result={"system_id":w.config["system_id"],"output":str(w.root),"latest":runs[0] if runs else None,
                                              "stages":w.registry.stages(runs[0]["id"]) if runs else []}
            elif cmd=="run-show":result={"run":w.registry.run(args.run),"stages":w.registry.stages(args.run)}
            elif cmd=="compare":result=compare(w,args.a,args.b)
            elif cmd=="report":print(w.report(args.run),end="");return 0
            elif cmd=="gaps":
                _,_,_,f=w.snapshot(args.run)
                result=[r for r in f["findings"] if r["status"] in ("not_found","could_not_be_determined") or r["conflicting"] or r.get("mechanism_state") in ("partial","adverse_behavior","absent_on_inspected_path")]
            elif cmd=="export":
                if args.operation=="prepare":result=disclosure.prepare(w,args.run,args.recipient,args.include_evidence)
                elif args.operation=="history":result=disclosure.history(w)
                else:result=getattr(disclosure,args.operation)(w,args.package_id)
            elif cmd=="evidence":
                if args.operation=="history":result=w.registry.history(args.id)
                else:
                    _,_,records,_=w.snapshot(args.run)
                    result=records if args.operation=="list" else next((r for r in records if r["id"]==args.id),None)
                    if result is None:raise EvidenceError("Evidence ID not in run")
            else:raise EvidenceError("Unknown command")
            printer(result);return 0
    except (EvidenceError,OSError,ValueError,KeyError,TypeError) as exc:
        print(f"risk-evidence: {exc}",file=sys.stderr);return 1
