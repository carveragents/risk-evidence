"""Validate insurer questionnaire projections over function-scoped evidence.

This checks data integrity, not whether the harness's semantic interpretation is correct.
"""
from datetime import date
from pathlib import Path
from .contracts import ASSETS, EvidenceError, read_yaml, validate

def catalog():
    return read_yaml(ASSETS / "taxonomy/insurer-signals.yaml")

def signals():
    return {s["id"]: s for group in catalog()["groups"] for s in group["signals"]}

DIRECT = {"implemented", "integrated", "deployed", "operationally_observed"}

def check_date(value, field):
    try:
        date.fromisoformat(value)
        if len(value) != 10: raise ValueError()
    except (TypeError, ValueError):
        raise EvidenceError(f"{field}: expected date YYYY-MM-DD")

def assessed_functions(inventory):
    entities=inventory["entities"]
    legacy={e["id"]:e for e in entities if e["type"]=="ai_function"}
    return legacy or {e["id"]:e for e in entities if e["type"]=="business_function"}

def validate_findings(report, inventory, records, manifest, *, require_complete=True):
    validate("function-findings", report)
    validate("system-inventory", inventory)
    validate("run-manifest", manifest)
    if (report["system_id"], report["run_id"]) != (manifest["system_id"], manifest["run_id"]):
        raise EvidenceError("Findings do not belong to the supplied run and system")
    if report["catalog_version"] != catalog()["version"]:
        raise EvidenceError("Catalog version mismatch")
    entities = {e["id"]: e for e in inventory["entities"]}
    if len(entities) != len(inventory["entities"]):
        raise EvidenceError("Duplicate entity ID")
    functions = assessed_functions(inventory)
    if not functions:
        raise EvidenceError("No assessed functions discovered; record scope limitations before publishing findings")
    evidence = {}
    for record in records:
        validate("evidence", record)
        if record["id"] in evidence: raise EvidenceError("Duplicate evidence ID")
        evidence[record["id"]] = record
    sources = manifest["repositories"] + manifest["additional_evidence"]
    source_map = {s["id"]:s for s in sources}
    if len(source_map) != len(sources): raise EvidenceError("Duplicate run source ID")
    known_signals = signals()
    expected = {(f, s) for f in functions for s in known_signals}
    seen = set()
    for finding in report["findings"]:
        fid, sid = finding["function_id"], finding["signal_id"]
        key = (fid, sid)
        label = f"{fid}/{sid}"
        def require(condition, message):
            if not condition: raise EvidenceError(f"{label}: {message}")
        require(key in expected, "unknown assessment function or signal")
        require(key not in seen, "duplicate finding")
        seen.add(key)
        context, method, test = finding["context"], finding["method"], finding["test"]
        check_date(context["review_date"], label+"/review_date")
        require(method["human_review"] != "not_checked" or
                (method["reviewer"] is None and method["review_date"] is None),
                "unreviewed finding cannot claim a human reviewer")
        if method["human_review"] != "not_checked":
            require(bool(method["reviewer"] and method["review_date"]), "a checked or disputed finding needs reviewer and date")
            check_date(method["review_date"], label+"/human_review_date")
        if test["executed_on"]: check_date(test["executed_on"], label+"/test_execution_date")
        proof_by_role = {}
        for ref in finding["proof"]:
            record = evidence.get(ref["evidence_id"])
            require(record is not None, "unknown proof evidence ID")
            require(fid in record["entity_ids"], "proof is not explicitly linked to this assessment function")
            require(bool(record["sources"]), "proof must have source references")
            for source in record["sources"]:
                origin = source_map.get(source["source_id"])
                require(origin is not None, "proof source is outside run")
                require(source.get("commit") == origin.get("commit"), "proof commit differs from run")
                if "line_start" in source or "line_end" in source:
                    require("line_start" in source and "line_end" in source
                            and source["line_start"] <= source["line_end"], "invalid proof line range")
            cls = set(record["classification"])
            role = ref["role"]
            if role == "direct":
                require(bool(cls & DIRECT) or (sid.startswith("Q10.") and bool(cls & {"test_defined", "test_observed"})),
                        "direct proof requires implementation, integration, deployment or operational evidence (or test evidence for testing signals)")
            elif role == "test_execution":
                require("test_observed" in cls and any(s["source_type"] in ("test_report","runtime","document") for s in record["sources"]),
                        "test definition alone does not establish execution")
            elif role == "company_statement":
                require(bool(cls & {"documented","company_stated"}), "company statement requires documentary evidence")
            elif role == "deployment":
                require(bool(cls & {"deployed","operationally_observed","company_stated","documented"}), "deployment proof needs deployment or statement evidence")
            proof_by_role.setdefault(role, []).append(record)
        context_ids=set()
        for scope in context["scope"]:
            source_id=scope["source_id"]
            require(source_id in source_map, "unknown inspected source")
            require(source_id not in context_ids, "duplicate scope source")
            context_ids.add(source_id)
            require(scope["commit"] == source_map[source_id].get("commit"), "scope commit differs from run")
            require(bool(scope["locations"]), "scope needs inspected files or locations")
            alignment=scope["production_alignment"]
            if alignment in ("confirmed_match","confirmed_different","company_stated_match"):
                require(bool(scope["production_evidence_ids"]), "production alignment requires proof")
                for eid in scope["production_evidence_ids"]:
                    require(any(r["id"]==eid for r in proof_by_role.get("deployment",[])),
                            "production alignment must cite linked deployment evidence")
                    record=evidence[eid]
                    if alignment.startswith("confirmed"):
                        require(bool({"deployed","operationally_observed"} & set(record["classification"])),
                                "company statements do not confirm production alignment")
            else:
                require(not scope["production_evidence_ids"], "unexpected production evidence for unknown/not applicable alignment")
        require(all(s["source_id"] in context_ids for ref in finding["proof"]
                    for s in evidence[ref["evidence_id"]]["sources"]), "proof source omitted from context")
        status=finding["status"]
        direct=bool(proof_by_role.get("direct"))
        tested=bool(proof_by_role.get("test_execution"))
        if tested:
            require(test["result"] != "not_observed", "observed execution needs an explicit result or unknown")
        else:
            require(test["result"] == "not_observed" and test["executed_on"] is None
                    and test["tested_version"] is None and test["same_version"] == "not_applicable",
                    "test result or execution context requires test execution proof")
        if finding["applicability"] == "not_applicable":
            require(status is None and direct, "not applicable needs explicit scope evidence (not just a statement) and no status")
            require(not finding["conflicting"], "conflicting evidence cannot establish non-applicability")
        else:
            require(status is not None, "status required for applicable or uncertain signal")
            if status == "found_and_tested":
                require(direct and tested, "found and tested requires direct evidence and observed test execution")
                require(test["same_version"] == "yes" and bool(test["tested_version"] and test["executed_on"]),
                        "test must identify and match the assessed version, with date")
                require(test["result"] in ("passed","failed","mixed"), "test outcome must be known")
            elif status == "found_but_not_tested":
                require(direct, "found requires direct evidence")
                require(not (tested and test["same_version"]=="yes" and test["result"] in ("passed","failed","mixed")
                             and test["tested_version"] and test["executed_on"]), "matching observed test should be classified found and tested")
            elif status == "stated_by_company_only":
                require(bool(proof_by_role.get("company_statement")) and not direct and not tested
                        and all(not (set(r["classification"]) & DIRECT) for r in proof_by_role["company_statement"]),
                        "company-only status requires statement without direct or test execution proof")
            elif status == "not_found":
                require(context["scope_complete"] and bool(context["scope"]), "not found requires adequate inspected scope")
                require(not (direct or tested or proof_by_role.get("company_statement")), "existing relevant proof rules out not found")
                require(finding["applicability"]=="applicable", "uncertain applicability must be could not be determined")
            elif status == "could_not_be_determined":
                require(bool(context["limitations"] or context["out_of_scope"]), "uncertain finding requires a limitation")
        require(finding["conflicting"] == bool(proof_by_role.get("contradiction")),
                "conflict flag and contradiction proof must agree")
    missing=expected-seen
    if missing and require_complete:
        sample=", ".join(f"{f}/{s}" for f,s in sorted(missing)[:5])
        raise EvidenceError(f"{len(missing)} missing function/signal findings: {sample}")
    return report

def _cell(value):
    # Internal Markdown (plain text values, no unescaped table delimiters).
    return str(value).replace("\\","\\\\").replace("|","\\|").replace("\n"," ").replace("\r"," ").replace("<","&lt;").replace(">","&gt;")

def machine_report(report, inventory, records, manifest):
    """Internal report bundle; canonical findings and their linked proof.

    Include run context but not the local storage paths or complete system
    configuration. This is not a disclosure package or a new evidence schema.
    """
    context = {key: manifest.get(key) for key in
               ("system_id","run_id","state","tool_version","skill_version","taxonomy_version",
                "started_at","completed_at","harness","model","limitations")}
    for kind in ("repositories","additional_evidence"):
        context[kind] = [{k:s.get(k) for k in ("id","commit","branch","url") if k in s}
                         for s in manifest.get(kind,[])]
    for key in ("selected_functions","out_of_scope"):
        if key in manifest.get("scope",{}):
            context[key] = manifest["scope"][key]
    return {"schema_version":"1.0","report_kind":"internal_evidence_report",
            "disclosure_approved":False,"context":context,
            "system_inventory":inventory,"function_findings":report,"evidence":records}


def markdown_report(report, inventory, records, *, snapshot_context=None):
    functions=assessed_functions(inventory)
    evidence={r["id"]:r for r in records}
    idx={(f["function_id"],f["signal_id"]):f for f in report["findings"]}
    lines=["# Function-level insurer evidence review (internal only)",
           "",f"System: {_cell(report['system_id'])} · Run: {_cell(report['run_id'])}",
           "", "Statuses describe evidence, not risk, compliance, control effectiveness or production activation.",
           "This report contains INTERNAL source references; it is not an approved disclosure package.",""]
    if snapshot_context:
        lines += [f"Snapshot: {_cell(snapshot_context['status'])} · Started: {_cell(snapshot_context['started'])} · Sealed: {_cell(snapshot_context['sealed'])}",
                  "A provisional snapshot has accepted coverage gaps; neither snapshot state establishes factual accuracy or production effectiveness.", ""]
    for fid, entity in sorted(functions.items()):
        lines += [f"## {_cell(entity['name'])} ({_cell(fid)})",""]
        for group in catalog()["groups"]:
            refs=", ".join(group["insurer_reference_codes"]) or "None supplied"
            lines += [f"### {group['id']} — {group['name']}", f"Insurer references: {refs}", "",
                      "| Signal | Status | Finding and context |", "|---|---|---|"]
            for signal in group["signals"]:
                f=idx[fid,signal["id"]]; test=f["test"]; ctx=f["context"]; method=f["method"]
                status=(f["status"] or "not applicable").replace("_"," ")
                if f["conflicting"]: status+="; conflicting evidence"
                proof=[]
                for ref in f["proof"]:
                    row=evidence[ref["evidence_id"]]
                    for src in row["sources"]:
                        loc=f"{src['source_id']}:{src['path']}"
                        if "line_start" in src: loc+=f":{src['line_start']}-{src['line_end']}"
                        elif "page" in src: loc+=f" p.{src['page']}"
                        elif "section" in src: loc+=f" §{src['section']}"
                        proof.append(f"{row['id']} ({ref['role']}; {loc}; {src.get('commit') or 'no Git commit'}; SHA256 {src['content_hash']})")
                scope="; ".join(f"{s['source_id']}@{s['commit'] or 'no commit'}: {', '.join(s['locations'])} (production: {s['production_alignment']})" for s in ctx["scope"])
                details=[f["finding"],f"Mechanism: {f.get('mechanism_state','not recorded')}; inspection: {f.get('inspection_state','not recorded')}",f"Proof: {'; '.join(proof) or 'none'}",
                         f"Scope: {scope or 'none'}; complete: {ctx['scope_complete']}",
                         f"Review date: {ctx['review_date']}",
                         f"Method: {method['found_by']} ({method['tool_or_person']}); human review: {method['human_review']} ({method['reviewer'] or 'none'}, {method['review_date'] or 'no date'})",
                         f"Test: {test['result']}; version: {test['tested_version'] or 'unknown'}; date: {test['executed_on'] or 'unknown'}; same version: {test['same_version']}; {test['notes']}",
                         f"Out of scope: {'; '.join(ctx['out_of_scope']) or 'none recorded'}",
                         f"Limitations: {'; '.join(ctx['limitations']) or 'none recorded'}"]
                lines.append("| "+" | ".join(_cell(v) for v in (signal["question"],status,"; ".join(details)))+" |")
            lines.append("")
    return "\n".join(lines)+"\n"
