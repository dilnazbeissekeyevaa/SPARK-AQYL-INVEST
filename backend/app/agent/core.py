"""Agent entry point: picks the provider, runs the tool loop, falls back to offline mode on failure."""
from __future__ import annotations

import logging
from typing import Callable

from .. import config
from . import offline
from .prompts import SYSTEM_PROMPT
from .providers import LLMError, build_provider, http_post
from .tools import ToolRunner

log = logging.getLogger("aqyl.agent")


def provider_status() -> dict:
    provider, reason = build_provider()
    if provider is None:
        return {"mode": "offline", "provider": None, "model": None, "reason": reason}
    model = config.GEMINI_MODEL if provider.name == "gemini" else config.OPENAI_MODEL
    return {"mode": "llm", "provider": provider.name, "model": model, "reason": ""}


def run_agent(question: str, history: list[dict], license_lookup: Callable[[str], dict],
              post=http_post) -> dict:
    """history: previous turns [{role: user|assistant, content}] (oldest first), without the new question."""
    tools = ToolRunner(license_lookup)
    provider, reason = build_provider(post)
    notice = None
    if provider is not None:
        try:
            convo = [m for m in history if m.get("content")][-12:] + [{"role": "user", "content": question}]
            text = provider.run(SYSTEM_PROMPT, convo, tools)
            return {"reply": text, "mode": "llm", "provider": provider.name, "tools": tools.trace, "notice": None}
        except LLMError as exc:
            log.warning("LLM failed, falling back to offline mode: %s", exc)
            notice = {"error": str(exc), "hint": exc.hint}
            tools = ToolRunner(license_lookup)  # fresh trace for the fallback answer
        except Exception as exc:  # pragma: no cover - unexpected bug in provider code
            log.exception("Unexpected LLM error")
            notice = {"error": f"Unexpected error: {exc}", "hint": "See backend logs."}
            tools = ToolRunner(license_lookup)
    else:
        notice = {"error": reason, "hint": "Add a key to backend/.env and restart the backend (see README)."}

    text = offline.answer(question, tools)
    return {"reply": text, "mode": "offline", "provider": None, "tools": tools.trace, "notice": notice}
