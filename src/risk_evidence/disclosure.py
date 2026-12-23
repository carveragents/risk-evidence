"""Private-by-default local disclosure. Approval is a local operator attestation, not authentication."""
from pathlib import Path
from uuid import uuid4
import sys
import zipfile
from .contracts import EvidenceError,canonical,digest,dump_artifact as dump,read_json,versioned_artifact
from .inventory import validate_output_directory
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

def review(w,pid):
    directory=packet_dir(w,pid); meta=read_json(directory/"draft-manifest.json")
    path=directory/"draft.zip"
    require(path.is_file() and not path.is_symlink() and digest(path.read_bytes())==meta["sha256"],"Disclosure draft modified")
    with zipfile.ZipFile(path) as z:
        require(z.namelist()==["evidence-summary.json"],"Unexpected disclosure members")
        payload=__import__("json").loads(z.read("evidence-summary.json"))
    require(payload["recipient"]==meta["recipient"] and payload["run_id"]==meta["run_id"],"Disclosure metadata differs from exact package")
    return {"manifest":meta,"payload":payload,"already_approved":(directory/"approval.json").exists()}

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

def history(w):
    root=w.root/"disclosures"
    return [dict(read_json(p),approval=(p.parent/"approval.json").exists()) for p in sorted(root.glob("pkg-*/draft-manifest.json"))]
