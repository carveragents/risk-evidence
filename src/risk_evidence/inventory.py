"""Read-only inventories. Never runs code, tests, filters or package managers."""
from collections import Counter
from fnmatch import fnmatchcase
import os
import hashlib
from pathlib import Path, PurePosixPath
import re
import subprocess

from .contracts import ASSETS, EvidenceError, category_ids, digest, read_yaml, validate

DEFAULT_EXCLUDES = [".git", ".git/**", "**/.git/**", ".env", ".env.*", "**/.env", "**/.env.*",
    "*.pem", "*.key", "*.p12", "*.pfx", "*.jks", "**/credentials*", "credentials*", "**/secrets*", "secrets*",
    "node_modules", "**/node_modules/**", "node_modules/**", ".venv", ".venv/**", "**/.venv/**",
    "**/__pycache__/**", "__pycache__/**", "dist/**", "**/dist/**", "build/**", "**/build/**",
    "risk-evidence-output/**", "**/risk-evidence-output/**", ".DS_Store", "**/.secrets/**", ".secrets/**", "id_rsa", "**/id_rsa", "id_ed25519", "**/id_ed25519", "*.keystore"]
HARD_DIRS = {".git", "node_modules", ".venv", "__pycache__", "dist", "build", "risk-evidence-output", ".secrets", ".risk-evidence", ".risk-intelligence"}
LANG = {".py":"Python",".ts":"TypeScript",".tsx":"TypeScript",".js":"JavaScript",".jsx":"JavaScript",
        ".rs":"Rust",".go":"Go",".java":"Java",".cs":"C#",".fs":"F#",".rb":"Ruby",".php":"PHP",
        ".cpp":"C++",".c":"C",".h":"C/C++",".kt":"Kotlin",".swift":"Swift",".sql":"SQL"}
DEP_NAMES = {"package.json","package-lock.json","pnpm-lock.yaml","yarn.lock","pyproject.toml","requirements.txt",
             "poetry.lock","uv.lock","Cargo.toml","Cargo.lock","go.mod","go.sum","pom.xml","build.gradle",
             "packages.lock.json","Gemfile","Gemfile.lock"}

def git(root, *args):
    env = {**os.environ, "GIT_OPTIONAL_LOCKS":"0", "GIT_TERMINAL_PROMPT":"0",
           "GIT_CONFIG_NOSYSTEM":"1", "GIT_CONFIG_GLOBAL":os.devnull, "GIT_LITERAL_PATHSPECS":"1",
           "GIT_NO_LAZY_FETCH":"1", "GIT_ALLOW_PROTOCOL":""}
    # Ignore environment overrides that could redirect Git to a different checkout.
    for key in ("GIT_DIR","GIT_WORK_TREE","GIT_INDEX_FILE","GIT_COMMON_DIR","GIT_OBJECT_DIRECTORY","GIT_ALTERNATE_OBJECT_DIRECTORIES"):
        env.pop(key,None)
    # No status/diff (which can invoke configured clean filters), hooks or fsmonitor.
    try:
        p = subprocess.run(["git","-c","core.fsmonitor=false","-c","core.hooksPath="+os.devnull,
                            "-C",str(root),*args],capture_output=True,env=env,timeout=30)
    except (OSError, subprocess.TimeoutExpired):
        return None
    return p.stdout if p.returncode == 0 else None

def git_text(root,*args):
    data=git(root,*args)
    return data.decode("utf-8","replace").strip() if data is not None else None

def within(child, parent):
    return child == parent or parent in child.parents

def matched(path, patterns):
    return any(fnmatchcase(path,p) or (p.startswith("**/") and fnmatchcase(path,p[3:])) for p in patterns)

def eligible(path, config):
    parts = PurePosixPath(path).parts
    if any(x in HARD_DIRS for x in parts) or any(x.startswith(".env") for x in parts):
        return False
    if matched(path, DEFAULT_EXCLUDES + config.get("exclude",[])):
        return False
    return not config.get("include") or matched(path,config["include"])

def systems_roots():
    """Current storage first, followed by the historical location."""
    return (Path.home() / ".risk-evidence" / "systems",
            Path.home() / ".risk-intelligence" / "systems")

def default_output(system_id):
    # system_id is a validated identifier, not a relative path.
    return (systems_roots()[0] / system_id).resolve()

def validate_output_directory(output, sources=()):
    out = Path(output).expanduser().resolve()
    for source in sources:
        source = Path(source).expanduser().resolve()
        if within(out, source) or within(source, out):
            raise EvidenceError("Output must not overlap any analyzed input")
    # Do not write inside the Risk Evidence application checkout, even when
    # analyzing other repositories. The installed package has no pyproject root.
    app_root = ASSETS.parent.parent
    if (app_root / "pyproject.toml").is_file() and within(out, app_root):
        raise EvidenceError("Output must be outside the Risk Evidence application checkout")
    if any((p / ".git").exists() for p in (out, *out.parents)):
        raise EvidenceError("Output must be outside Git working trees")
    return out

def validate_system_output(output, repositories, additional_evidence=()):
    """Allow only canonical managed URL checkouts under the system directory.

    All other inputs must remain disjoint from the store. Run artifacts,
    registry and disclosures have separate fixed locations, outside checkouts.
    """
    from .repository_urls import checkout_path
    out=validate_output_directory(output)
    checkout_root=out/"checkouts"
    if checkout_root.is_symlink() or (checkout_root.exists() and not checkout_root.is_dir()):
        raise EvidenceError("Managed checkout directory must be a real directory")
    # Never allow reserved output paths to redirect writes into checkouts.
    for name in ("runs","disclosures","registry.sqlite","system.yaml"):
        if (out/name).is_symlink():
            raise EvidenceError("System output locations must not be symlinks")
    external=[loc["path"] for loc in additional_evidence]
    for loc in repositories:
        source=Path(loc["path"]).expanduser().resolve()
        if loc.get("url") and source==checkout_path(out,loc["url"]):
            if source.parent!=checkout_root or source.is_symlink():
                raise EvidenceError("Unsafe managed checkout location")
        else:
            external.append(source)
    return validate_output_directory(out,external)

def load_config(path, check_inputs=True):
    path=Path(path).resolve()
    config=validate("system-config", read_yaml(path))
    config.setdefault("categories",category_ids())
    if len(set(config["categories"])) != len(config["categories"]) or set(config["categories"])-set(category_ids()):
        raise EvidenceError("Unknown or duplicate evidence categories")
    config.setdefault("analysis",{})
    config["analysis"].setdefault("depth","standard")
    config["analysis"].setdefault("max_files",20000)
    config["analysis"].setdefault("max_file_bytes",2_000_000)
    config.setdefault("data_handling",{})
    config["data_handling"].setdefault("allow_excerpts",True)
    config["data_handling"].setdefault("max_excerpt_chars",1200)
    config.setdefault("additional_evidence",[])
    config.setdefault("known_entities",[])
    config.setdefault("include",[])
    config.setdefault("exclude",[])
    locs=config["repositories"]+config["additional_evidence"]
    if len({x["id"] for x in locs}) != len(locs):
        raise EvidenceError("Repository and additional evidence IDs must be unique")
    from .repository_urls import validate_url
    for loc in locs:
        if "url" in loc: validate_url(loc["url"])
        loc["path"]=str((path.parent/Path(loc["path"]).expanduser()).resolve())
        if check_inputs and not Path(loc["path"]).exists(): raise EvidenceError(f"Missing input: {loc['id']}")
    for loc in config["repositories"]:
        if check_inputs and not Path(loc["path"]).is_dir(): raise EvidenceError(f"Repository must be a directory: {loc['id']}")
    if "output" in config:
        out = path.parent / Path(config["output"]).expanduser()
    elif path == (systems_roots()[1] / config["system_id"] / "system.yaml").resolve():
        # Preserve the effective output of older canonical configs even if
        # written manually without an explicit output field.
        out = path.parent
    else:
        out = default_output(config["system_id"])
    config["output"]=str(validate_system_output(out,config["repositories"],config["additional_evidence"]))
    return config

def safe_path(root, relative):
    root=Path(root)
    p=PurePosixPath(relative)
    if not p.parts or p.is_absolute() or any(x in (".","..") for x in p.parts) or "\\" in relative:
        raise EvidenceError("Unsafe source path")
    if root.is_symlink(): raise EvidenceError("Source root is a symlink")
    if root.is_file():
        if relative != root.name: raise EvidenceError("Invalid document path")
        return root
    current=root
    for part in p.parts:
        current=current/part
        if current.is_symlink(): raise EvidenceError("Refusing symlink source")
    if not within(current.resolve(),root.resolve()) or not current.is_file():
        raise EvidenceError("Source does not exist or is outside scope")
    return current

def path_candidates(root, git_repo):
    if root.is_file(): return [root.name]
    if git_repo:
        raw=git(root,"ls-files","-z","--cached","--others","--exclude-standard")
        if raw is None: raise EvidenceError("git ls-files failed")
        return sorted(set(os.fsdecode(p) for p in raw.split(b"\0") if p))
    result=[]
    def onerror(error): raise EvidenceError(f"Directory traversal failed: {error.filename}")
    for directory, dirs, files in os.walk(root,followlinks=False,onerror=onerror):
        dirs[:]=sorted(d for d in dirs if d not in HARD_DIRS and not (Path(directory)/d).is_symlink())
        result.extend((Path(directory)/f).relative_to(root).as_posix() for f in files)
    return sorted(result)

def head_blobs(root, commit, config):
    """Read committed tree metadata, without invoking worktree filters."""
    if not commit:
        return None
    raw=git(root,"ls-tree","-r","-z","--full-tree",commit)
    if raw is None:
        return None
    result={}
    for row in raw.split(b"\0"):
        if not row:
            continue
        meta,path=row.split(b"\t",1)
        mode,kind,oid=meta.split(b" ")
        relative=os.fsdecode(path)
        if eligible(relative,config):
            result[relative]=(kind.decode(),oid.decode())
    return result

def git_blob_id(data, commit):
    # Compare raw bytes to Git blobs, not a filtered Git status.
    algorithm="sha256" if len(commit)==64 else "sha1"
    g=hashlib.new(algorithm)
    g.update(f"blob {len(data)}\0".encode())
    g.update(data)
    return g.hexdigest()

def inventory(config):
    entries=[]; repositories=[]; documents=[]; limitations=[]; gaps=[]
    remaining=config["analysis"]["max_files"]
    maxsize=config["analysis"]["max_file_bytes"]
    for loc in config["repositories"]+config["additional_evidence"]:
        root=Path(loc["path"]).expanduser().resolve()
        is_repo=loc in config["repositories"]
        git_root=git_text(root,"rev-parse","--show-toplevel") if is_repo else None
        git_repo=bool(git_root and Path(git_root).resolve()==root)
        metadata={"id":loc["id"],"role":loc.get("role"),"path":str(root),"git":git_repo,
                  "branch":git_text(root,"symbolic-ref","--short","HEAD") if git_repo else None,
                  "commit":git_text(root,"rev-parse","HEAD") if git_repo else None,
                  "working_tree":None,"complete":True,"skipped":{}}
        if "url" in loc: metadata["url"]=loc["url"]
        head=head_blobs(root,metadata["commit"],config) if git_repo else None
        raw_blobs={}
        skipped=Counter(); languages=Counter(); deps=[]; indexed=0
        enumeration_complete=True
        if is_repo and (root/".git").exists() and not metadata["commit"]:
            metadata["complete"]=False
            limitations.append(f"{loc['id']}: expected Git revision could not be identified")
        try: candidates=path_candidates(root,git_repo)
        except EvidenceError as exc:
            candidates=[]; enumeration_complete=False; metadata["complete"]=False; limitations.append(f"{loc['id']}: {exc}")
        for relative in candidates:
            if not eligible(relative,config):
                skipped["excluded"]+=1; continue
            if remaining <= 0:
                skipped["budget"]+=1; gaps.append({"source_id":loc["id"],"path":relative,"reason":"budget"}); continue
            try:
                f=safe_path(root,relative)
                if f.stat().st_size > maxsize:
                    skipped["oversize"]+=1; gaps.append({"source_id":loc["id"],"path":relative,"reason":"oversize"}); continue
                data=f.read_bytes()
                if len(data)>maxsize:
                    skipped["oversize"]+=1; gaps.append({"source_id":loc["id"],"path":relative,"reason":"oversize"}); continue
            except (OSError,EvidenceError):
                skipped["unavailable"]+=1; gaps.append({"source_id":loc["id"],"path":relative,"reason":"unavailable"}); continue
            remaining-=1; indexed+=1
            if head is not None:
                raw_blobs[relative]=("blob",git_blob_id(data,metadata["commit"]))
            text=True
            try:
                data.decode("utf-8")
                if b"\0" in data: text=False
            except UnicodeDecodeError: text=False
            language=LANG.get(f.suffix.lower())
            if language: languages[language]+=1
            if f.name in DEP_NAMES or f.suffix==".csproj": deps.append(relative)
            entries.append({"source_id":loc["id"],"path":relative,"content_hash":digest(data),
                            "bytes":len(data),"text":text,"language":language,
                            "branch":metadata["branch"],"commit":metadata["commit"]})
        metadata["skipped"]=dict(skipped)
        metadata["census"]={
            "basis":"git_tracked_and_unignored_untracked" if git_repo else ("local_file" if root.is_file() else "directory_walk_hard_excluded_dirs_omitted"),
            "enumeration_complete":enumeration_complete,
            "enumerated":len(candidates) if enumeration_complete else None,
            "excluded":skipped["excluded"],
            "eligible":len(candidates)-skipped["excluded"] if enumeration_complete else None,
            "indexed":indexed,
            "unindexed":sum(skipped[k] for k in ("budget","oversize","unavailable")),
        }
        metadata["complete"]=metadata["complete"] and not any(skipped[k] for k in ("budget","oversize","unavailable"))
        if git_repo:
            # Scope-specific content comparison; flags checkout filters and line
            # ending normalization as differences, not an exact Git status.
            unknown=head is None or not metadata["complete"]
            enumerated=set(candidates)
            different=[] if head is None else sorted(
                [(p, "changed_or_new") for p,v in raw_blobs.items() if head.get(p)!=v]
                + [(p, "missing") for p in head if p not in enumerated]
            )
            metadata["working_tree"]={
                "dirty":True if different else (None if unknown else False),
                "status_hash":digest(repr(different).encode()) if not unknown else None,
                "basis":"raw_eligible_bytes_vs_head_blobs",
            }
            if unknown:
                limitations.append(f"{loc['id']}: raw-byte alignment to HEAD could not be fully determined")
        metadata["languages"]=dict(languages)
        metadata["dependency_manifests"]=deps
        if not metadata["complete"]: limitations.append(f"{loc['id']}: incomplete inventory ({dict(skipped)})")
        (repositories if is_repo else documents).append(metadata)
    return {"files":entries,"repositories":repositories,"additional_evidence":documents,"gaps":gaps,"limitations":limitations}
