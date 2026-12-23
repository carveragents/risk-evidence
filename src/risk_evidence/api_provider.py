"""Bounded provider interface and OpenAI Responses transport (no SDK required)."""
import json
import os
import re
from pathlib import Path
from urllib import request, error
from .contracts import EvidenceError, canonical
from .inventory import within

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


class OpenAIProvider:
    name = "openai"
    label = "OpenAI"
    base_url = "https://api.openai.com/v1/"
    key_variable = "OPENAI_API_KEY"

    def __init__(self, api_key, timeout=180):
        if not api_key:
            raise EvidenceError(f"{self.key_variable} missing; set it in the environment or an operator .env")
        if any(c.isspace() for c in api_key):
            raise EvidenceError(f"Invalid {self.key_variable}")
        self._key = api_key
        self.timeout = timeout
        self.opener = request.build_opener(NoRedirect())

    def request(self,payload):
        return self._call("responses", payload, model=payload.get("model"))

    def models(self):
        data=self._call("models")
        return sorted({x["id"] for x in data.get("data",[]) if isinstance(x,dict) and isinstance(x.get("id"),str)})

    def _call(self,endpoint,payload=None,model=None):
        req = request.Request(self.base_url+endpoint, data=canonical(payload) if payload is not None else None,
                              headers={"Authorization": "Bearer " + self._key, "Content-Type": "application/json"}, method="POST" if payload is not None else "GET")
        try:
            with self.opener.open(req, timeout=self.timeout) as response:
                raw = response.read(20_000_001)
            if len(raw) > 20_000_000:
                raise EvidenceError("Provider response exceeded size limit")
            obj = json.loads(raw)
        except error.HTTPError as exc:
            # Never print the raw body or arbitrary provider error strings.
            try:code=json.loads(exc.read(65536)).get("error",{}).get("code")
            except (ValueError,TypeError,AttributeError,OSError):code=None
            finally:exc.close()
            detail={"model_not_found":"Requested model does not exist or is not accessible to this API project; run risk-evidence models and select an available model.","invalid_api_key":"API key rejected; check your credential source.","insufficient_quota":"API project quota or billing limit exceeded.","rate_limit_exceeded":"Provider rate limit exceeded."}.get(code, "") if isinstance(code,str) else ""
            if not detail and exc.code==404:detail="Model or API endpoint unavailable; run risk-evidence models to verify model access."
            suffix=f" ({code})" if isinstance(code,str) and code in {"model_not_found","invalid_api_key","insufficient_quota","rate_limit_exceeded"} else ""
            # Model is operator-controlled; print only normal model-ID characters.
            selected=f" for model {model}" if isinstance(model,str) and re.fullmatch(r"[A-Za-z0-9_./:-]{1,150}",model) else ""
            raise EvidenceError(f"{self.label} API returned HTTP {exc.code}{suffix}{selected}. {detail}".strip()+" No draft was accepted.") from None
        except (error.URLError, TimeoutError, OSError, ValueError):
            raise EvidenceError(f"{self.label} request failed or returned invalid JSON; no draft was accepted") from None
        if not isinstance(obj, dict):
            raise EvidenceError(f"Invalid {self.label} response")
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


def make_provider(name,env):
    classes={"openai":OpenAIProvider,"openrouter":OpenRouterProvider}
    if name not in classes:raise EvidenceError("Unsupported API provider")
    cls=classes[name]
    return cls(env.get(cls.key_variable))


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
