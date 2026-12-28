"""Private-by-default local disclosure. Approval is a local operator attestation, not authentication."""
from pathlib import Path
from uuid import uuid4
import sys
import zipfile
from .contracts import EvidenceError,canonical,digest,dump_artifact as dump,read_json,versioned_artifact,validate,schema
from .security import reject_secrets
from .workflow import now

def require(c,msg):
    if not c: raise EvidenceError(msg)

def packet_dir(w,pid):
    require(pid.startswith("pkg-") and len(pid)==36 and all(c in "0123456789abcdef" for c in pid[4:]),"Invalid package ID")
    p=w.root/"disclosures"/pid
    require(p.resolve().is_relative_to(w.root.resolve()) and not p.is_symlink(),"Unsafe disclosure path")
    return p

def prepare(w,rid,recipient,evidence_ids):
    manifest,inventory,records,findings=w.snapshot(rid)
    require(bool(recipient.strip()),"Recipient required")
    require(bool(evidence_ids),"Explicitly select evidence IDs; default disclosure is private")
    selected=set(evidence_ids)
    by_id={e["id"]:e for e in records}
    require(selected<=set(by_id),"Unknown evidence ID")
    # Summary only, no source paths, excerpts, prompts or artifacts. Free text can
    # still contain sensitive information; the exact ZIP must be reviewed.
    summaries=[{k:by_id[eid][k] for k in ("id","revision","category","type","description","claim","classification","limitations","questions","entity_ids")}
               for eid in sorted(selected)]
    payload={"schema_version":"1.0","recipient":recipient,"run_id":rid,"system_id":manifest["system_id"],
             "snapshot_status":manifest["scope"]["snapshot_status"],"level":"summary",
             "limitations":["Selected evidence only; omitted items are private. No inference of completeness, effectiveness or production activation.",
                            "No source excerpts or artifacts included. Human review required."],"evidence":summaries}
    payload=versioned_artifact(payload)
    reject_secrets(payload)
    pid="pkg-"+uuid4().hex
    directory=packet_dir(w,pid);directory.mkdir(parents=True,mode=0o700,exist_ok=False)
    package=directory/"draft.zip"
    with zipfile.ZipFile(package,"w",compression=zipfile.ZIP_DEFLATED) as z:
        z.writestr("evidence-summary.json",canonical(payload)+b"\n")
    sha=digest(package.read_bytes())
    dump(directory/"draft-manifest.json",{"package_id":pid,"run_id":rid,"recipient":recipient,
         "sha256":sha,"created_at":now(),"level":"summary"})
    return {"package_id":pid,"status":"pending_approval","draft":str(package),"sha256":sha}

def brief_package_files(doc,events,recipient,include_locations,pid,created,*,portable=False,review=None):
    """Build the exact package members from an already verified assessment."""
    from .underwriting import project,render
    from .information_request import document,render as render_request
    require(bool(recipient.strip()),"Recipient required")
    payload=project(doc,recipient=recipient,include_locations=include_locations)
    md=render(payload,portable=portable)
    if review is not None and review.get('schema_version')=='1.1':
        from .automated_review import brief_notice
        md=brief_notice(md,review,payload)
    request=document(payload)
    request_md=render_request(request)
    reject_secrets([md,request_md])
    files={"brief.md":md.encode("utf-8"),
           "assessment.json":canonical(payload)+b"\n",
           "underwriting-brief.schema.json":canonical(schema("underwriting-brief" if payload["schema_version"]=="1.4" else "underwriting-brief-v1.3"))+b"\n",
           "information-request.md":request_md.encode("utf-8"),
           "information-request.json":canonical(request)+b"\n",
           "information-request.schema.json":canonical(schema("information-request"))+b"\n"}
    if portable:
        from .insurer_package import package_metadata,extend_package
        files=extend_package(files,package_metadata(payload,doc,events,pid,created),review=review)
    return files


def prepare_brief(w,rid,recipient,include_locations=False, *, portable=False, automated_review=False, provider=None, model=None, max_requests=30, max_input_chars=6000000, max_output_tokens=12000):
    """Select material summary items for review; no transmission or approval."""
    from . import assessment
    require(bool(recipient.strip()),"Recipient required")
    # Reuse existing canonical assessment. No model calls.
    assessment.baseline(w,rid)
    _,doc,events,_=assessment.select(w,rid)
    pid="pkg-"+uuid4().hex
    created=now()
    review_data=None
    if automated_review:
        require(portable, "Automated review requires a portable direct export")
        from .underwriting import project
        from .automated_review import run
        payload=project(doc,recipient=recipient,include_locations=include_locations)
        evidence_links={}
        for entry in doc['evidence']:
            if entry.get('scope')!='codebase': continue
            record=entry['record']
            for claim_id in record.get('entity_ids',[]):
                evidence_links.setdefault(claim_id,set()).add(entry['id'])
        for risk in payload['risks']:
            for proof in risk.get('proof',[]):
                evidence_links.setdefault(risk['id'],set()).add(proof['evidence_id'])
        review_data=run(w,rid,payload,evidence_links=evidence_links,provider_name=provider,model=model,max_requests=max_requests,max_input_chars=max_input_chars,max_output_tokens=max_output_tokens)
    files=brief_package_files(doc,events,recipient,include_locations,pid,created,portable=portable,review=review_data)
    directory=packet_dir(w,pid);directory.mkdir(parents=True,mode=0o700,exist_ok=False)
    package=directory/"draft.zip"
    with zipfile.ZipFile(package,"w",compression=zipfile.ZIP_DEFLATED) as z:
        for name,content in files.items():z.writestr(name,content)
    sha=digest(package.read_bytes())
    dump(directory/"draft-manifest.json",{"package_id":pid,"run_id":rid,"recipient":recipient,
         "sha256":sha,"created_at":created,"level":"underwriting_brief"})
    return {"package_id":pid,"status":"pending_approval","draft":str(package),"sha256":sha,
            "contents":list(files),"source_locations_included":include_locations}

def review(w,pid):
    directory=packet_dir(w,pid); meta=read_json(directory/"draft-manifest.json")
    path=directory/"draft.zip"
    require(path.is_file() and not path.is_symlink() and digest(path.read_bytes())==meta["sha256"],"Disclosure draft modified")
    portable_manifest=None
    with zipfile.ZipFile(path) as z:
        if meta["level"]=="underwriting_brief":
            from .underwriting import render
            from .information_request import document,render as render_request
            legacy=["brief.md","assessment.json","underwriting-brief.schema.json"]
            members=z.namelist()
            from .insurer_package import BASE_MEMBERS, EXTRA_MEMBERS, REVIEW_MEMBERS, RECONCILIATION_MEMBERS, OBJECTIVE_MEMBERS, verify
            portable=members in [list(BASE_MEMBERS+review+reconciliation+objectives+EXTRA_MEMBERS) for review,reconciliation in (((),()),(REVIEW_MEMBERS,()),(REVIEW_MEMBERS,RECONCILIATION_MEMBERS)) for objectives in ((),OBJECTIVE_MEMBERS)]
            require(portable or members in (legacy,list(BASE_MEMBERS)),"Unexpected disclosure members")
            payload=__import__("json").loads(z.read("assessment.json"))
            old=payload.get("schema_version")=="1.0"
            require(old==(members==legacy),"Disclosure member list/version mismatch")
            version=payload.get("schema_version")
            require(version in ("1.0","1.1","1.2","1.3","1.4"),"Unsupported underwriting brief version")
            contract={"1.0":"underwriting-brief-v1.0","1.1":"underwriting-brief-v1.1","1.2":"underwriting-brief-v1.2","1.3":"underwriting-brief-v1.3","1.4":"underwriting-brief"}[version]
            validate(contract,payload)
            from .brief_workflows import validate_links
            validate_links(payload)
            actual_brief=z.read("brief.md").decode("utf-8")
            expected_briefs=[render(payload,portable=portable)]
            if version in ("1.3", "1.4"):
                # Previously generated packages bind their exact bytes to the
                # approval hash; renderer-only changes must not invalidate them.
                from .brief_render_legacy import render_original, render_compact
                expected_briefs.extend((render_original(payload,portable=portable),
                                        render_compact(payload,portable=portable)))
            if portable and 'review.json' in members:
                review_data=__import__('json').loads(z.read('review.json'))
                if review_data.get('schema_version')=='1.1':
                    from .automated_review import brief_notice
                    expected_briefs=[brief_notice(render(payload,portable=True),review_data,payload)]
            require(actual_brief in expected_briefs,"Brief and JSON differ")
            require(__import__("json").loads(z.read("underwriting-brief.schema.json"))==schema(contract),"Disclosure schema differs")
            if not old:
                request_contract="information-request" if version in ("1.3","1.4") else "information-request-v1.0"
                request=validate(request_contract,__import__("json").loads(z.read("information-request.json")))
                require(request==document(payload),"Information request differs from approved brief")
                require(z.read("information-request.md").decode("utf-8")==render_request(request),"Information request Markdown and JSON differ")
                require(__import__("json").loads(z.read("information-request.schema.json"))==schema(request_contract),"Information request schema differs")
            if portable:portable_manifest=verify(z,payload,meta)
        else:
            require(z.namelist()==["evidence-summary.json"],"Unexpected disclosure members")
            payload=__import__("json").loads(z.read("evidence-summary.json"))
    require(payload["recipient"]==meta["recipient"] and payload["run_id"]==meta["run_id"],"Disclosure metadata differs from exact package")
    return {"manifest":meta,"payload":payload,"already_approved":(directory/"approval.json").exists(),
            "draft":str(path), **({"portable_manifest":portable_manifest} if portable_manifest is not None else {})}

def approve(w,pid):
    # No CLI --yes/--reviewer/--hash bypass. This is not protection against a
    # malicious same-OS-user process; stronger identity is a future integration.
    require(sys.stdin.isatty() and sys.stdout.isatty(),"Approval requires an interactive human-controlled terminal")
    r=review(w,pid)
    require(not r["already_approved"],"Package already approved")
    print(__import__("json").dumps(r,indent=2))
    reviewer=input("Reviewer (human operator): ").strip()
    confirmation=input("Type the full SHA-256 to approve these exact bytes for the specified recipient: ").strip()
    require(bool(reviewer) and confirmation==r["manifest"]["sha256"],"Approval cancelled or hash mismatch")
    return _record_approval(w,pid,reviewer,confirmation)

def _record_approval(w,pid,reviewer,confirmation):
    """Called only after interactive approval. Exposed for deterministic unit tests."""
    r=review(w,pid)
    require(not r["already_approved"] and reviewer and confirmation==r["manifest"]["sha256"],"Invalid approval")
    record={"package_id":pid,"sha256":confirmation,"recipient":r["manifest"]["recipient"],
            "reviewer":reviewer,"approved_at":now(),"method":"local interactive operator attestation"}
    record=versioned_artifact(record)
    path=packet_dir(w,pid)/"approval.json"
    with path.open("x",encoding="utf-8") as f:f.write(canonical(record).decode()+"\n")
    return record

def generate(w,pid):
    r=review(w,pid)
    require(r["already_approved"],"Package requires explicit human approval")
    directory=packet_dir(w,pid)
    approval=read_json(directory/"approval.json")
    require(approval["sha256"]==r["manifest"]["sha256"] and approval["recipient"]==r["manifest"]["recipient"],"Approval does not bind this recipient and package")
    payload=(directory/"draft.zip").read_bytes()
    require(digest(payload)==approval["sha256"],"Approved bytes changed")
    dest=directory/"approved.zip"
    if dest.exists(): require(not dest.is_symlink() and digest(dest.read_bytes())==approval["sha256"],"Existing export differs")
    else:
        with dest.open("xb") as f:f.write(payload)
    return {"package_id":pid,"status":"exported_locally","path":str(dest),"sha256":approval["sha256"],"recipient":approval["recipient"],"transmitted":False}

def copy_destination(w, rid, output=None, output_dir=None):
    """An explicit export can go into examples, but not an analyzed input or an existing file."""
    require(not (output and output_dir), "Choose --output or --output-dir, not both")
    if not (output or output_dir):
        return None
    dest = Path(output).expanduser() if output else Path(output_dir).expanduser() / f"{w.config['system_id']}-{rid}-insurer.zip"
    require(dest.suffix.lower()==".zip", "Export destination must end in .zip")
    require(not dest.exists() and not dest.is_symlink(), "Export destination already exists; choose another ZIP path")
    dest = dest.parent.resolve() / dest.name
    for source in w.config["repositories"] + w.config.get("additional_evidence", []):
        root=Path(source["path"]).expanduser().resolve()
        require(dest != root and not dest.is_relative_to(root), "Export destination must not be inside an analyzed input")
    return dest


def export_direct(w, rid, recipient, *, brief=False, include_locations=False, evidence_ids=None,
                  output=None, output_dir=None, automated_review=False, provider=None, model=None, max_requests=30, max_input_chars=6000000, max_output_tokens=12000):
    """Write a validated local package without claiming human approval."""
    require(not include_locations or brief, "--include-source-locations requires --brief")
    require(not automated_review or brief, "--automated-review requires --brief")
    copy_to=copy_destination(w,rid,output,output_dir)
    prepared = (prepare_brief(w, rid, recipient, include_locations,portable=True,automated_review=automated_review,provider=provider,model=model,max_requests=max_requests,max_input_chars=max_input_chars,max_output_tokens=max_output_tokens) if brief
                else prepare(w, rid, recipient, evidence_ids))
    pid = prepared["package_id"]
    reviewed = review(w, pid)  # Schema, consistency and hash checks, not human review.
    directory = packet_dir(w, pid)
    payload = (directory / "draft.zip").read_bytes()
    require(digest(payload) == prepared["sha256"], "Disclosure draft modified")
    dest = directory / "unreviewed.zip"
    with dest.open("xb") as f:
        f.write(payload)
    if copy_to is not None:
        copy_to.parent.mkdir(parents=True,exist_ok=True)
        # Re-evaluate the actual destination after creating the directory.
        copy_to=copy_destination(w,rid,output=str(copy_to))
        with copy_to.open("xb") as f:
            f.write(payload)
    result = {"package_id": pid, "status": "exported_locally_unreviewed",
              "path": str(copy_to or dest), "registry_path":str(dest), "sha256": prepared["sha256"],
              "bytes":len(payload),"contents":prepared.get("contents",["evidence-summary.json"]),
              "recipient": reviewed["manifest"]["recipient"], "human_review": "not_checked",
              "disclosure_approved": False, "transmitted": False}
    dump(directory / "export-manifest.json", result)
    return result


def history(w):
    root=w.root/"disclosures"
    return [dict(read_json(p),approval=(p.parent/"approval.json").exists()) for p in sorted(root.glob("pkg-*/draft-manifest.json"))]
