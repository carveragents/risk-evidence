"""Explicit Git URL import into a separate local checkout.

Only registration contacts the supplied URL. Indexing and analysis stay local.
Do not use shell syntax, Git external transport helpers, submodules, or global
Git filters. The caller must confirm the URL and any required network access.
"""
from pathlib import Path
import os
import re
import shutil
import subprocess
from urllib.parse import urlsplit, unquote

from .contracts import EvidenceError, digest
from .inventory import validate_output_directory


def is_url(value):
    value=str(value)
    return "://" in value or "::" in value or bool(re.match(r"^[^/\\\s]+@[^/\\\s:]+:", value))


def validate_url(value):
    value=str(value)
    if not value or any(c.isspace() or ord(c)<32 for c in value):
        raise EvidenceError("Git URL must not contain whitespace or control characters")
    # Standard SCP-style SSH URLs are supported as well as URI syntax.
    if re.fullmatch(r"[A-Za-z0-9_.-]+@[A-Za-z0-9.-]+:[^?#]+", value):
        return value, "ssh"
    try:
        parsed=urlsplit(value)
        host=parsed.hostname
        port=parsed.port
    except ValueError as exc:
        raise EvidenceError("Invalid Git repository URL") from exc
    if parsed.query or parsed.fragment or parsed.password is not None:
        raise EvidenceError("Git URL must not contain credentials, query parameters or fragments")
    if parsed.scheme in ("http","https","ssh") and host and parsed.path not in ("","/"):
        if parsed.scheme in ("http","https") and parsed.username is not None:
            raise EvidenceError("HTTP(S) user information is not allowed in stored URLs")
        if host.startswith("-") or (parsed.username and parsed.username.startswith("-")):
            raise EvidenceError("Invalid Git host or user")
        return value,parsed.scheme
    if parsed.scheme=="file" and parsed.netloc in ("","localhost") and parsed.path.startswith("/"):
        return value,"file"
    raise EvidenceError("Supply a Git HTTP(S), SSH, SCP-style SSH or local file URL (not a web page or external transport helper)")


def checkout_path(output,url):
    output=Path(output).resolve()
    root=output/"checkouts"
    return root/("repo-"+digest(url.encode())[:16])


def clone_repository(url,output,existing_inputs=()):
    url,protocol=validate_url(url)
    if protocol=="file" and not Path(unquote(urlsplit(url).path)).is_dir():
        raise EvidenceError("File URL must identify an existing local Git repository directory")
    dest=checkout_path(output,url)
    validate_output_directory(output)
    validate_output_directory(dest,existing_inputs)
    if dest.exists() or dest.is_symlink():
        raise EvidenceError("Managed checkout already exists; register its local path instead of overwriting it")
    if dest.parent.is_symlink():
        raise EvidenceError("Managed checkout directory must not be a symlink")
    dest.parent.mkdir(mode=0o700,parents=True,exist_ok=True)
    # Reserve an empty private directory before clone; never overwrite another checkout.
    dest.mkdir(mode=0o700,exist_ok=False)
    env={k:v for k,v in os.environ.items() if not k.startswith("GIT_")}
    # Preserve an explicitly configured SSH agent, not arbitrary Git helper commands.
    env.update(GIT_CONFIG_NOSYSTEM="1",GIT_CONFIG_GLOBAL=os.devnull,
               GIT_TERMINAL_PROMPT="0",GIT_ALLOW_PROTOCOL=protocol)
    try:
        process=subprocess.run([
            "git","-c","core.hooksPath="+os.devnull,"-c","core.fsmonitor=false",
            "clone","--template=","--no-recurse-submodules","--no-local","--",url,str(dest)
        ],cwd=dest.parent,env=env,capture_output=True,timeout=300)
        if process.returncode!=0:
            raise EvidenceError("Git clone failed; check URL, credentials and network, or clone manually and register the local path")
        return dest
    except subprocess.TimeoutExpired as exc:
        shutil.rmtree(dest,ignore_errors=True)
        raise EvidenceError("Git clone timed out; clone manually or retry registration") from exc
    except BaseException:
        # Only remove the newly reserved, unregistered checkout we own.
        shutil.rmtree(dest,ignore_errors=True)
        raise
