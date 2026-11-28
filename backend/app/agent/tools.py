"""Tools the AI guide can call. Schemas are plain JSON Schema (lower-case types);
providers convert them to their own format."""
from __future__ import annotations

import json
from typing import Any, Callable

from .. import calculators, lessons, scanner

TOOL_SCHEMAS: list[dict] = [
    {
        "name": "scan_offer",
        "description": "Scan the text of an investment offer, advert or message for known scam warning patterns "
                       "(guaranteed returns, pressure, personal-card payments, referral bonuses, suspicious links, "
                       "unrealistic percentages). Use whenever the user pastes or describes an offer.",
        "parameters": {
            "type": "object",
            "properties": {
                "text": {"type": "string", "description": "The offer text, as complete as possible."},
                "kind": {"type": "string", "description": "investment, job, crypto, loan or other"},
            },
            "required": ["text"],
        },
    },
    {
        "name": "check_license",
        "description": "Look up a company name or website in Aqyl's local copy of the AFSA (AIFC) and ARDFM "
                       "license registries. Also detects domains that imitate a licensed firm.",
        "parameters": {
            "type": "object",
            "properties": {"query": {"type": "string", "description": "Company legal name or website domain."}},
            "required": ["query"],
        },
    },
    {
        "name": "annualize_return",
        "description": "Convert a promised return per day/week/month into the yearly return it implies, "
                       "with a plausibility verdict.",
        "parameters": {
            "type": "object",
            "properties": {
                "rate_percent": {"type": "number", "description": "e.g. 2 for '2%'"},
                "period": {"type": "string", "enum": ["day", "week", "month", "year"]},
            },
            "required": ["rate_percent", "period"],
        },
    },
    {
        "name": "compound_growth",
        "description": "Calculate how savings grow with compound interest, optional monthly top-ups, and the "
                       "result in today's money after inflation.",
        "parameters": {
            "type": "object",
            "properties": {
                "principal": {"type": "number", "description": "Starting amount"},
                "annual_rate_percent": {"type": "number"},
                "years": {"type": "number"},
                "monthly_contribution": {"type": "number"},
                "inflation_percent": {"type": "number"},
            },
            "required": ["principal", "annual_rate_percent", "years"],
        },
    },
    {
        "name": "pyramid_math",
        "description": "Show why a scheme paying a fixed monthly return from new deposits must collapse.",
        "parameters": {
            "type": "object",
            "properties": {
                "monthly_return_percent": {"type": "number"},
                "months": {"type": "integer"},
            },
            "required": ["monthly_return_percent"],
        },
    },
    {
        "name": "find_lesson",
        "description": "Find Aqyl Academy lessons on a topic (risk, scams, licenses, clone firms, pyramids, crypto, "
                       "diversification, budgeting, emergency fund, inflation, fees, leverage).",
        "parameters": {
            "type": "object",
            "properties": {"topic": {"type": "string"}},
            "required": ["topic"],
        },
    },
]

TOOL_LABELS = {
    "scan_offer": "Scanned the offer",
    "check_license": "Checked the license registry",
    "annualize_return": "Calculated the yearly return",
    "compound_growth": "Ran a compound-growth calculation",
    "pyramid_math": "Ran the pyramid math",
    "find_lesson": "Looked up Academy lessons",
}


class ToolRunner:
    """Executes tool calls; `license_lookup` is injected so tools work with or without a DB session."""

    def __init__(self, license_lookup: Callable[[str], dict]):
        self._license_lookup = license_lookup
        self.trace: list[dict] = []

    def run(self, name: str, args: dict[str, Any] | None) -> dict:
        args = dict(args or {})
        try:
            result = self._dispatch(name, args)
        except Exception as exc:  # a tool error must never kill the conversation
            result = {"error": f"{type(exc).__name__}: {exc}"}
        self.trace.append({"tool": name, "label": TOOL_LABELS.get(name, name), "args": _short(args),
                           "ok": "error" not in result})
        return result

    def _dispatch(self, name: str, a: dict) -> dict:
        if name == "scan_offer":
            return scanner.scan_offer(str(a.get("text", "")), str(a.get("kind") or "investment")).to_dict()
        if name == "check_license":
            return self._license_lookup(str(a.get("query", "")))
        if name == "annualize_return":
            return calculators.annualize_return(float(a["rate_percent"]), str(a.get("period", "month")))
        if name == "compound_growth":
            return calculators.compound_growth(
                float(a["principal"]), float(a["annual_rate_percent"]), float(a["years"]),
                float(a.get("monthly_contribution") or 0), float(a.get("inflation_percent") or 0))
        if name == "pyramid_math":
            return calculators.pyramid_math(float(a["monthly_return_percent"]), int(a.get("months") or 12))
        if name == "find_lesson":
            found = lessons.find_lessons(str(a.get("topic", "")))
            return {"lessons": [{"title": l["title"], "summary": l["body"], "takeaways": l["takeaways"]}
                                for l in found]}
        return {"error": f"unknown tool {name}"}


def _short(args: dict) -> dict:
    out = {}
    for k, v in args.items():
        s = v if not isinstance(v, str) else (v[:80] + "…" if len(v) > 80 else v)
        out[k] = s
    return out


def to_json(result: dict) -> str:
    return json.dumps(result, ensure_ascii=False, default=str)[:6000]
