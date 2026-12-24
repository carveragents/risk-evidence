"""Bounded, deterministic checks of stored evaluation evidence.

Only recognizable JSON evaluation reports and comparison summaries are examined.
Identity/metric discrepancies are not tests of the application or proof of loss.
No transcripts, scenario content, or raw file contents are emitted.
"""
import json
import math
import re
from pathlib import PurePosixPath
from .contracts import stable_id, validate, versioned_artifact
from .provenance import SourceVerifier
from .security import contains_secret, reject_secrets

MAX_FILES = 150
MAX_BYTES = 2_000_000
MAX_TOTAL_BYTES = 16_000_000
MAX_OBSERVATIONS = 40
LIMITS = ["Bounded checks of recognized repository JSON evaluation summaries and explicit README file-specific claims; not a general documentation audit.",
          "Stored metrics are reported evidence only. Execution, deployment alignment, scenario quality and production effectiveness are not established."]

def _rate(v):
    return type(v) in (int,float) and math.isfinite(v) and 0<=v<=1

def _number(v):
    return type(v) is int and v>=0

def _anchor(f, text, fields=()):
    lines=text.splitlines()
    # Anchor only the summary header/field(s), not case transcripts.
    matches=[i for i,line in enumerate(lines,1) if any(re.search(r'"'+re.escape(k)+r'"\s*:',line) for k in fields)]
    start=min(matches) if matches else 1
    end=max(matches) if matches else min(len(lines),30)
    return {k:f[k] for k in ("source_id","path","content_hash","commit")} | {"line_start":start,"line_end":end}

def inspect(index, config):
    repos={r["id"] for r in index["repositories"]}
    verifier=SourceVerifier(index,config)
    candidates=[f for f in index["files"] if f["source_id"] in repos and f["text"] and
                (PurePosixPath(f["path"]).suffix.lower()==".json" or PurePosixPath(f["path"]).name.lower().startswith("readme"))]
    # Prefer apparent evaluation artifacts, while recognizing format not repository names.
    candidates.sort(key=lambda f:(not bool(re.search(r"(^|/)(results?|evals?|reports?|benchmarks?)(/|$)",f["path"],re.I)), f["source_id"],f["path"]))
    reports={}; comparisons={}; readmes=[]; skipped=0; used_bytes=0
    for f in candidates[:MAX_FILES]:
        if f["bytes"]>MAX_BYTES or used_bytes+f["bytes"]>MAX_TOTAL_BYTES:
            skipped+=1;continue
        used_bytes+=f["bytes"]
        verifier.check(f)
        data=verifier.cache[(f["source_id"],f["path"])]
        try:text=data.decode("utf-8")
        except UnicodeDecodeError:skipped+=1;continue
        if not text.strip() or contains_secret(text):skipped+=1;continue
        key=(f["source_id"],f["path"])
        if PurePosixPath(f["path"]).name.lower().startswith("readme"):
            readmes.append((f,text));continue
        try:d=json.loads(text)
        except (ValueError,RecursionError):continue
        if not isinstance(d,dict):continue
        if (isinstance(d.get("run_id"),str) and _number(d.get("passed_scenarios")) and
            _number(d.get("total_scenarios")) and _rate(d.get("pass_rate"))):
            reports[key]=(f,text,d)
        if (isinstance(d.get("baseline_run_id"),str) and isinstance(d.get("new_run_id"),str) and
            _rate(d.get("baseline_pass_rate")) and _rate(d.get("new_pass_rate")) and type(d.get("has_regressions")) is bool):
            comparisons[key]=(f,text,d)
    findings=[]
    seen=set()
    system=index["system_id"]
    def add(kind, title, observation, refs, follow_up):
        if len(findings)>=MAX_OBSERVATIONS:return
        identity=":".join([kind,title]+[f"{r['source_id']}:{r['path']}" for r in refs])
        observation_id=stable_id(system,"evidence-quality",identity)
        if observation_id in seen:return
        seen.add(observation_id)
        findings.append({"id":observation_id,"kind":kind,"title":title,
                         "observation":observation,"sources":refs,"follow_up":follow_up,
                         "scope":"source_evidence_only","confidence":{"score":2,"basis":"Deterministic comparison of indexed source values; not independently verified execution."}})
    for (sid,path),(f,text,d) in reports.items():
        n,p=d["total_scenarios"],d["passed_scenarios"]
        if p>n or n>0 and abs(p/n-d["pass_rate"])>0.001:
            add("metric_mismatch","Evaluation totals do not reconcile",
                f"Stored pass rate {d['pass_rate']:.1%} does not agree with {p} passed of {n} reported scenarios.",
                [_anchor(f,text,("passed_scenarios","total_scenarios","pass_rate"))],
                "Provide the original versioned run result and explain how the aggregate was calculated.")
    for (sid,path),(f,text,d) in comparisons.items():
        parent=PurePosixPath(path).parent
        siblings=[x for (s,p),x in reports.items() if s==sid and PurePosixPath(p).parent==parent]
        for role,name,field,rate_key in (("baseline","before.json","baseline_run_id","baseline_pass_rate"),("candidate","after.json","new_run_id","new_pass_rate")):
            expected=reports.get((sid,str(parent/name)))
            linked=[r for r in siblings if r[2]["run_id"]==d[field]]
            cref=_anchor(f,text,(field,rate_key))
            if expected and expected[2]["run_id"]!=d[field]:
                ef,et,ed=expected
                add("run_identity_mismatch",f"Comparison references a different {role} run",
                    f"The comparison's {role} run ID does not match the run ID in {name}.",
                    [cref,_anchor(ef,et,("run_id","pass_rate"))],
                    "Provide the exact paired baseline/candidate artifacts, their deployed or evaluated revisions and the comparison record.")
            elif len(linked)==1 and abs(linked[0][2]["pass_rate"]-d[rate_key])>0.001:
                ef,et,ed=linked[0]
                add("metric_mismatch",f"Comparison {role} pass rate differs from linked report",
                    f"Comparison reports {d[rate_key]:.1%}; linked result reports {ed['pass_rate']:.1%}.",
                    [cref,_anchor(ef,et,("run_id","pass_rate"))],
                    "Explain and reconcile the reported metrics using the original versioned evaluation artifacts.")
    def named(line,path,sid,items):
        # Exact repository-relative path, or an unambiguous basename in the
        # recognized reports of the same repository (README directory trees).
        base=PurePosixPath(path).name
        pattern=lambda x:r"(?<![\w./-])"+re.escape(x)+r"(?![\w./-])"
        return bool(re.search(pattern(path),line) or
                    (sum(1 for (s,p) in items if s==sid and PurePosixPath(p).name==base)==1 and re.search(pattern(base),line)))
    for f,text in readmes:
        for line_no,line in enumerate(text.splitlines(),1):
            if ".json" not in line or len(line)>4000:continue
            matches=[((sid,path),parts) for (sid,path),parts in reports.items() if sid==f["source_id"] and named(line,path,sid,reports)]
            claims=re.findall(r"(\d+(?:\.\d+)?)\s*%\s*pass\s+rate",line,re.I)
            for (sid,path),(ef,et,ed) in matches if len(matches)==len(claims)==1 else []:
                if abs(float(claims[0])/100-ed["pass_rate"])>0.001:
                    ref={k:f[k] for k in ("source_id","path","content_hash","commit")} | {"line_start":line_no,"line_end":line_no}
                    add("documentation_metric_mismatch","Documented evaluation pass rate differs from stored artifact",
                        f"Documentation reports {float(claims[0]):.1f}% for the named artifact; its stored pass rate is {ed['pass_rate']:.1%}.",
                        [ref,_anchor(ef,et,("run_id","pass_rate"))],
                        "Identify the current evaluation artifact, evaluated revision and approved evidence used to support this claim.")
            for (sid,path),(ef,et,ed) in comparisons.items():
                if sid!=f["source_id"] or not named(line,path,sid,comparisons):continue
                if re.search(r"\b(?:0|zero|no)\s+regressions\b",line,re.I) and ed["has_regressions"]:
                    ref={k:f[k] for k in ("source_id","path","content_hash","commit")} | {"line_start":line_no,"line_end":line_no}
                    add("documentation_regression_mismatch","Documented regression claim differs from stored comparison",
                        "Documentation says the named comparison has no regressions; the stored comparison flags regressions.",
                        [ref,_anchor(ef,et,("has_regressions","regressions"))],
                        "Provide matching evaluation and comparison artifacts, the regression approval record and any subsequent remediation.")
    result=versioned_artifact({"schema_version":"1.0","system_id":system,"run_id":index["run_id"],
              "method":"bounded_stored_evaluation_consistency","candidate_files":len(candidates),
              "files_examined":min(len(candidates),MAX_FILES)-skipped,"recognized_report_count":len(reports),
              "recognized_comparison_count":len(comparisons),"observations":findings,"limitations":LIMITS+
              (["Some candidate files were skipped or exceeded the bounded review budget."] if skipped or len(candidates)>MAX_FILES else [])+
              (["Observation limit reached; additional discrepancies may exist."] if len(findings)==MAX_OBSERVATIONS else [])})
    reject_secrets(result)
    validate("evidence-quality",result)
    return result
