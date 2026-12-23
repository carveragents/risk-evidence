"""Defense in depth: high-confidence patterns, not a comprehensive secret scanner."""
import re
from .contracts import EvidenceError

PATTERNS=(
    re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH |DSA |ENCRYPTED )?PRIVATE KEY-----"),
    re.compile(r"\b(?:AKIA|ASIA)[A-Z0-9]{16}\b"),
    re.compile(r"\b(?:gh[pousr]_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{40,})\b"),
    re.compile(r"\bsk-(?:proj-)?[A-Za-z0-9_-]{24,}\b"),
    re.compile(r"(?i)\b(?:password|passwd|api[_-]?key|access[_-]?token|client[_-]?secret)\s*[:=]\s*['\"][^'\"\s]{12,}['\"]"),
)

def contains_secret(text):
    return any(p.search(text) for p in PATTERNS)

def reject_secrets(value):
    """Reject likely secret strings anywhere in proposed records without echoing them.
    Users should redact at source or omit the confidential field; detection is not exhaustive.
    """
    def walk(x):
        if isinstance(x,str) and contains_secret(x):
            raise EvidenceError("Likely secret detected in proposed artifact; redact or omit it before committing")
        if isinstance(x,dict):
            for k,v in x.items(): walk(k);walk(v)
        elif isinstance(x,list):
            for v in x:walk(v)
    walk(value)
