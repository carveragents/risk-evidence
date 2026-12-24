"""Private, metadata-only API request diagnostics; never store provider bodies."""
import os
import re
import stat
from datetime import datetime, timezone
from threading import Lock
from uuid import uuid4

from .contracts import EvidenceError, canonical


ERROR_CODES = frozenset({
    "model_not_found", "invalid_api_key", "insufficient_quota", "rate_limit_exceeded",
    "invalid_request_error", "invalid_prompt", "invalid_value", "invalid_type",
    "missing_required_parameter", "unsupported_parameter", "unsupported_value",
    "unknown_parameter", "context_length_exceeded", "content_filter", "content_policy_violation",
    "invalid_json", "invalid_json_schema", "invalid_message", "invalid_request",
    "server_error", "internal_error", "service_unavailable", "vector_store_timeout",
    "model_not_supported", "permission_denied", "authentication_error",
})
ERROR_TYPES = frozenset({"invalid_request_error", "authentication_error", "permission_error",
                         "rate_limit_error", "server_error", "api_error", "insufficient_quota",
                         "billing_error", "not_found_error", "invalid_api_key"})
ERROR_PARAMS = frozenset({"model", "instructions", "input", "store", "max_output_tokens",
                          "text", "text.format", "text.format.type", "text.format.schema",
                          "tools", "include", "reasoning", "reasoning.effort", "provider",
                          "temperature", "top_p", "previous_response_id", "stream"})


def http_error_metadata(body, headers):
    """Retain recognized diagnostic fields, never arbitrary provider strings."""
    err = body.get("error") if isinstance(body, dict) else None
    meta = {}
    if isinstance(err, dict):
        for key, field, allowed in (("code", "provider_error_code", ERROR_CODES),
                                    ("type", "provider_error_type", ERROR_TYPES),
                                    ("param", "provider_error_param", ERROR_PARAMS)):
            value = err.get(key)
            if value is not None:
                meta[field] = value if isinstance(value, str) and value in allowed else "unknown"
    request_id = headers.get("x-request-id") if headers else None
    if isinstance(request_id, str) and re.fullmatch(r"req_[0-9a-fA-F]{16,64}", request_id):
        meta["provider_request_id"] = request_id
    return meta


def response_metadata(response):
    def known(value, choices):
        return value if isinstance(value, str) and value in choices else "unknown"

    status = known(response.get("status"), {"completed", "incomplete", "failed", "cancelled", "queued", "in_progress"})
    detail = response.get("incomplete_details")
    error = response.get("error")
    usage = response.get("usage")
    usage = usage if isinstance(usage, dict) else {}
    return {
        "status": status,
        "incomplete_reason": known(detail.get("reason"), {"max_output_tokens", "content_filter"}) if isinstance(detail, dict) else None,
        "error_code": known(error.get("code"), {"server_error", "rate_limit_exceeded", "invalid_prompt", "invalid_request_error", "insufficient_quota", "model_not_found", "vector_store_timeout"}) if isinstance(error, dict) else None,
        "usage": {k: usage[k] for k in ("input_tokens", "output_tokens", "total_tokens") if type(usage.get(k)) is int and usage[k] >= 0},
    }


class RequestLog:
    """Append only within a stage draft; shared by all worker sessions."""
    def __init__(self, path):
        self.path = path
        self.invocation = uuid4().hex
        self.lock = Lock()

    def record(self, event, **metadata):
        row = {"schema_version": "1.0", "invocation": self.invocation,
               "timestamp": datetime.now(timezone.utc).isoformat(), "event": event, **metadata}
        with self.lock:
            if self.path.parent.is_symlink():
                raise EvidenceError("Unsafe API request log directory")
            try:
                fd = os.open(self.path, os.O_WRONLY | os.O_APPEND | os.O_CREAT | os.O_NOFOLLOW | os.O_NONBLOCK, 0o600)
                with os.fdopen(fd, "ab") as stream:
                    mode = os.fstat(stream.fileno()).st_mode
                    if not stat.S_ISREG(mode) or mode & 0o077:
                        raise EvidenceError("API request log must be a private regular file")
                    stream.write(canonical(row) + b"\n")
            except OSError:
                raise EvidenceError("Could not write private API request log") from None
