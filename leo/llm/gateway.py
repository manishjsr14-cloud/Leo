"""LLM gateway: local model first, Groq as the fallback (architecture section 6).

Fallback triggers (section 6.1): connection error, model not found, timeouts,
out of memory or other server errors, a reply that fails the schema twice,
and the user asking for the cloud. The desktop tier exists only in config.yaml
for now; this gateway never calls it. Every attempt is traced (llm_trace.py).

M2.3 fix: a first-token timeout falls back to Groq as before, and also starts
one background load of the local model (background_load.py) so a slow load is
never aborted; while it runs, turns go to Groq without starting new loads
(reason "model_loading").
"""

import logging
from typing import Any

import openai
from pydantic import BaseModel, ValidationError

from leo.config import LeoConfig, load_config, load_secrets
from leo.llm import background_load, clients
from leo.llm.clients import LLMTimeout, StreamResult
from leo.llm.llm_trace import llm_span, record_error, record_result

log = logging.getLogger("leo.llm")


class LLMUnavailable(Exception):
    """Neither the local model nor Groq could answer. `reason` is the short
    reason (e.g. "api_error", "rate_limited", "bad_output", "no_key")."""

    def __init__(self, message: str, reason: str = "unknown"):
        super().__init__(message)
        self.reason = reason


class LLMResult(BaseModel):
    """One answer from the gateway, with where it came from and what it cost."""

    text: str
    parsed: Any = None
    valid: bool = True
    provider: str
    model: str
    prompt_tokens: int | None
    completion_tokens: int | None
    first_token_s: float | None
    total_s: float
    thinking_seen: bool
    fallback_reason: str | None = None
    rejected: list[str] = []  # earlier replies to this request that failed the schema


# Turn a client error into a short fallback reason for the logs.
def fallback_reason(error: Exception) -> str:
    if isinstance(error, openai.APITimeoutError):
        return "first_token_timeout"  # nothing came back in time: possibly still loading
    if isinstance(error, LLMTimeout):
        return "timeout"
    if isinstance(error, openai.APIConnectionError):
        return "connection_error"
    if isinstance(error, openai.NotFoundError):
        return "model_not_found"
    if isinstance(error, openai.RateLimitError):
        return "rate_limited"  # 429 (Groq free tier), kept apart from api_error
    text = str(error).lower()
    if "out of memory" in text or "cuda" in text:
        return "out_of_memory"
    if isinstance(error, openai.APIStatusError) and error.status_code >= 500:
        return "server_error"
    return "api_error"


# Build a result from a stream, checking it against the schema if one was given.
def _to_result(
    stream: StreamResult, provider: str, model: str, output_model: type[BaseModel] | None
) -> LLMResult:
    parsed, valid = None, True
    if output_model is not None:
        try:
            parsed = output_model.model_validate_json(stream.text)
        except ValidationError:
            valid = False
    result = LLMResult(provider=provider, model=model, valid=valid, parsed=parsed, **vars(stream))
    log.info(
        "llm call provider=%s model=%s valid=%s prompt_tokens=%s completion_tokens=%s "
        "first_token_s=%s total_s=%.2f thinking_seen=%s",
        provider, model, valid, result.prompt_tokens, result.completion_tokens,
        result.first_token_s, result.total_s, result.thinking_seen,
    )
    return result


# Try the local model up to max_bad_outputs times. Returns the last result and,
# if the gateway should fall back, the reason.
def _ask_local(config: LeoConfig, client: Any, messages: list[dict], output_model):
    cfg = config.llm.primary
    result, rejected = None, []
    for attempt in range(1, cfg.max_bad_outputs + 1):
        with llm_span("ollama", cfg.model, messages, output_model, attempt) as (span, started):
            try:
                request = clients.ollama_request(cfg, messages, output_model)
                stream = clients.run_stream(client, request, cfg.total_timeout_s)
            except (openai.APIError, LLMTimeout) as error:
                record_error(span, fallback_reason(error))
                return result, fallback_reason(error)
            result = _to_result(stream, "ollama", cfg.model, output_model)
            result.rejected = list(rejected)
            record_result(span, started, result)
        if result.valid:
            return result, None
        rejected.append(result.text)
    return result, "bad_output"


# Ask Groq, up to max_bad_outputs times while the reply fails the schema (the
# same handling as local replies, Groq fix round). Returns the last result,
# valid or not, with the earlier rejected texts. Raises LLMUnavailable if the
# key is missing or a call fails.
def _ask_groq(config: LeoConfig, client: Any, messages: list[dict], output_model) -> LLMResult:
    cfg = config.llm.fallback
    if client is None:
        key = load_secrets().groq_api_key.get_secret_value()
        if not key:
            raise LLMUnavailable("GROQ_API_KEY is not set in .env", "no_key")
        client = clients.groq_client(cfg, key)
    rejected: list[str] = []
    for attempt in range(1, cfg.max_bad_outputs + 1):
        with llm_span("groq", cfg.model, messages, output_model, attempt) as (span, started):
            try:
                request = clients.groq_request(cfg, messages, output_model)
                stream = clients.run_stream(client, request, cfg.timeout_s)
            except (openai.APIError, LLMTimeout) as error:
                reason = fallback_reason(error)
                record_error(span, reason)
                raise LLMUnavailable(f"Groq failed: {reason}", reason) from error
            result = _to_result(stream, "groq", cfg.model, output_model)
            result.rejected = list(rejected)
            record_result(span, started, result)
        if result.valid:
            break
        rejected.append(result.text)
    return result


# Answer a chat: local model first; Groq if a trigger fires, force_cloud is set or
# a background load is running. If the Groq call fails, return the local result
# when there is one, else raise; a Groq reply that still fails the schema is
# returned as invalid, like a local one. load_client is the background load's client.
def chat(
    messages: list[dict],
    output_model: type[BaseModel] | None = None,
    force_cloud: bool = False,
    *,
    config: LeoConfig | None = None,
    local_client: Any = None,
    cloud_client: Any = None,
    load_client: Any = None,
) -> LLMResult:
    config = config or load_config()
    local, reason = None, "user_override"
    if not force_cloud and background_load.loading():
        reason = "model_loading"
    elif not force_cloud:
        local_client = local_client or clients.ollama_client(config.llm.primary)
        local, reason = _ask_local(config, local_client, messages, output_model)
        if reason is None:
            return local
        if reason == "first_token_timeout":
            background_load.start_load(config, load_client)
    log.warning("falling back to groq: reason=%s", reason)
    try:
        result = _ask_groq(config, cloud_client, messages, output_model)
    except LLMUnavailable as error:
        if local is not None:
            log.warning("groq failed, returning local result: %s", error)
            return local
        raise
    result.fallback_reason = reason
    return result

