"""Portable execution accounting over metadata-only scan and stage logs."""
from collections import Counter
from datetime import datetime
from .contracts import jsonl, validate, read_json
from .assessment_scope import VERSION
from .security import reject_secrets

def _events(w, rid):
    """Portable metadata only; never copy provider bodies or prompts."""
    events = []
    stage_fields = ("name", "status", "started", "completed", "harness", "model")
    def include_requests(path, name):
        if path.is_file() and not path.is_symlink() and path.resolve().is_relative_to(w.root.resolve()):
            for row in jsonl(path):
                keys = ("invocation","request","attempt","input_bytes","max_output_tokens","duration_ms",
                        "http_status","error_kind","retryable","next_attempt","delay_seconds","status",
                        "incomplete_reason","error_code","usage","provider_error_code","provider_error_type",
                        "provider_error_param","provider_request_id","ontology_version","selection")
                events.append({"timestamp": row["timestamp"], "stage": name, "event": row["event"],
                               "metadata": {k: row[k] for k in keys if k in row}})

    include_requests(w.root/"runs"/rid/"ontology-execution.jsonl", "ontology")
    for stage in w.registry.stages(rid):
        info = {k: stage.get(k) for k in stage_fields}
        events.append({"timestamp": stage["started"], "stage": stage["name"], "event": "stage_started",
                       "metadata": {"harness": info["harness"], "model": info["model"]}})
        # API log contains metadata-only records; copy only understood fields.
        path = w.draft_dir(rid, stage["name"]) / "api-requests.jsonl"
        include_requests(path, stage["name"])
        if stage["completed"]:
            metadata = {"status": info["status"]}
            api_ref = stage["artifacts"].get("api-run.json")
            if api_ref:
                audit = read_json(w.artifact(api_ref))
                metadata.update({k:audit[k] for k in ("provider","requested_model","actual_models","actual_upstream_providers","prompt_version","requests","usage") if k in audit})
            events.append({"timestamp": stage["completed"], "stage": stage["name"], "event": "stage_finished",
                           "metadata": metadata})
    # Scan wrapper records invocation outcome even on failure.
    path = w.root/"runs"/rid/"scan-execution.jsonl"
    if path.is_file() and not path.is_symlink() and path.resolve().is_relative_to(w.root.resolve()):
        for row in jsonl(path):
            events.append({"timestamp": row["timestamp"], "stage": "scan", "event": row["event"],
                           "metadata": {k: row[k] for k in ("invocation","error_kind","status") if k in row}})
    events.sort(key=lambda v: v["timestamp"])
    for num, event in enumerate(events, 1):
        event.update(schema_version=VERSION, system_id=w.config["system_id"], run_id=rid, sequence=num)
        validate("assessment-execution-event", event)
    reject_secrets(events)
    return events


def _execution(events):
    count = Counter(e["event"] for e in events)
    started = {(e["stage"], e["metadata"].get("invocation"), e["metadata"].get("request"), e["metadata"].get("attempt"))
               for e in events if e["event"] == "request_started"}
    ended = {(e["stage"], e["metadata"].get("invocation"), e["metadata"].get("request"), e["metadata"].get("attempt"))
             for e in events if e["event"] in ("response_received", "request_error")}
    usage = Counter()
    for e in events:
        if e["event"] == "response_received":
            usage.update(e["metadata"].get("usage", {}))
    finished = [e for e in events if e["event"]=="stage_finished"]
    stage_usage = {e["stage"]:{k:e["metadata"][k] for k in ("provider","requested_model","actual_models","actual_upstream_providers","prompt_version","requests","usage") if k in e["metadata"]} for e in finished if "provider" in e["metadata"]}
    starts = [e for e in events if e["event"]=="request_started"]
    durations = [e["metadata"]["duration_ms"] for e in events if e["event"] in ("request_error","response_received") and "duration_ms" in e["metadata"]]
    elapsed = None
    if events:
        first,last=(datetime.fromisoformat(events[i]["timestamp"].replace("Z","+00:00")) for i in (0,-1))
        elapsed = int((last-first).total_seconds()*1000)
    return {"event_counts": dict(count), "input_bytes_attempted": sum(e["metadata"].get("input_bytes", 0) for e in starts) if starts else None,
            "reported_token_usage": dict(usage), "unmatched_request_starts": len(started-ended),
            "committed_stage_api_metadata":stage_usage, "record_span_ms":elapsed,
            "summed_provider_attempt_ms":sum(durations) if durations else None,
            "limitations": ["Harness or historical work may have no per-request provider telemetry. Missing usage is unknown, not zero; token totals include only reported responses. Committed stage usage is separate and can overlap the request-log totals; do not add them. Record span includes idle and refinement time; summed provider attempt duration is not wall-clock time."]}


