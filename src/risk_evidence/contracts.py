"""Versioned contracts; optional standards libraries, offline subset validation."""
import hashlib
import json
import re
from pathlib import Path

ASSETS = Path(__file__).parent
VERSION = "1.0"

class EvidenceError(ValueError):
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
            raise EvidenceError("Non-JSON YAML requires PyYAML; install .[standards] or use JSON-compatible YAML.") from exc
        return yaml.safe_load(raw)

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
