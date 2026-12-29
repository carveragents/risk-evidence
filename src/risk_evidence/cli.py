"""Deterministic command entrypoint. Semantic work is delegated to the host harness or explicit API runner."""
import argparse
import json
import sys
import sqlite3
import shlex
import traceback
from . import __version__
from pathlib import Path
from .contracts import EvidenceError,jsonl,read_json,stable_id
from .function_findings import catalog,markdown_report,validate_findings
from .index_stage import build_index
from .workflow import Workflow
from .systems import init_system,repos,list_systems,resolve_system,configure,documents
from .comparison import compare
from . import disclosure, inspection
from .index_report import markdown_index
from .stage_report import markdown_stage
from .output_explanations import explain, UTILITY_PURPOSE
from .display_locations import locations
from .glossary import glossary
from .utility_report import markdown_utility

def printer(value): print(json.dumps(value,indent=2,ensure_ascii=False))
def print_pipeline(result,stage,operation,output_format,w,config):
    output=explain(stage,operation,{**result,"analysis_protocol":w.protocol(result["run_id"]),"locations":locations(w,config,result,stage),"glossary":glossary(stage)})
    if output_format=="json": printer(output)
    elif stage=="index": print(markdown_index(output),end="")
    else: print(markdown_stage(output,stage,operation),end="")
def format_arg(p,inherited=False):
    p.add_argument("--format",choices=("json","markdown","table"),
                   default=argparse.SUPPRESS if inherited else "table",
                   help="Output format (default: table; markdown is the same readable view)")
def print_utility(args,result):
    if args.format=="json": printer(result)
    else: print(markdown_utility(args.command,UTILITY_PURPOSE[args.command],result),end="")
def config_arg(p):
    g=p.add_mutually_exclusive_group(required=True)
    g.add_argument("--system","--system-name",dest="system",help="Registered system ID or unique display name")
    g.add_argument("--config",help="Explicit system.yaml path (including custom storage)")
def run_arg(p,required=False,*,snapshot=False):
    default="latest sealed or provisional snapshot" if snapshot else "latest run"
    p.add_argument("--run",required=required,help="Run ID" if required else f"Run ID (defaults to {default})")
def inspection_args(p,full=False):
    g=p.add_mutually_exclusive_group()
    p.add_argument("operation",nargs="?",choices=("create","show","validate") if full else ("commit","show","validate"),help="Operation (default: create)" if full else "Operation (default: commit)")
    if full: g.add_argument("--full",action="store_true",help="Reparse all eligible files")
    g.add_argument("--show",action="store_true",help="Legacy alias for show")
    g.add_argument("--validate",action="store_true",help="Legacy alias for validate")
    p.add_argument("--details",action="store_true",help="Include full documents with show")

def parser():
    p=argparse.ArgumentParser(
        prog="risk-evidence",
        description="Collect and review source-backed AI risk evidence.",
        epilog="Pipeline: stage run index → semantic → discover → capabilities → controls → evidence → seal commit. "
               "Inspect and commit each model-assisted draft before continuing. Omit --run for the latest run (findings: latest sealed/provisional snapshot); use stage runs to browse history. Use COMMAND --help for details.")
    p.add_argument("--version",action="version",version=f"%(prog)s {__version__}")
    p.add_argument("--debug",action="store_true",help="Show Python stack trace for troubleshooting (may contain private paths)")
    c=p.add_subparsers(dest="command",required=True,metavar="COMMAND",title="Commands")
    c.add_parser("signals",description="Versioned insurer questionnaire catalog")
    # Parse legacy invocations without advertising index as a top-level command.
    idx=c.add_parser("index",description="Legacy alias; prefer stage run/show/validate index.")
    config_arg(idx); run_arg(idx,False); inspection_args(idx,full=True)
    format_arg(idx)
    idx.add_argument("--file",help="Show structural candidates for an exact repository-relative path")
    init=c.add_parser("init",description="Register a system from local paths or explicit Git URLs")
    init.add_argument("--system-id","--system","--system-name",dest="system_id",required=True); init.add_argument("--name",help="Display name (defaults to system ID)")
    init.add_argument("--repo",action="append",required=True,help="Existing local directory or explicit Git URL"); init.add_argument("--output")
    systems=c.add_parser("systems",help="Register or list systems; manage repositories, configuration and models")
    models=c.add_parser("models",description="List model identifiers accessible with the selected API provider");config_arg(models);format_arg(models);models.add_argument("--provider",choices=("openai","openrouter"))
    models.add_argument("--show-provider-error",action="store_true",help="Display provider error.message locally on stderr (may contain private source information; not saved by the scanner)")
    cfg=c.add_parser("config",description="Format or manage a system configuration");config_arg(cfg);format_arg(cfg)
    cfgsub=cfg.add_subparsers(dest="operation",required=True)
    fmt=cfgsub.add_parser("format",help="Convert configuration to block YAML without changing values");format_arg(fmt,inherited=True)
    defaults=cfgsub.add_parser("defaults",help="Add missing analysis defaults without changing explicit values");format_arg(defaults,inherited=True)
    prov=cfgsub.add_parser("provider",help="Set the default API provider");prov.add_argument("provider",choices=("openai","openrouter"));format_arg(prov,inherited=True)
    mod=cfgsub.add_parser("model",help="Set the default or a per-stage model preference");mod.add_argument("name",choices=("default","semantic","discover","actions","capabilities","controls","evidence"));mod.add_argument("model");mod.add_argument("--provider",choices=("openai","openrouter"));format_arg(mod,inherited=True)
    rs=c.add_parser("repos",description="Manage local repo scope"); config_arg(rs)
    sub=rs.add_subparsers(dest="operation",required=True)
    sub.add_parser("list")
    a=sub.add_parser("add"); a.add_argument("path",help="Local directory or Git URL"); a.add_argument("--id"); a.add_argument("--role"); a.add_argument("--url",help="Record Git origin metadata for an existing local directory")
    a=sub.add_parser("remove"); a.add_argument("id")
    a=sub.add_parser("move"); a.add_argument("id"); a.add_argument("path")
    doc=c.add_parser("documents",description="Register supplemental local documents; explicitly authorize API transmission");config_arg(doc);format_arg(doc)
    ds=doc.add_subparsers(dest="operation",required=True)
    x=ds.add_parser("list");format_arg(x,inherited=True)
    x=ds.add_parser("add");x.add_argument("path");x.add_argument("--id");x.add_argument("--role");x.add_argument("--allow-api",action="store_true",help="Authorize transmission of document context to the configured API provider");format_arg(x,inherited=True)
    x=ds.add_parser("remove");x.add_argument("id");format_arg(x,inherited=True)
    ont=c.add_parser("ontology",help="Extract, review and version the system domain model")
    config_arg(ont)
    run_arg(ont)
    format_arg(ont)
    ont.add_argument("--details",action="store_true",help="Include definitions, links, citations and review notes")
    ont.add_argument("--concept",help="Show one concept by key with sources and relationships")
    ont.add_argument("operation",choices=("catalog","extract","history","show","compare","review","approve","reject"))
    ont.add_argument("--version",type=int)
    ont.add_argument("--other",type=int)
    ont.add_argument("--file",help="Reviewed graph JSON for a new draft instead of API extraction")
    ont.add_argument("--reviewer",default="")
    ont.add_argument("--reason",default="")
    ont.add_argument("--retire",action="append",default=[])
    ont.add_argument("--provider",choices=("openai","openrouter"))
    ont.add_argument("--model")
    ont.add_argument("--max-requests",type=int,default=35)
    ont.add_argument("--max-input-chars",type=int,default=6000000)
    ont.add_argument("--max-output-tokens",type=int,default=16000)
    st=c.add_parser("stage",help="Run, inspect, validate or commit stages; list run history"); config_arg(st); run_arg(st,False)
    st.add_argument("operation",choices=("begin","run","show","validate","commit","runs")); st.add_argument("name",nargs="?",choices=("index","semantic","discover","actions","capabilities","controls","evidence"))
    format_arg(st)
    st.add_argument("--full",action="store_true",help="Index run only: reparse all eligible files")
    st.add_argument("--details",action="store_true",help="Index show only: include full documents")
    st.add_argument("--file",help="Index show only: filter to an exact repository-relative path")
    st.add_argument("--allow-partial",action="store_true"); st.add_argument("--harness"); st.add_argument("--model");st.add_argument("--provider",choices=("openai","openrouter"),help="Override configured API provider for this stage run")
    st.add_argument("--max-requests",type=int,default=100,help="Maximum API requests per stage")
    st.add_argument("--max-input-chars",type=int,default=8_000_000,help="Cumulative API request-size limit in UTF-8 bytes")
    st.add_argument("--max-output-tokens",type=int,default=16000,help="Maximum output tokens per API request")
    st.add_argument("--workers",type=int,choices=range(1,9),default=4,help="Concurrent exhaustive evidence conversations (default: 4)")
    st.add_argument("--profile",choices=("light","exhaustive"),help="API stage run profile; honors a recorded scan profile. Initial standalone stages default to exhaustive.")
    st.add_argument("--retries",type=int,choices=range(6),default=2,help="Maximum retries per transient API request (default: 2; 0 disables)")
    st.add_argument("--show-provider-error",action="store_true",help="API stage run only: display provider error.message locally on stderr (may contain private source information; not saved by the scanner)")
    auto=c.add_parser("scan",help="Run the full API pipeline, auto-commit validated drafts, seal and write private reports")
    config_arg(auto);auto.add_argument("--run",help="Resume this exact open run (default: create a new run)");format_arg(auto)
    auto.add_argument("--model",help="Override model for every model-assisted stage")
    auto.add_argument("--profile",choices=("light","exhaustive"),help="New runs default to light: bounded flow-first assessment; exhaustive is the legacy questionnaire matrix. Existing runs retain their recorded profile.")
    auto.add_argument("--provider",choices=("openai","openrouter"))
    auto.add_argument("--allow-partial",action="store_true",help="Explicitly accept incomplete stages and a provisional snapshot")
    auto.add_argument("--max-requests",type=int,default=100,help="Maximum API attempts per light scan invocation (per stage for exhaustive)")
    auto.add_argument("--max-input-chars",type=int,default=8_000_000,help="Maximum cumulative API request bytes per light scan invocation (per stage for exhaustive)")
    auto.add_argument("--max-output-tokens",type=int,default=16000,help="Maximum output tokens per request")
    auto.add_argument("--workers",type=int,choices=range(1,9),default=4,help="Concurrent evidence conversations (default: 4)")
    auto.add_argument("--retries",type=int,choices=range(6),default=2,help="Maximum retries per transient API request (default: 2; 0 disables)")
    auto.add_argument("--show-provider-error",action="store_true",help="Display provider error.message locally on stderr (may contain private source information; not saved by the scanner)")
    auto.epilog="Creates a new index unless --run selects an exact open run. Automatically commits structurally validated AI drafts; no human review or disclosure approval is implied."
    from .assessment_cli import add_parser as add_assessment_parser
    add_assessment_parser(c, format_arg)
    seal=c.add_parser("seal",help="Seal a validated snapshot"); config_arg(seal);run_arg(seal,False);inspection_args(seal);format_arg(seal);seal.add_argument("--allow-partial",action="store_true")
    for name in ("runs","status"):
        x=c.add_parser(name,**({"help":UTILITY_PURPOSE[name]} if name=="status" else {"description":UTILITY_PURPOSE[name]})); config_arg(x)
        if name=="status":run_arg(x)
    for name in ("run-show","report","gaps"):
        x=c.add_parser(name,description=UTILITY_PURPOSE[name]);config_arg(x);run_arg(x,snapshot=name in ("report","gaps"))
    x=c.add_parser("requests",description=UTILITY_PURPOSE["requests"]);config_arg(x);run_arg(x,snapshot=True);format_arg(x)
    x=c.add_parser("compare",description=UTILITY_PURPOSE["compare"]);config_arg(x);x.add_argument("a");x.add_argument("b",nargs="?",help="Newer run ID (defaults to latest sealed or provisional snapshot)")
    exp=c.add_parser("export",description="Local summary-only disclosure; direct or optionally reviewed export");config_arg(exp)
    e=exp.add_subparsers(dest="operation",required=True)
    for operation in ("prepare", "direct"):
        a=e.add_parser(operation, help="Export locally without human approval" if operation=="direct" else "Prepare for optional human approval")
        run_arg(a,snapshot=True)
        a.add_argument("--recipient",required=True)
        selection=a.add_mutually_exclusive_group(required=True)
        selection.add_argument("--include-evidence",action="append")
        selection.add_argument("--brief",action="store_true",help="Select underwriting brief and JSON")
        a.add_argument("--include-source-locations",action="store_true",help="Brief only: include repository-relative file/line proof references and eligible HTTPS repository URLs (no excerpts)")
        if operation=="direct":
            a.add_argument("--automated-review", action="store_true", help="Run a model-assisted source review (API costs apply) and include review and offline HTML")
            a.add_argument("--provider", choices=("openai","openrouter"))
            a.add_argument("--model")
            a.add_argument("--max-requests",type=int,default=30)
            a.add_argument("--max-input-chars",type=int,default=6000000)
            a.add_argument("--max-output-tokens",type=int,default=12000)
            destination=a.add_mutually_exclusive_group()
            destination.add_argument("--output",metavar="ZIP",help="Also copy the ZIP to this exact local path (no overwrite)")
            destination.add_argument("--output-dir",metavar="DIR",help="Also copy a named system/run ZIP to this local directory (no overwrite)")
    for name in ("review","approve","generate"):
        a=e.add_parser(name);a.add_argument("package_id")
    e.add_parser("history")
    x=c.add_parser("evidence",description=UTILITY_PURPOSE["evidence"]);config_arg(x)
    y=x.add_subparsers(dest="operation",required=True)
    a=y.add_parser("list");run_arg(a,snapshot=True)
    a=y.add_parser("show");run_arg(a,snapshot=True);a.add_argument("id")
    a=y.add_parser("history");a.add_argument("id")
    a=c.add_parser("id",description="Derive stable evidence ID");a.add_argument("system");a.add_argument("category");a.add_argument("identity_key")
    for name in ("validate-findings","report-findings"):
        x=c.add_parser(name,description="Standalone draft validator/internal renderer (not a sealed run)")
        for opt in ("findings","inventory","evidence","manifest"):x.add_argument("--"+opt,required=True)
    for name in ("init","systems","signals","repos","runs","status","run-show","report","gaps","compare","export","evidence","validate-findings"):
        format_arg(c.choices[name])
    for group in (sub,e,y):
        for child in group.choices.values(): format_arg(child,inherited=True)
    for group in (c,sub,e,y,cfgsub):
        for child in group.choices.values():
            child.add_argument("--debug",action="store_true",default=argparse.SUPPRESS,help="Show Python stack trace")
    # Reuse the legacy parsers so aliases and grouped commands share arguments.
    system_sub=systems.add_subparsers(dest="system_operation",metavar="OPERATION")
    listing=system_sub.add_parser("list",help="List registered systems")
    format_arg(listing,inherited=True)
    listing.add_argument("--debug",action="store_true",default=argparse.SUPPRESS)
    for name in ("init","repos","config","models","documents"):
        parent=c.choices[name]
        system_sub.add_parser(name,parents=[parent],add_help=False,help=parent.description,description=parent.description)
    findings=c.add_parser("findings",help="Review reports, gaps and evidence; compare or approve exports")
    findings.add_argument("--debug",action="store_true",default=argparse.SUPPRESS,help="Show Python stack trace")
    findings_sub=findings.add_subparsers(dest="finding_operation",required=True,metavar="OPERATION")
    for public,legacy in FINDING_COMMANDS.items():
        parent=c.choices[legacy]
        findings_sub.add_parser(public,parents=[parent],add_help=False,help=parent.description,description=parent.description)
    return p

FINDING_COMMANDS={"report":"report","gaps":"gaps","evidence":"evidence","compare":"compare",
                  "export":"export","signals":"signals","id":"id",
                  "requests":"requests","validate-draft":"validate-findings","report-draft":"report-findings"}

def normalize_group_command(args):
    if args.command=="systems":
        operation=args.system_operation
        if operation and operation!="list": args.command=operation
    elif args.command=="findings":
        args.command=FINDING_COMMANDS[args.finding_operation]

def history_command(args):
    selector=("--system "+shlex.quote(args.system) if getattr(args,"system",None)
              else "--config "+shlex.quote(str(args.config)))
    return "risk-evidence stage runs "+selector

def select_run(w,args,*,snapshot=False,run_id=None):
    explicit=run_id if run_id is not None else getattr(args,"run",None)
    try: rid=inspection.latest_run(w,explicit,snapshot=snapshot)
    except EvidenceError as exc: raise EvidenceError(f"{exc}; run history: {history_command(args)}") from exc
    run=w.registry.run(rid)
    print(f"Selected run: {rid} ({run['status']}; started {run['started']}) | Run history: {history_command(args)}",file=sys.stderr)
    if snapshot and explicit is None:
        latest=inspection.latest_run(w)
        if latest!=rid:
            print(f"Newest run {latest} has no sealed snapshot; using latest available snapshot {rid}.",file=sys.stderr)
    return rid

def normalize_stage_command(args):
    """Route the deterministic first stage to the existing index implementation."""
    if args.command != "stage":
        return
    if args.operation=="runs":
        if args.run: raise EvidenceError("stage runs lists history; omit --run")
        if args.full or args.details or args.file or args.harness or args.model or args.provider or args.profile or args.allow_partial or args.show_provider_error:
            raise EvidenceError("stage runs is read-only history; execution and inspection options do not apply")
        args.command="runs"
        args.stage_filter="actions" if args.name=="capabilities" else args.name
        return
    if args.name is None:
        raise EvidenceError("Specify a stage: index, semantic, discover, capabilities, controls or evidence")
    if args.name != "index":
        if args.full or args.details or args.file:
            raise EvidenceError("--full, --details and --file are only for stage index operations")
        if args.name == "capabilities":
            args.name = "actions"
        return
    if args.operation in ("begin", "commit"):
        raise EvidenceError("Index has no draft; use stage run index to create a run and record the index")
    if (args.harness or args.model or args.provider or args.profile or args.allow_partial or args.show_provider_error or
            args.max_requests != 100 or args.max_input_chars != 8_000_000 or args.max_output_tokens != 16000):
        raise EvidenceError("Index is deterministic; model, harness, API budget and --allow-partial options do not apply")
    args.command = "index"
    args.operation = "create" if args.operation == "run" else args.operation
    args.show = args.validate = False


def main(argv=None):
    arguments=sys.argv[1:] if argv is None else argv
    command_parser=parser()
    if not arguments:
        command_parser.print_help()
        return 0
    args=command_parser.parse_args(arguments)
    try:
        normalize_group_command(args)
        normalize_stage_command(args)
        cmd=args.command
        if cmd in UTILITY_PURPOSE and getattr(args,"format","json")=="json":
            print(UTILITY_PURPOSE[cmd],file=sys.stderr)
        if cmd=="signals": print_utility(args,catalog()); return 0
        if cmd=="id": print(stable_id(args.system,args.category,args.identity_key));return 0
        if cmd=="init": print_utility(args,init_system(args.system_id,args.name or args.system_id,args.repo,args.output));return 0
        if cmd=="systems":print_utility(args,list_systems());return 0
        if getattr(args,"system",None) is not None:
            args.config=resolve_system(args.system)
        if cmd=="assessment":
            from .assessment_cli import handle
            return handle(args,select_run)
        if cmd=="models":
            from .api_provider import api_environment,make_provider,model_selection
            from .inventory import load_config
            cfg=load_config(args.config,check_inputs=False)
            selected,_=model_selection(cfg,provider=args.provider)
            provider=make_provider(selected,api_environment(cfg),show_provider_error=args.show_provider_error)
            print_utility(args,[{"id":m} for m in provider.models()]);return 0
        if cmd=="scan":
            from .scan import scan
            result=scan(args.config,run_id=args.run,model=args.model,provider=args.provider,allow_partial=args.allow_partial,
                        max_requests=args.max_requests,max_input_chars=args.max_input_chars,max_output_tokens=args.max_output_tokens,workers=args.workers,retries=args.retries,profile=args.profile,show_provider_error=args.show_provider_error)
            print_utility(args,result)
            return 2 if result["status"]=="provisional" else 0
        if cmd=="config":print_utility(args,configure(args.config,args.operation,getattr(args,"name",None),getattr(args,"model",None),getattr(args,"provider",None)));return 0
        if cmd=="documents":print_utility(args,documents(args.config,args.operation,getattr(args,"path",None),getattr(args,"id",None),getattr(args,"role",None),getattr(args,"allow_api",False)));return 0
        if cmd=="repos":print_utility(args,repos(args.config,args.operation,getattr(args,"path",None),getattr(args,"id",None),getattr(args,"role",None),getattr(args,"url",None)));return 0
        if cmd in ("index","seal"):
            legacy="show" if args.show else "validate" if args.validate else None
            if legacy and args.operation and legacy!=args.operation:
                raise EvidenceError("Conflicting operation and legacy flag")
            args.operation=args.operation or legacy or ("create" if cmd=="index" else "commit")
            args.show=args.operation=="show"
            args.validate=args.operation=="validate"
            if args.details and not args.show: raise EvidenceError("--details requires show")
            if cmd=="index" and args.file and not args.show: raise EvidenceError("--file requires show")
            if cmd=="index" and args.run and args.operation=="create": raise EvidenceError("--run requires show or validate")
            if cmd=="index" and args.full and args.operation!="create": raise EvidenceError("--full requires create")
        if cmd=="index" and args.operation=="create":
            result=build_index(args.config,full=args.full)
            with Workflow(args.config,historical=True,readonly=True) as w:
                print_pipeline(result,"index","create",args.format,w,args.config)
            return 0 if result["status"]=="complete" else 2
        if cmd in ("validate-findings","report-findings"):
            f=read_json(args.findings);i=read_json(args.inventory);e=list(jsonl(args.evidence));m=read_json(args.manifest)
            validate_findings(f,i,e,m)
            if cmd=="report-findings":print(markdown_report(f,i,e,repositories=m["repositories"]),end="")
            else:print_utility(args,{"validated":len(f["findings"]),"scope":"structure and linkage only"})
            return 0
        inspecting=(cmd in ("index","seal") and (args.show or args.validate)) or (cmd=="stage" and args.operation in ("show","validate"))
        if inspecting:
            with Workflow(args.config,historical=True,readonly=True) as w:
                rid=select_run(w,args)
                if cmd=="index": result=inspection.inspect_index(w,rid,validating=args.validate,details=args.details,file=args.file)
                elif cmd=="seal": result=inspection.inspect_snapshot(w,rid,validating=args.validate,details=args.details)
                else: result=inspection.inspect_stage(w,rid,args.name,validating=args.operation=="validate")
                stage=args.name if cmd=="stage" else cmd
                operation=args.operation if cmd=="stage" else ("validate" if args.validate else "show")
                print_pipeline(result,stage,operation,args.format,w,args.config)
                return 2 if result.get("validation",{}).get("complete") is False else 0
        with Workflow(args.config,historical=cmd not in ("stage","seal"),
                      readonly=(cmd=="ontology" and args.operation in ("catalog","show","history","compare")) or
                      cmd in ("runs","status","run-show","compare","report","gaps","evidence","requests") or
                      (cmd=="export" and args.operation in ("review","history"))) as w:
            if (cmd in ("stage","seal","report","gaps","run-show","requests")
                or cmd=="evidence" and args.operation!="history"
                or cmd=="export" and args.operation in ("prepare","direct")):
                args.run=select_run(w,args,snapshot=cmd in ("report","gaps","evidence","export","requests"))
            if cmd=="ontology":
                from .ontology import handle
                from .ontology_report import render
                if args.concept is not None and (args.operation != "show" or args.format=="json" or not args.concept):
                    raise EvidenceError("--concept requires ontology show with readable output")
                result=handle(w,args,select_run)
                print(json.dumps(result,indent=2) if args.format=="json" else render(result,args))
                return 0
            if cmd=="compare":
                args.b=select_run(w,args,snapshot=True,run_id=args.b)
                print(f"Comparing {args.a} to {args.b} | Run history: {history_command(args)}",file=sys.stderr)
            if cmd=="stage":
                if (args.provider or args.profile or args.show_provider_error) and args.operation!="run":raise EvidenceError("--provider, --profile and --show-provider-error are only for stage run")
                if args.operation=="begin": result=w.begin(args.run,args.name,args.harness,args.model,args.allow_partial)
                elif args.operation=="run":
                    from .api_runner import run_stage
                    if args.harness:raise EvidenceError("API runner records its own harness; omit --harness")
                    generated=run_stage(w,args.run,args.name,args.model,args.allow_partial,max_requests=args.max_requests,max_input_chars=args.max_input_chars,max_output_tokens=args.max_output_tokens,provider_name=args.provider,workers=args.workers,retries=args.retries,profile=args.profile,show_provider_error=args.show_provider_error)
                    result=inspection.inspect_stage(w,args.run,args.name,validating=True)
                    result["api"]=generated["api"]
                    print_pipeline(result,args.name,"run",args.format,w,args.config)
                    return 0 if result["validation"]["complete"] else 2
                else: result=w.commit(args.run,args.name,args.allow_partial)
            elif cmd=="seal":
                result=w.seal(args.run,args.allow_partial)
                from .assessment import baseline,result_paths
                result.update(result_paths(baseline(w,args.run)))
                print("Portable assessment: "+result["assessment"],file=sys.stderr)
            elif cmd=="runs":
                result=w.registry.runs()
                if getattr(args,"stage_filter",None):
                    rows=[]
                    for run in result:
                        stage=w.registry.stage(run["id"],args.stage_filter)
                        if stage:
                            rows.append({"run_id":run["id"],"run_status":run["status"],
                                         "stage":"capabilities" if stage["name"]=="actions" else stage["name"],
                                         "status":stage["status"],"model":stage["model"],"harness":stage["harness"],
                                         "started":stage["started"],"completed":stage["completed"]})
                    result=rows
            elif cmd=="status":
                runs=w.registry.runs()
                selected=w.registry.run(args.run) if args.run else (runs[0] if runs else None)
                result={"system_id":w.config["system_id"],"output":str(w.root),"latest":runs[0] if runs else None,
                        "selected_run":selected,"stages":w.registry.stages(selected["id"]) if selected else [],
                        "summary":"Run status describes the snapshot lifecycle; stage status describes recorded draft or committed coverage, not factual correctness. Unstarted stages are not listed.",
                        "history_command":history_command(args),
                        "status_glossary":{"open":"Run not yet sealed","sealed":"All stages committed as complete",
                                           "provisional":"Sealed with accepted incomplete stages","stale":"Source or configuration changed; start a new run","running":"Draft begun; not committed",
                                           "complete":"Committed and passed stage coverage checks",
                                           "incomplete":"Committed with incomplete coverage"}}
            elif cmd=="run-show":result={"run":w.registry.run(args.run),"stages":w.registry.stages(args.run)}
            elif cmd=="compare":result=compare(w,args.a,args.b)
            elif cmd=="requests":result=w.report(args.run,"json")["evidence_requests"]
            elif cmd=="report":
                result=w.report(args.run,args.format)
                if args.format=="json":printer(result)
                else:print(result,end="")
                return 0
            elif cmd=="gaps":
                _,_,_,f=w.snapshot(args.run)
                from .dispositions import projection
                result=[{**r,**projection(r)} for r in f["findings"] if r["status"] in ("not_found","could_not_be_determined") or r["conflicting"] or r.get("mechanism_state") in ("partial","adverse_behavior","absent_on_inspected_path")]
            elif cmd=="export":
                if args.operation=="direct":
                    if not args.automated_review and (args.provider or args.model):raise EvidenceError("--provider and --model require --automated-review")
                    result=disclosure.export_direct(w,args.run,args.recipient,brief=args.brief,include_locations=args.include_source_locations,evidence_ids=args.include_evidence,output=args.output,output_dir=args.output_dir,automated_review=args.automated_review,provider=args.provider,model=args.model,max_requests=args.max_requests,max_input_chars=args.max_input_chars,max_output_tokens=args.max_output_tokens)
                elif args.operation=="prepare":
                    if args.brief:result=disclosure.prepare_brief(w,args.run,args.recipient,args.include_source_locations)
                    else:
                        if args.include_source_locations:raise EvidenceError("--include-source-locations requires --brief")
                        result=disclosure.prepare(w,args.run,args.recipient,args.include_evidence)
                elif args.operation=="history":result=disclosure.history(w)
                else:result=getattr(disclosure,args.operation)(w,args.package_id)
            elif cmd=="evidence":
                if args.operation=="history":result=w.registry.history(args.id)
                else:
                    _,_,records,_=w.snapshot(args.run)
                    result=records if args.operation=="list" else next((r for r in records if r["id"]==args.id),None)
                    if result is None:raise EvidenceError("Evidence ID not in run")
            else:raise EvidenceError("Unknown command")
            if cmd in ("stage","seal"):
                print_pipeline(result,args.name if cmd=="stage" else cmd,
                               args.operation if cmd=="stage" else "commit",args.format,w,args.config)
            else: print_utility(args,result)
            return 0
    except (EvidenceError,OSError,ValueError,KeyError,TypeError,sqlite3.Error) as exc:
        if args.debug:
            from .security import PATTERNS
            trace="".join(traceback.TracebackException.from_exception(exc,capture_locals=False).format(chain=False))
            for pattern in PATTERNS:trace=pattern.sub("[REDACTED]",trace)
            print(trace,file=sys.stderr,end="")
        else:print(f"risk-evidence: {exc}",file=sys.stderr)
        return 1
