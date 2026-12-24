"""Bounded provider interface and OpenAI Responses transport (no SDK required)."""
import json
import os
import re
import ssl
import sys
import http.client
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
from pathlib import Path
from urllib import request, error
from .contracts import EvidenceError, canonical
from .api_diagnostics import http_error_metadata
from .inventory import within
from .security import PATTERNS

PROVIDERS=("openai","openrouter")
CREDENTIAL_NAMES={"OPENAI_API_KEY","OPENAI_MODEL","OPENROUTER_API_KEY","OPENROUTER_MODEL"}


def dotenv_values(path):
    """Parse literal KEY=value assignments; no expansion or shell execution."""
    values = {}
    if not path.exists():
        return values
    if path.is_symlink() or not path.is_file() or path.stat().st_size > 65536:
        raise EvidenceError("Unsafe or oversized .env file")
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        if line.startswith("export "):
            line = line[7:].lstrip()
        match = re.fullmatch(r"([A-Za-z_][A-Za-z0-9_]*)\s*=\s*(.*)", line)
        if not match:
            raise EvidenceError("Invalid .env assignment (values are not displayed)")
        key, value = match.groups()
        if value.startswith(('"', "'")):
            quoted = re.fullmatch(r'''(["'])(.*?)\1\s*(?:#.*)?''', value)
            if not quoted:
                raise EvidenceError("Unsupported .env quoting (values are not displayed)")
            value = quoted[2]
        else:
            value = re.split(r"\s+#", value, maxsplit=1)[0].rstrip()
        values[key] = value
    return values


def api_environment(config):
    """Read only the operator's dotenv locations, not inspected sources."""
    roots = [Path(x["path"]).resolve() for x in config["repositories"] + config.get("additional_evidence", [])]
    values = {}
    for path in (Path.home() / ".risk-evidence" / ".env", Path.cwd() / ".env"):
        if any(within(path.resolve(), root) for root in roots):
            continue
        values.update({k: v for k, v in dotenv_values(path).items() if k in CREDENTIAL_NAMES})
    values.update({k: os.environ[k] for k in CREDENTIAL_NAMES if k in os.environ})
    return values


class NoRedirect(request.HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None  # Never forward credentials to another destination.


class ProviderRequestError(EvidenceError):
    """Sanitized transport failure with explicit retry eligibility."""
    def __init__(self,message,*,kind, retryable=False, http_status=None, retry_after=None, diagnostics=None):
        super().__init__(message)
        self.http_status=http_status
        self.kind=kind
        self.retryable=retryable
        self.retry_after=retry_after
        self.diagnostics=diagnostics or {}


class ProviderHTTPError(ProviderRequestError):
    def __init__(self,message,http_status,*,retryable=False,retry_after=None,diagnostics=None):
        super().__init__(message,kind="http",http_status=http_status,retryable=retryable,retry_after=retry_after,diagnostics=diagnostics)


def retry_after_seconds(headers):
    value=headers.get("Retry-After") if headers else None
    if not isinstance(value,str):return None
    value=value.strip()
    try:
        if re.fullmatch(r"[0-9]{1,12}",value):return int(value)
        when=parsedate_to_datetime(value)
        if when.tzinfo is None:return None
        return max(0,(when-datetime.now(timezone.utc)).total_seconds())
    except (ValueError,TypeError,OverflowError):return None


class OpenAIProvider:
    name = "openai"
    label = "OpenAI"
    base_url = "https://api.openai.com/v1/"
    key_variable = "OPENAI_API_KEY"

    def __init__(self, api_key, timeout=180, *, show_provider_error=False):
        if not api_key:
            raise EvidenceError(f"{self.key_variable} missing; set it in the environment or an operator .env")
        if any(c.isspace() for c in api_key):
            raise EvidenceError(f"Invalid {self.key_variable}")
        self._key = api_key
        self.timeout = timeout
        self.show_provider_error=show_provider_error
        self.opener = request.build_opener(NoRedirect())

    def request(self,payload):
        return self._call("responses", payload, model=payload.get("model"))

    def fork(self):
        """Independent HTTP opener for a worker; credentials stay in memory."""
        return type(self)(self._key,timeout=self.timeout,show_provider_error=self.show_provider_error)

    def models(self):
        data=self._call("models")
        return sorted({x["id"] for x in data.get("data",[]) if isinstance(x,dict) and isinstance(x.get("id"),str)})

    def _display_error_message(self,body,diagnostics,*,http_status=None):
        """Explicit local diagnostic only; never attach provider text to errors or artifacts."""
        if not self.show_provider_error:return
        error_data=body.get("error") if isinstance(body,dict) else None
        message=error_data.get("message") if isinstance(error_data,dict) else None
        context=f"HTTP {http_status}" if http_status is not None else "response error"
        if diagnostics.get("provider_request_id"):context+=", "+diagnostics["provider_request_id"]
        if not isinstance(message,str):
            print(f"{self.label} provider diagnostic ({context}): no structured error.message was returned within the response size limit.",file=sys.stderr,flush=True)
            return
        # Keep the provider's wording but redact the active credential and known
        # secret patterns. JSON escaping prevents terminal control sequences.
        message=message.replace(self._key,"[redacted]")
        for pattern in PATTERNS:message=pattern.sub("[redacted]",message)
        limit=16_384
        truncated=len(message)>limit
        message=json.dumps(message[:limit],ensure_ascii=True)
        print(f"{self.label} provider diagnostic ({context}; may contain private source information): {message}"+(" [truncated]" if truncated else ""),file=sys.stderr,flush=True)

    def _call(self,endpoint,payload=None,model=None):
        req = request.Request(self.base_url+endpoint, data=canonical(payload) if payload is not None else None,
                              headers={"Authorization": "Bearer " + self._key, "Content-Type": "application/json"}, method="POST" if payload is not None else "GET")
        try:
            with self.opener.open(req, timeout=self.timeout) as response:
                raw = response.read(20_000_001)
            if len(raw) > 20_000_000:
                raise EvidenceError("Provider response exceeded size limit")
        except error.HTTPError as exc:
            # Default diagnostics never reveal provider message text. The
            # explicit local display mode does not persist or attach that text.
            try:body=json.loads(exc.read(65536))
            except (ValueError,TypeError,AttributeError,OSError,http.client.HTTPException):body=None
            finally:exc.close()
            diagnostics=http_error_metadata(body,exc.headers)
            self._display_error_message(body,diagnostics,http_status=exc.code)
            code=diagnostics.get("provider_error_code")
            detail={"model_not_found":"Requested model does not exist or is not accessible to this API project; run risk-evidence models and select an available model.","invalid_api_key":"API key rejected; check your credential source.","insufficient_quota":"API project quota or billing limit exceeded.","rate_limit_exceeded":"Provider rate limit exceeded."}.get(code, "") if isinstance(code,str) else ""
            if code=="context_length_exceeded":detail="Provider context limit exceeded; the request context must be reduced."
            if not detail and exc.code==404:detail="Model or API endpoint unavailable; run risk-evidence models to verify model access."
            fields=[code] if code else []
            fields.extend(f"{key}={diagnostics[field]}" for key,field in (("type","provider_error_type"),("param","provider_error_param"),("request_id","provider_request_id")) if field in diagnostics)
            suffix=" ("+", ".join(fields)+")" if fields else ""
            # Model is operator-controlled; print only normal model-ID characters.
            selected=f" for model {model}" if isinstance(model,str) and re.fullmatch(r"[A-Za-z0-9_./:-]{1,150}",model) else ""
            retryable=exc.code in {408,429,500,502,503,504,520,521,522,523,524,529} and code not in ("model_not_found","invalid_api_key","insufficient_quota","content_filter","content_policy_violation")
            raise ProviderHTTPError(f"{self.label} API returned HTTP {exc.code}{suffix}{selected}. {detail}".strip()+" No draft was accepted.",exc.code,retryable=retryable,retry_after=retry_after_seconds(exc.headers),diagnostics=diagnostics) from None
        except (error.URLError, TimeoutError, OSError, http.client.HTTPException) as exc:
            cause=exc.reason if isinstance(exc,error.URLError) else exc
            certificate=isinstance(cause,ssl.SSLCertVerificationError)
            kind="certificate_verification" if certificate else "timeout" if isinstance(cause,TimeoutError) else "transport"
            raise ProviderRequestError(f"{self.label} request failed ({kind}); no draft was accepted",kind=kind,retryable=not certificate) from None
        try:obj=json.loads(raw)
        except (json.JSONDecodeError,UnicodeDecodeError):
            raise ProviderRequestError(f"{self.label} returned invalid HTTP response JSON; no draft was accepted",kind="invalid_http_json",retryable=True) from None
        if not isinstance(obj, dict):
            raise EvidenceError(f"Invalid {self.label} response")
        if endpoint=="responses" and obj.get("status")!="completed" and isinstance(obj.get("error"),dict):
            self._display_error_message(obj,{},http_status=None)
        return obj


class OpenRouterProvider(OpenAIProvider):
    """OpenRouter's Responses-compatible endpoint, with restrictive routing."""
    name="openrouter"
    label="OpenRouter"
    base_url="https://openrouter.ai/api/v1/"
    key_variable="OPENROUTER_API_KEY"

    def request(self,payload):
        # No model fallback list; require supported parameters and deny providers
        # whose advertised data policies permit collection. Not a ZDR guarantee.
        return super().request({**payload,"provider":{"require_parameters":True,"data_collection":"deny","allow_fallbacks":False}})


def make_provider(name,env,*,show_provider_error=False):
    classes={"openai":OpenAIProvider,"openrouter":OpenRouterProvider}
    if name not in classes:raise EvidenceError("Unsupported API provider")
    cls=classes[name]
    return cls(env.get(cls.key_variable),show_provider_error=show_provider_error)


def model_selection(config,stage=None,provider=None,model=None,env=None):
    """Explicit CLI > stage settings > matching system settings > provider env."""
    env=env or {}
    analysis=config.get("analysis",{})
    execution=analysis.get("execution",{})
    default_provider=execution.get("provider","openai")
    preference=analysis.get("models",{}).get(stage,"inherit")
    if isinstance(preference,str):preference={"model":preference}
    stage_provider=preference.get("provider",default_provider)
    selected=provider or stage_provider
    if selected not in PROVIDERS:raise EvidenceError("Unsupported API provider")
    def explicit(value):return value if value and value!="inherit" else None
    selected_model=(explicit(model) or (explicit(preference.get("model")) if selected==stage_provider else None)
                    or (explicit(execution.get("model")) if selected==default_provider else None)
                    or explicit(env.get(selected.upper()+"_MODEL")))
    return selected,selected_model
