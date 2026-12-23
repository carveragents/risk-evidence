"""Explicit local system registration; URL imports are opt-in at registration."""
from pathlib import Path
import shutil
from .contracts import EvidenceError,canonical,digest,dump,read_yaml,validate
from .inventory import default_output,validate_output_directory,load_config
from .registry import Registry
from .repository_urls import is_url, validate_url, checkout_path, clone_repository

def source_id(path):
    return "repo-"+digest(str(path).encode())[:12]

def init_system(system_id,name,repos,output=None):
    # Validate the ID before deriving a filesystem location or making a clone.
    config={"schema_version":"1.0","system_id":system_id,"name":name,
            "repositories":[{"id":"placeholder","path":"placeholder"}]}
    validate("system-config",config)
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
    validate("system-config",config)
    validate_output_directory(root,[x["path"] for x in items])
    created=[]
    try:
        with Registry(root,system_id) as registry:
            with registry.transaction():
                path=root/"system.yaml"
                if path.exists(): raise EvidenceError("System configuration already exists; use repos commands")
                for item in remote:
                    created.append(clone_repository(item["url"],root,[x["path"] for x in items if x is not item]))
                dump(path,config)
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
        validate_output_directory(config["output"],[x["path"] for x in items+config["additional_evidence"]])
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
    validate_output_directory(config["output"],[x["path"] for x in items+config["additional_evidence"]])
    # The config is authority: replace atomically, never write to source repo.
    if config_path.is_symlink() or config_path.parent != Path(config["output"]):
        raise EvidenceError("Repository management requires the system.yaml in its registered output directory")
    try:
        if temp.exists() or temp.is_symlink():raise EvidenceError("Pending configuration update exists")
        dump(temp,config); temp.replace(config_path)
    except BaseException:
        if created:shutil.rmtree(created,ignore_errors=True)
        raise
    return items
