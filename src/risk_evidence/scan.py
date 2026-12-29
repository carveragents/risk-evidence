"""Unattended API scan: validate, commit, seal and publish a portable baseline."""
import sys
from types import SimpleNamespace
from .ontology import ensure_scan_input
from .api_runner import run_stage, RequestBudget
from .api_diagnostics import RequestLog
from .assessment import baseline, result_paths
from .contracts import EvidenceError, read_json, dump_artifact as dump
from .index_stage import build_index
from .workflow import Workflow, require
from .stage_coverage import committed_gaps, stage_name


def _print_stage(name, status, gaps, *, reused=False):
    print(f"{stage_name(name)}: "+(f"already committed ({status})" if reused else status),file=sys.stderr,flush=True)
    if status=="incomplete":
        for gap in gaps:
            print("  - "+gap["message"],file=sys.stderr,flush=True)


def _pipeline(w, rid, *, model, provider, allow_partial, max_requests,
              max_input_chars, max_output_tokens, workers, retries, profile="exhaustive",show_provider_error=False):
    w.current(rid)
    require(w.protocol(rid) == "2.0", "Scan requires a protocol-2 index")
    index_stage=w.get_stage(rid, "index", allow_partial)
    if index_stage["status"]=="incomplete":
        _print_stage("index","incomplete",committed_gaps(w,rid,"index",index_stage),reused=True)
    budget=RequestBudget(max_requests,max_input_chars) if profile=="light" else None
    for stage in w.pipeline_stages(rid)[1:]:
        name = "capabilities" if stage == "actions" else stage
        prior = w.registry.stage(rid, stage)
        if prior and prior["status"] in ("complete", "incomplete"):
            w.get_stage(rid, stage, allow_partial)
            _print_stage(stage,prior["status"],committed_gaps(w,rid,stage,prior),reused=True)
            continue
        if prior and not (prior["harness"] or "").startswith("api:"):
            raise EvidenceError(f"{name}: existing manual draft; inspect and commit manually before resuming scan")
        if prior and (w.draft_dir(rid,stage)/"api-run.json").is_file():
            print(f"{name}: validating and committing previously generated API draft",file=sys.stderr)
            result=w.commit(rid,stage,allow_partial)
            _print_stage(stage,result["status"],result.get("coverage_gaps",[]))
            continue
        if stage=="discover" and not prior:
            print("ontology: checking system vocabulary", file=sys.stderr)
            options=SimpleNamespace(file=None,provider=provider,model=model,max_requests=max_requests,
                                    max_input_chars=max_input_chars,max_output_tokens=max_output_tokens)
            log=RequestLog(w.root/"runs"/rid/"ontology-execution.jsonl")
            version,state,action=ensure_scan_input(w,rid,options,budget=budget,retries=retries,
                                                  request_log=log,show_provider_error=show_provider_error)
            log.record("ontology_selected",ontology_version=version,status=state,selection=action)
            print(f"ontology: {action} v{version} ({state})",file=sys.stderr)
        print(f"{name}: generating API draft", file=sys.stderr)
        run_stage(w, rid, stage, model=model, provider_name=provider, allow_partial=allow_partial,
                  max_requests=max_requests, max_input_chars=max_input_chars,
                  max_output_tokens=max_output_tokens, workers=workers, retries=retries,
                  show_provider_error=show_provider_error,
                  **({"profile":profile,"shared_budget":budget} if profile=="light" else {}))
        result = w.commit(rid, stage, allow_partial)
        _print_stage(stage,result["status"],result.get("coverage_gaps",[]))
    return w.seal(rid, allow_partial)


def scan(config_path, *, run_id=None, model=None, provider=None, allow_partial=False,
         max_requests=100, max_input_chars=8_000_000, max_output_tokens=16000, workers=4, retries=2, profile=None,show_provider_error=False):
    """Create a new indexed run, or resume the exact run without mixing snapshots."""
    require(all(type(n) is int and n > 0 for n in (max_requests,max_input_chars,max_output_tokens)),
            "API budgets must be positive")
    require(type(workers) is int and 1<=workers<=8,"Evidence workers must be between 1 and 8")
    require(type(retries) is int and 0<=retries<=5,"API retries must be between 0 and 5")
    require(profile in (None,"light","exhaustive"),"Unknown scan profile")
    # New scans default to a materiality-first draft. Existing untagged runs
    # retain their historical exhaustive semantics unless explicitly selected.
    if not run_id and profile is None:profile="light"
    if not run_id and profile=="light":
        require(allow_partial,"Light profile is deliberately provisional; use --allow-partial")
    rid = run_id or build_index(config_path)["run_id"]
    print(f"Scan run: {rid}; API drafts are automatically accepted after structural validation, not human review.", file=sys.stderr)
    with Workflow(config_path) as w:
        run = w.registry.run(rid)
        if run["status"] in ("sealed", "provisional"):
            # Publication can be retried after a seal succeeds or the scanner is
            # interrupted. No API calls, stage re-commit or source mutation.
            sealed = {"run_id": rid, "status": run["status"], "snapshot": str(w.root/"runs"/rid/"snapshot")}
        else:
            directory = w.root/"runs"/rid
            require(directory.is_dir() and not directory.is_symlink() and directory.resolve().is_relative_to(w.root.resolve()), "Unsafe run directory")
            plan=directory/"scan-plan.json"
            if plan.exists() or plan.is_symlink():
                require(plan.is_file() and not plan.is_symlink(),"Unsafe scan plan")
                saved=read_json(plan)
                require(saved["run_id"]==rid and saved["profile"] in ("light","exhaustive"),"Invalid scan profile binding")
                require(profile is None or profile==saved["profile"],"Cannot change scan profile while resuming; create a new run")
                profile=saved["profile"]
            else:
                profile=profile or "exhaustive"
                if profile=="light":
                    require(not w.registry.stage(rid,"evidence"),"Cannot change an existing evidence stage to light; create a new run")
                dump(plan,{"schema_version":"1.0","run_id":rid,"profile":profile})
            if profile=="light":
                require(allow_partial,"Light profile is deliberately provisional; use --allow-partial")
                print("Light profile: shared API budget across remaining stages; scenario-first risk analysis.",file=sys.stderr)
            journal = RequestLog(directory/"scan-execution.jsonl")
            journal.record("scan_started")
            try:
                sealed = _pipeline(w, rid, model=model, provider=provider, allow_partial=allow_partial,
                                   max_requests=max_requests, max_input_chars=max_input_chars, max_output_tokens=max_output_tokens,
                                   workers=workers, retries=retries, profile=profile,show_provider_error=show_provider_error)
            except (Exception, KeyboardInterrupt) as exc:
                journal.record("scan_failed", error_kind=type(exc).__name__)
                raise
            journal.record("scan_finished", status=sealed["status"])
        target = baseline(w, rid)
        # New scans publish only the canonical assessment and its projections.
        # Legacy matrix reports remain available on demand via findings report.
        paths = result_paths(target)
        return {**sealed, **paths, "markdown_report": paths["assessment_report"],
                "json_report": paths["assessment_json"], "brief_report": paths["assessment_brief"],
                "disclosure_approved": False, "human_review": "not_checked"}
