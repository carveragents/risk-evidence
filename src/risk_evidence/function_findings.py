"""Validate insurer questionnaire projections over function-scoped evidence.

This checks data integrity, not whether the harness's semantic interpretation is correct.
"""
from datetime import date
from pathlib import Path
from .contracts import ASSETS, EvidenceError, read_yaml, validate

def catalog(version=None):
    """Versioned catalog; historical reports retain their original matrix."""
    files={"insurer-v1.0":"insurer-signals-v1.0.yaml","insurer-v1.1":"insurer-signals.yaml"}
    if version is None:version="insurer-v1.1"
    if version not in files:raise EvidenceError("Unsupported insurer catalog version")
    doc=read_yaml(ASSETS / "taxonomy" / files[version])
    if doc["version"]!=version:raise EvidenceError("Insurer catalog version mismatch")
    return doc

def signals(version=None):
    return {s["id"]: s for group in catalog(version)["groups"] for s in group["signals"]}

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
    version=report["catalog_version"]
    catalog(version)
    pinned=manifest.get("scope",{}).get("catalog_version")
    if pinned is not None and version!=pinned:raise EvidenceError("Catalog version mismatch")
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
    known_signals = signals(version)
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
        if finding.get("collection_issue"):
            require(status=="could_not_be_determined" and finding.get("inspection_state")=="not_inspected" and not finding["proof"] and finding.get("mechanism_state")=="unknown", "collection failures must remain unaccepted, without proof or control claims")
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
    if report.get("analysis_mode")=="flow_first":
        require_flow = all(f["status"]=="could_not_be_determined" and f["applicability"]=="unknown" and f.get("inspection_state")=="not_inspected" for f in report["findings"])
        if not require_flow or not report.get("flow_limitations"):raise EvidenceError("Flow-first relevance links are not independently assessed clauses")
    if missing and require_complete and report.get("analysis_mode")!="flow_first":
        sample=", ".join(f"{f}/{s}" for f,s in sorted(missing)[:5])
        raise EvidenceError(f"{len(missing)} missing function/signal findings: {sample}")
    return report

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
    from .dispositions import projection, summary
    from collections import Counter
    from .evidence_requests import requests
    return {"schema_version":"1.0","report_kind":"internal_evidence_report","analysis_mode":report.get("analysis_mode","exhaustive"),
            "disposition_summary":summary(report["findings"]),
            "finding_dispositions":[projection(f) for f in report["findings"]],
            "evidence_requests":requests(report["findings"]),
            "collection_summary":dict(Counter(projection(f)["collection_state"] for f in report["findings"])),
            "control_state_summary":dict(Counter(projection(f)["control_state"] for f in report["findings"])) ,
            "disclosure_approved":False,"context":context,
            "system_inventory":inventory,"function_findings":report,"evidence":records}


def markdown_report(report, inventory, records, *, snapshot_context=None, repositories=(), title=True):
    """Render a readable internal review without duplicating provenance in table cells."""
    from .findings_markdown import render
    return render(report, inventory, records, snapshot_context=snapshot_context,
                  repositories=repositories, title=title)
