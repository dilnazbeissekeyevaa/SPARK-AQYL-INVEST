"""Run: cd backend && python -m pytest -q   (or: python tests/test_agent.py)
Covers the scanner, the offline guide and both LLM providers with a fake HTTP layer."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app import scanner  # noqa: E402
from app.agent import offline  # noqa: E402
from app.agent.providers import GeminiProvider, LLMError, OpenAIProvider  # noqa: E402
from app.agent.tools import ToolRunner  # noqa: E402

SCAM = ("Guaranteed 3% per day! Only 5 spots left, hurry. Send money to my Kaspi Gold card 4400... "
        "Invite friends and get 10% bonus. Details: https://super-profit-24.xyz")


def fake_lookup(q):
    return {"query": q, "found": "halyk" in q.lower(), "matches": [], "possible_clone_of": []}


def test_scanner_flags_scam():
    r = scanner.scan_offer(SCAM)
    ids = {f["id"] for f in r.flags}
    assert r.risk_level == "High"
    assert {"guaranteed_return", "pressure", "personal_card", "referral", "unrealistic_return",
            "suspicious_link"} <= ids


def test_scanner_russian():
    r = scanner.scan_offer("Гарантированный доход 30% в месяц, переводите на карту, приглашайте друзей")
    assert r.risk_level == "High"


def test_scanner_neutral_text():
    r = scanner.scan_offer("Bank deposit, 12% per year, insured by the deposit insurance fund.")
    assert r.risk_level == "Low"


def test_offline_answers():
    tools = ToolRunner(fake_lookup)
    text = offline.answer(SCAM, tools)
    assert "High" in text and "Offline" in text
    assert {"annualize_return", "scan_offer"} <= {t["tool"] for t in tools.trace}
    ru = offline.answer("Как распознать финансовую пирамиду?", ToolRunner(fake_lookup))
    assert "Aqyl Academy" in ru


def test_gemini_tool_loop():
    calls = []

    def post(url, headers, payload):
        calls.append(payload)
        assert headers["x-goog-api-key"] == "k"
        if len(calls) == 1:
            # declared schema types must be upper-case for Gemini
            assert payload["tools"][0]["function_declarations"][0]["parameters"]["type"] == "OBJECT"
            return 200, {"candidates": [{"content": {"role": "model", "parts": [
                {"functionCall": {"name": "annualize_return", "args": {"rate_percent": 3, "period": "day"}},
                 "thoughtSignature": "abc"}]}}]}
        last = payload["contents"][-1]["parts"][0]["functionResponse"]
        assert last["name"] == "annualize_return"
        assert payload["contents"][-2]["parts"][0]["thoughtSignature"] == "abc"  # echoed back
        return 200, {"candidates": [{"content": {"role": "model", "parts": [{"text": "That is a scam signal."}]}}]}

    tools = ToolRunner(fake_lookup)
    out = GeminiProvider("k", "gemini-2.5-flash", post).run("sys", [{"role": "user", "content": "3% a day?"}], tools)
    assert out == "That is a scam signal." and tools.trace[0]["tool"] == "annualize_return"


def test_gemini_error_hint():
    def post(url, headers, payload):
        return 400, {"error": {"message": "API key not valid. Please pass a valid API key."}}
    try:
        GeminiProvider("bad", "m", post).run("s", [{"role": "user", "content": "hi"}], ToolRunner(fake_lookup))
    except LLMError as e:
        assert "key" in e.hint.lower()
    else:
        raise AssertionError("expected LLMError")


def test_openai_tool_loop():
    n = {"i": 0}

    def post(url, headers, payload):
        n["i"] += 1
        if n["i"] == 1:
            return 200, {"choices": [{"message": {"content": None, "tool_calls": [
                {"id": "c1", "type": "function",
                 "function": {"name": "check_license", "arguments": '{"query": "Halyk Finance"}'}}]}}]}
        assert payload["messages"][-1]["role"] == "tool"
        return 200, {"choices": [{"message": {"content": "Found it."}}]}

    tools = ToolRunner(fake_lookup)
    out = OpenAIProvider("k", "gpt", "https://x/v1", post).run("s", [{"role": "user", "content": "?"}], tools)
    assert out == "Found it."


def test_fallback_to_offline(monkeypatch=None):
    from app import config
    from app.agent import core
    config.GEMINI_API_KEY, config.LLM_PROVIDER = "k", "auto"

    def post(url, headers, payload):
        return 429, {"error": {"message": "quota"}}
    r = core.run_agent("Is 5% per week realistic?", [], fake_lookup, post=post)
    assert r["mode"] == "offline" and r["notice"] and "quota" in r["notice"]["error"].lower()
    config.GEMINI_API_KEY = ""


if __name__ == "__main__":
    for name, fn in list(globals().items()):
        if name.startswith("test_"):
            fn()
            print("ok ", name)
