"""Versioned contracts; optional standards libraries, offline subset validation."""
import hashlib
import json
import re
from functools import lru_cache
from . import __version__
from pathlib import Path

ASSETS = Path(__file__).parent
VERSION = "1.0"

class EvidenceError(ValueError):
    pass


class ApiBudgetExceeded(EvidenceError):
    """Explicit per-invocation API request or serialized-input budget exhausted."""
    pass

def read_json(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))

def read_yaml(path):
    raw = Path(path).read_text(encoding="utf-8")
    try:
        return json.loads(raw)
    except json.JSONDecodeError:
        try:
            import yaml
        except ImportError as exc:
            raise EvidenceError("YAML requires PyYAML; install risk-evidence with its dependencies.") from exc
        try:return yaml.safe_load(raw)
        except yaml.YAMLError:raise EvidenceError("Invalid YAML configuration") from None

def dump_yaml(path,value):
    try:import yaml
    except ImportError as exc:raise EvidenceError("YAML requires PyYAML; install risk-evidence with its dependencies.") from exc
    Path(path).write_text(yaml.safe_dump(value,sort_keys=False,allow_unicode=True,default_flow_style=False),encoding="utf-8")

def dump(path, value):
    Path(path).write_text(json.dumps(value, indent=2, ensure_ascii=False, sort_keys=True, allow_nan=False)+"\n", encoding="utf-8")

def canonical(value):
    return json.dumps(value, sort_keys=True, ensure_ascii=False, separators=(",", ":"), allow_nan=False).encode()

def digest(data):
    return hashlib.sha256(data).hexdigest()

def stable_id(system_id, category, identity_key):
    return "ev-" + digest(canonical([system_id, category, identity_key]))[:32]

def taxonomy():
    return read_yaml(ASSETS / "taxonomy/evidence-categories.yaml")

def category_ids():
    return [c["id"] for c in taxonomy()["categories"]]

def schema(name):
    return read_json(ASSETS / "schemas" / (name + ".schema.json"))

def _check(value, rule, path):
    """Offline validator for precisely the keywords used in bundled schemas."""
    types = {"object": lambda v: isinstance(v, dict), "array": lambda v: isinstance(v, list),
             "string": lambda v: isinstance(v, str), "integer": lambda v: type(v) is int,
             "boolean": lambda v: type(v) is bool, "null": lambda v: v is None}
    def fail(msg):
        raise EvidenceError(f"{path}: {msg}")
    if "type" in rule:
        opts = rule["type"] if isinstance(rule["type"], list) else [rule["type"]]
        if not any(types[t](value) for t in opts):
            fail("incorrect type; expected " + ", ".join(opts))
    if "enum" in rule and value not in rule["enum"]:
        fail("not an allowed value")
    if isinstance(value, dict):
        for k in rule.get("required", []):
            if k not in value: fail(f"missing {k}")
        props = rule.get("properties", {})
        for k,v in value.items():
            if k in props: _check(v, props[k], path+"."+k)
            elif rule.get("additionalProperties") is False: fail(f"unknown property {k}")
    if isinstance(value, list):
        if len(value) < rule.get("minItems", 0): fail("too few items")
        if rule.get("uniqueItems") and len({canonical(v) for v in value}) != len(value): fail("duplicate items")
        for i,v in enumerate(value): _check(v, rule.get("items", {}), f"{path}[{i}]")
    if isinstance(value, str):
        if len(value) < rule.get("minLength", 0): fail("string is empty")
        if "pattern" in rule and not re.search(rule["pattern"],value): fail("pattern mismatch")
    if type(value) is int and value < rule.get("minimum", value): fail("below minimum")

def validate(name, value):
    rule = schema(name)
    try:
        from jsonschema import Draft202012Validator
    except ImportError:
        _check(value, rule, name)
    else:
        errors = list(Draft202012Validator(rule).iter_errors(value))
        if errors:
            e = errors[0]
            raise EvidenceError(f"{name}/{e.json_path}: {e.message}")
    return value

def jsonl(path):
    with Path(path).open(encoding="utf-8") as f:
        for i, line in enumerate(f, 1):
            if line.strip():
                try: yield json.loads(line)
                except json.JSONDecodeError as exc: raise EvidenceError(f"{path}:{i}: malformed JSON") from exc

def write_jsonl(path, records):
    with Path(path).open("w", encoding="utf-8") as f:
        for record in records:
            f.write(canonical(record).decode()+"\n")


@lru_cache(maxsize=1)
def producer_code_sha256():
    """Fingerprint the executing package (including contracts/taxonomy), not target repos."""
    files=sorted(p for p in ASSETS.rglob("*") if p.is_file() and p.suffix in (".py",".json",".yaml") and "__pycache__" not in p.parts)
    return digest(canonical([(p.relative_to(ASSETS).as_posix(),digest(p.read_bytes())) for p in files]))


def versioned_artifact(value):
    """Stamp a newly written JSON document. Existing legacy files are never rewritten."""
    if not isinstance(value,dict):raise EvidenceError("Versioned artifact must be an object")
    return {"schema_version":"1.0",**value,"tool_version":__version__,"producer_code_sha256":producer_code_sha256()}


def artifact_versions(value):
    """Report absent historical producer metadata as unknown, not current version."""
    return {key:value.get(key) for key in ("schema_version","tool_version","producer_code_sha256")}


def without_producer_metadata(value):
    return {k:v for k,v in value.items() if k not in ("tool_version","producer_code_sha256")}


def dump_artifact(path,value):
    dump(path,versioned_artifact(value))


def write_artifact_jsonl(path,records):
    write_jsonl(path,(versioned_artifact(r) for r in records))
