"""LLM providers with native tool calling.

Both talk plain HTTPS (httpx), so there is no SDK version to get wrong:
- GeminiProvider  -> Google Generative Language API (generateContent + function_declarations)
- OpenAIProvider  -> any OpenAI-compatible /chat/completions (OpenAI, Groq, OpenRouter, Ollama, LM Studio…)
"""
from __future__ import annotations

import json
from typing import Any, Callable

from .. import config
from .tools import TOOL_SCHEMAS, ToolRunner, to_json

MAX_STEPS = 5

PostFn = Callable[[str, dict, dict], tuple[int, dict]]


class LLMError(Exception):
    def __init__(self, message: str, hint: str = ""):
        super().__init__(message)
        self.hint = hint


def http_post(url: str, headers: dict, payload: dict) -> tuple[int, dict]:
    import httpx  # imported lazily so the rest of the app imports without it

    try:
        r = httpx.post(url, headers=headers, json=payload, timeout=config.LLM_TIMEOUT_SECONDS)
    except httpx.TimeoutException as exc:
        raise LLMError("The AI provider did not answer in time.", "Try again, or raise LLM_TIMEOUT_SECONDS.") from exc
    except httpx.HTTPError as exc:
        raise LLMError(f"Could not reach the AI provider: {exc}",
                       "Check the server's internet connection / proxy settings.") from exc
    try:
        data = r.json()
    except ValueError:
        data = {"raw": r.text[:500]}
    return r.status_code, data


def _explain_http_error(provider: str, status: int, data: dict) -> LLMError:
    err = data.get("error") if isinstance(data, dict) else None
    msg = (err.get("message") if isinstance(err, dict) else str(err or data))[:300]
    hints = {
        400: "Request rejected. If the message mentions the API key, the key is wrong.",
        401: "API key is invalid or missing.",
        403: "API key has no access to this model, or the API is not enabled for the project / region.",
        404: "Model name not found. Check GEMINI_MODEL / OPENAI_MODEL in backend/.env.",
        429: "Rate limit or free quota exhausted. Wait a minute or use another key/model.",
    }
    hint = hints.get(status, "Provider error. Try again in a moment.")
    if provider == "gemini" and status == 400 and "location" in msg.lower():
        hint = "Gemini API is not available from the server's region. Use LLM_PROVIDER=openai with Groq/OpenRouter."
    return LLMError(f"{provider} returned HTTP {status}: {msg}", hint)


# ---------------------------------------------------------------- Gemini

def _gemini_schema(schema: Any) -> Any:
    """Gemini wants upper-case OpenAPI types (OBJECT, STRING…)."""
    if isinstance(schema, dict):
        out = {}
        for k, v in schema.items():
            out[k] = v.upper() if k == "type" and isinstance(v, str) else _gemini_schema(v)
        return out
    if isinstance(schema, list):
        return [_gemini_schema(x) for x in schema]
    return schema


class GeminiProvider:
    name = "gemini"

    def __init__(self, api_key: str, model: str, post: PostFn = http_post):
        self.api_key, self.model, self.post = api_key, model, post
        self.url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"

    def run(self, system: str, history: list[dict], tools: ToolRunner) -> str:
        contents = [{"role": "model" if m["role"] == "assistant" else "user", "parts": [{"text": m["content"]}]}
                    for m in history]
        decls = [{"name": t["name"], "description": t["description"], "parameters": _gemini_schema(t["parameters"])}
                 for t in TOOL_SCHEMAS]
        for _ in range(MAX_STEPS):
            payload = {
                "system_instruction": {"parts": [{"text": system}]},
                "contents": contents,
                "tools": [{"function_declarations": decls}],
                "generationConfig": {"temperature": 0.4, "maxOutputTokens": 1500},
            }
            status, data = self.post(self.url, {"x-goog-api-key": self.api_key,
                                                "Content-Type": "application/json"}, payload)
            if status != 200:
                raise _explain_http_error("gemini", status, data)
            candidates = data.get("candidates") or []
            if not candidates:
                reason = (data.get("promptFeedback") or {}).get("blockReason", "no candidates")
                raise LLMError(f"Gemini returned no answer ({reason}).", "Rephrase the question.")
            content = candidates[0].get("content") or {"role": "model", "parts": []}
            parts = content.get("parts") or []
            calls = [p["functionCall"] for p in parts if "functionCall" in p]
            if not calls:
                text = "".join(p.get("text", "") for p in parts if not p.get("thought")).strip()
                if text:
                    return text
                raise LLMError("Gemini returned an empty answer "
                               f"(finishReason={candidates[0].get('finishReason')}).", "Try again.")
            # Keep the model turn exactly as returned (it can carry thought signatures that must be echoed back).
            content["role"] = "model"
            contents.append(content)
            responses = []
            for call in calls:
                result = tools.run(call.get("name", ""), call.get("args") or {})
                fr = {"name": call.get("name", ""), "response": {"result": json.loads(to_json(result))}}
                if call.get("id"):
                    fr["id"] = call["id"]
                responses.append({"functionResponse": fr})
            contents.append({"role": "user", "parts": responses})
        raise LLMError("The guide used too many steps without answering.", "Ask a more specific question.")


# ---------------------------------------------------------------- OpenAI-compatible

class OpenAIProvider:
    name = "openai"

    def __init__(self, api_key: str, model: str, base_url: str, post: PostFn = http_post):
        self.api_key, self.model, self.post = api_key, model, post
        self.url = f"{base_url}/chat/completions"

    def run(self, system: str, history: list[dict], tools: ToolRunner) -> str:
        messages: list[dict] = [{"role": "system", "content": system}] + [
            {"role": m["role"], "content": m["content"]} for m in history]
        specs = [{"type": "function", "function": t} for t in TOOL_SCHEMAS]
        headers = {"Content-Type": "application/json"}
        if self.api_key:
            headers["Authorization"] = f"Bearer {self.api_key}"
        for _ in range(MAX_STEPS):
            status, data = self.post(self.url, headers, {
                "model": self.model, "messages": messages, "tools": specs,
                "tool_choice": "auto", "temperature": 0.4, "max_tokens": 1500})
            if status != 200:
                raise _explain_http_error("openai", status, data)
            msg = ((data.get("choices") or [{}])[0]).get("message") or {}
            calls = msg.get("tool_calls") or []
            if not calls:
                text = (msg.get("content") or "").strip()
                if text:
                    return text
                raise LLMError("The model returned an empty answer.", "Try again.")
            messages.append({"role": "assistant", "content": msg.get("content") or "", "tool_calls": calls})
            for call in calls:
                fn = call.get("function") or {}
                try:
                    args = json.loads(fn.get("arguments") or "{}")
                except ValueError:
                    args = {}
                result = tools.run(fn.get("name", ""), args)
                messages.append({"role": "tool", "tool_call_id": call.get("id", ""), "content": to_json(result)})
        raise LLMError("The guide used too many steps without answering.", "Ask a more specific question.")


def build_provider(post: PostFn = http_post):
    """Pick the provider from env. Returns (provider_or_None, reason_if_none)."""
    p = config.LLM_PROVIDER
    if p in ("auto", "gemini") and config.GEMINI_API_KEY:
        return GeminiProvider(config.GEMINI_API_KEY, config.GEMINI_MODEL, post), ""
    if p in ("auto", "openai") and (config.OPENAI_API_KEY or "localhost" in config.OPENAI_BASE_URL
                                    or "ollama" in config.OPENAI_BASE_URL):
        return OpenAIProvider(config.OPENAI_API_KEY, config.OPENAI_MODEL, config.OPENAI_BASE_URL, post), ""
    if p == "gemini":
        return None, "GEMINI_API_KEY is not set in backend/.env"
    if p == "openai":
        return None, "OPENAI_API_KEY is not set in backend/.env"
    if p == "offline":
        return None, "LLM_PROVIDER=offline"
    return None, "No GEMINI_API_KEY or OPENAI_API_KEY in backend/.env"
