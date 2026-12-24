"""Explicit local system registration; URL imports are opt-in at registration."""
from pathlib import Path
import shutil
import re
from .contracts import EvidenceError,canonical,digest,dump_yaml,read_yaml,validate
from .inventory import default_output,validate_output_directory,validate_system_output,load_config,systems_roots
from .registry import Registry
from .repository_urls import is_url, validate_url, checkout_path, clone_repository

def populate_analysis_defaults(config):
    """Make policy visible in generated YAML; preserve all explicit settings."""
    analysis=config.setdefault("analysis",{})
    for key,value in (("depth","standard"),("max_files",20000),("max_file_bytes",2000000)):
        analysis.setdefault(key,value)
    execution=analysis.setdefault("execution",{})
    for key,value in (("mode","harness"),("provider","openai")):
        execution.setdefault(key,value)
    execution.setdefault("model","gpt-6.1-terra" if execution["provider"]=="openai" else "inherit")
    models=analysis.setdefault("models",{})
    for name in ("semantic","discover","actions","controls","evidence"):
        models.setdefault(name,"inherit")
    return config


def source_id(path):
    return "repo-"+digest(str(path).encode())[:12]

def _registered_systems():
    """Enumerate actual canonical default-store configs, without following symlinks."""
    paths=(path for root in systems_roots() for path in root.glob("*/system.yaml"))
    for path in sorted(paths,key=lambda p:(p.parent.name,str(p))):
        if path.is_symlink() or path.parent.is_symlink() or not path.is_file():
            continue
        if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.:-]*",path.parent.name):
            continue
        yield path

def _registration(path):
    data=validate("system-config",read_yaml(path))
    if data["system_id"]!=path.parent.name:
        raise EvidenceError("Registered system ID does not match its directory")
    return {"system_id":data["system_id"],"name":data["name"],"config":str(path)}

def list_systems():
    result=[]
    for path in _registered_systems():
        try:
            result.append(_registration(path))
        except (OSError,ValueError,TypeError,KeyError):
            result.append({"system_id":path.parent.name,"config":str(path),"error":"Invalid system registration"})
    return result

def resolve_system(selector):
    """Resolve an exact registered ID first, otherwise an unambiguous display name.

    Custom-output registrations remain accessible with --config. Never treat
    the selector as a path; enumerate only canonical default-store configs.
    """
    candidates=list(_registered_systems())
    exact=[p for p in candidates if p.parent.name==selector]
    if len(exact)>1:
        raise EvidenceError("Ambiguous system ID across storage directories; use --config with one of: "+", ".join(map(str,exact)))
    if exact:
        _registration(exact[0])
        return str(exact[0])
    matches=[]
    for path in candidates:
        try:
            if _registration(path)["name"]==selector: matches.append(path)
        except (OSError,ValueError,TypeError,KeyError):
            continue
    if len(matches)==1:return str(matches[0])
    if len(matches)>1:
        raise EvidenceError("Ambiguous system name; use a unique system ID or --config with one of: "+", ".join(map(str,matches)))
    raise EvidenceError("Unknown system; run 'risk-evidence systems', initialize it with 'init', or specify --config for custom storage")

def init_system(system_id,name,repos,output=None):
    # Validate the ID before deriving a filesystem location or making a clone.
    config={"schema_version":"1.0","system_id":system_id,"name":name,
            "repositories":[{"id":"placeholder","path":"placeholder"}]}
    validate("system-config",config)
    if output is None and any(p.parent.name==system_id for p in _registered_systems()):
        raise EvidenceError("System configuration already exists; use repos commands or --config for existing storage")
    root=validate_output_directory(output or default_output(system_id))
    if (root/"system.yaml").exists():
        raise EvidenceError("System configuration already exists; use repos commands")
    items=[]; remote=[]
    for value in repos:
        if is_url(value):
            url,_=validate_url(value)
            path=checkout_path(root,url)
            item={"id":source_id(url),"path":str(path),"url":url}
            remote.append(item)
        else:
            path=Path(value).expanduser().resolve()
            if not path.is_dir():
                raise EvidenceError("Supply an existing local directory or explicit Git URL")
            item={"id":source_id(path),"path":str(path)}
        items.append(item)
    if not items or len({x["path"] for x in items})!=len(items) or len({x["id"] for x in items})!=len(items):
        raise EvidenceError("Supply unique repository paths or URLs")
    config.update(repositories=items,output=str(root))
    populate_analysis_defaults(config)
    validate("system-config",config)
    validate_system_output(root,items)
    created=[]
    try:
        with Registry(root,system_id) as registry:
            with registry.transaction():
                path=root/"system.yaml"
                if path.exists(): raise EvidenceError("System configuration already exists; use repos commands")
                for item in remote:
                    created.append(clone_repository(item["url"],root,[x["path"] for x in items if x is not item]))
                dump_yaml(path,config)
    except BaseException:
        # Roll back only checkouts created by this failed registration.
        if not (root/"system.yaml").exists():
            for checkout in reversed(created):shutil.rmtree(checkout,ignore_errors=True)
        raise
    return {"system_id":system_id,"config":str(path),"output":str(root)}

def repos(config_path,operation,path=None,repo_id=None,role=None,url=None):
    config_path=Path(config_path).expanduser().resolve()
    config=load_config(config_path,check_inputs=False)
    if operation=="list": return config["repositories"]
    items=config["repositories"]
    # Check the canonical config before any network or filesystem mutation.
    if config_path.parent != Path(config["output"]):
        raise EvidenceError("Repository management requires the system.yaml in its registered output directory")
    temp=config_path.with_suffix(".yaml.tmp")
    if temp.exists() or temp.is_symlink():raise EvidenceError("Pending configuration update exists")
    created=None
    if operation=="add":
        remote=is_url(path)
        if remote:
            if url: raise EvidenceError("Use either positional Git URL or --url metadata, not both")
            url,_=validate_url(path)
            p=checkout_path(config["output"],url)
        else:
            p=Path(path).expanduser().resolve()
            if not p.is_dir(): raise EvidenceError("Repository must be an existing local directory")
            if url: url,_=validate_url(url)
        if any(x["path"]==str(p) or (url and x.get("url")==url) for x in items):
            raise EvidenceError("Repository is already registered")
        new={"id":repo_id or source_id(url if remote else p),"path":str(p)}
        if url:new["url"]=url
        if role:new["role"]=role
        if any(x["id"]==new["id"] for x in items):raise EvidenceError("Duplicate repository ID")
        items.append(new)
        validate("system-config",config)
        validate_system_output(config["output"],items,config["additional_evidence"])
        if remote:
            created=clone_repository(url,config["output"],[x["path"] for x in items+config["additional_evidence"] if x is not new])
    elif operation in ("remove","move"):
        found=next((x for x in items if x["id"]==repo_id),None)
        if found is None:raise EvidenceError("Unknown repository ID")
        if operation=="remove":
            if len(items)==1:raise EvidenceError("At least one repository required")
            items.remove(found)
        else:
            p=Path(path).expanduser().resolve()
            if not p.is_dir() or any(x is not found and x["path"]==str(p) for x in items):
                raise EvidenceError("Replacement path must be an existing unregistered directory")
            found["path"]=str(p)
    else:raise EvidenceError("Unknown repository operation")
    validate("system-config",config)
    validate_system_output(config["output"],items,config["additional_evidence"])
    # The config is authority: replace atomically, never write to source repo.
    if config_path.is_symlink() or config_path.parent != Path(config["output"]):
        raise EvidenceError("Repository management requires the system.yaml in its registered output directory")
    try:
        if temp.exists() or temp.is_symlink():raise EvidenceError("Pending configuration update exists")
        dump_yaml(temp,config); temp.replace(config_path)
    except BaseException:
        if created:shutil.rmtree(created,ignore_errors=True)
        raise
    return items


def configure(config_path,operation,stage=None,model=None,provider=None):
    """Convert legacy JSON-compatible configuration to YAML, or set a stage model."""
    path=Path(config_path).expanduser()
    if path.is_symlink() or not path.is_file():raise EvidenceError("Invalid configuration path")
    path=path.resolve()
    data=validate("system-config",read_yaml(path))
    if operation in ("defaults","model","provider"):
        populate_analysis_defaults(data)
    if operation=="model" and stage=="default":
        execution=data["analysis"]["execution"]
        if provider is not None:execution["provider"]=provider
        execution["model"]=model
    elif operation=="model":
        if stage=="capabilities":stage="actions"
        models=data["analysis"]["models"]
        previous=models.get(stage)
        if provider is None and isinstance(previous,dict):provider=previous["provider"]
        models[stage]={"model":model,"provider":provider} if provider else model
    if operation=="provider":
        execution=data["analysis"]["execution"]
        if execution["provider"]!=provider:
            # A model identifier for the old provider may not exist on the new one.
            execution["model"]="inherit"
        execution["provider"]=provider
    validate("system-config",data)
    temp=path.with_suffix(".yaml.tmp")
    if temp.exists() or temp.is_symlink():raise EvidenceError("Pending configuration update exists")
    try:
        dump_yaml(temp,data);temp.replace(path)
    finally:temp.unlink(missing_ok=True)
    return {"system_id":data["system_id"],"config":str(path),"operation":operation,"note":"Analysis configuration changes require a new index run. Formatting alone preserves configuration identity."}


def documents(config_path,operation,path=None,document_id=None,role=None,allow_api=False):
    """Register explicitly selected local documents; removal never deletes inputs."""
    cp=Path(config_path).expanduser()
    if cp.is_symlink() or not cp.is_file():raise EvidenceError("Invalid configuration path")
    cp=cp.resolve();data=validate("system-config",read_yaml(cp));effective=load_config(cp,check_inputs=False)
    if operation=="list":return effective["additional_evidence"]
    if cp.parent!=Path(effective["output"]):raise EvidenceError("Document management requires the registered system.yaml")
    items=data.setdefault("additional_evidence",[])
    if operation=="add":
        source=Path(path).expanduser()
        if source.is_symlink() or not (source.is_file() or source.is_dir()):raise EvidenceError("Provide an existing non-symlink local file or directory")
        source=source.resolve()
        if any(x["path"]==str(source) for x in effective["repositories"]+effective["additional_evidence"]):raise EvidenceError("Input is already registered")
        item={"id":document_id or "doc-"+digest(str(source).encode())[:12],"path":str(source),"allow_api":allow_api}
        if role:item["role"]=role
        items.append(item)
    elif operation=="remove":
        selected=next((x for x in items if x["id"]==document_id),None)
        if selected is None:raise EvidenceError("Unknown document ID")
        items.remove(selected)
    else:raise EvidenceError("Unknown document operation")
    validate("system-config",data)
    ids=[x["id"] for x in data["repositories"]+items]
    if len(ids)!=len(set(ids)):raise EvidenceError("Duplicate input ID")
    # Use canonical absolute input paths for overlap checks, including existing
    # configs that use relative paths.
    resolved=[{**x,"path":str((cp.parent/Path(x["path"]).expanduser()).resolve())} for x in items]
    validate_system_output(effective["output"],effective["repositories"],resolved)
    tmp=cp.with_suffix(".yaml.tmp")
    if tmp.exists() or tmp.is_symlink():raise EvidenceError("Pending configuration update exists")
    try:dump_yaml(tmp,data);tmp.replace(cp)
    finally:tmp.unlink(missing_ok=True)
    return {"documents":resolved,"note":"Input scope changed; create a fresh index run. Documents remain local unless API transmission was explicitly authorized."}
