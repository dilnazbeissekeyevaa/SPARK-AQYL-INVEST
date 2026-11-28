"""Rule-based offer scanner.

Looks for known warning patterns in the text of an offer, advert or message
(English, Russian and Kazakh keywords) and extracts promised returns.
It does NOT verify a company — that is what the license lookup is for.
"""
from __future__ import annotations

import re
from dataclasses import asdict, dataclass, field
from urllib.parse import urlparse


@dataclass
class Rule:
    id: str
    title: str
    weight: int
    patterns: list[str]
    why: str
    ask: str


RULES: list[Rule] = [
    Rule(
        "guaranteed_return", "Guaranteed or risk-free returns", 25,
        [r"guarantee", r"risk[- ]?free", r"no risk", r"zero risk", r"100\s*%\s*(safe|secure)",
         r"гарант", r"без риска", r"безрисков", r"никаких рисков", r"кепілд", r"тәуекелсіз"],
        "Real investments can lose value. Nobody can honestly guarantee a return on a risky asset.",
        "Who exactly guarantees the return, in writing, and what happens if they cannot pay?",
    ),
    Rule(
        "pressure", "Pressure to decide quickly", 15,
        [r"\btoday only\b", r"last (chance|spots?|places?)", r"limited (time|spots|places)", r"hurry",
         r"act now", r"only \d+ (spots|places|seats)", r"\b24 ?h", r"осталось \d+ мест", r"только сегодня",
         r"успей", r"срочно", r"последн(ий|ие) (шанс|мест)", r"ограничен", r"тек бүгін", r"асығыңыз"],
        "Urgency stops you from checking. Legitimate offers are still there tomorrow.",
        "Why can't I take a week to read the documents and check the license?",
    ),
    Rule(
        "personal_card", "Payment to a personal card or e-wallet", 25,
        [r"personal (card|account)", r"card number", r"transfer to (my|our) card", r"kaspi gold",
         r"на карту", r"перевод(ом)? на карт", r"номер карты", r"на личн", r"каспи голд", r"картаға"],
        "Licensed firms take money to a company account, not to a private person's card.",
        "What is the legal name of the company that receives the money and its bank account?",
    ),
    Rule(
        "referral", "Rewards for bringing in new people", 25,
        [r"refer(ral)?", r"invite (friends|people)", r"bring (a friend|friends)", r"downline", r"team bonus",
         r"multi-?level", r"пригласи", r"реферал", r"приведи друг", r"структур", r"бонус за друг",
         r"досыңды шақыр", r"шақыр"],
        "When income depends on recruiting, returns are paid from new deposits — the sign of a pyramid.",
        "Where does the profit come from if nobody new joins?",
    ),
    Rule(
        "crypto_unclear", "Crypto, P2P or 'arbitrage' with no clear source of profit", 10,
        [r"arbitrage", r"\bp2p\b", r"trading bot", r"crypto ?bot", r"usdt", r"mining pool", r"арбитраж",
         r"крипт", r"торговый бот", r"майнинг"],
        "These words are often used to make a vague scheme sound technical.",
        "What exactly is traded, by whom, and where can I see an audited report?",
    ),
    Rule(
        "no_license", "Says a license is not needed or avoids the question", 20,
        [r"no licen[cs]e (needed|required)", r"don'?t need (a )?licen", r"offshore", r"not regulated",
         r"без лицензии", r"лицензия не нужна", r"офшор", r"не регулир", r"лицензиясыз"],
        "Offering investments to the public in Kazakhstan requires an ARDFM or AFSA (AIFC) license.",
        "What is your license number, and which registry can I check it in?",
    ),
    Rule(
        "secrecy", "Asks you to keep it secret or move to private chat", 10,
        [r"keep (it|this) (secret|private|between us)", r"don'?t tell", r"write (me )?(in|on) (telegram|whatsapp)",
         r"dm me", r"никому не говори", r"пиши в (телеграм|ватсап|личк)", r"в личку", r"жеке хат"],
        "Scammers move people into private chats where nothing is on record.",
        "Can you send the full terms by official email from the company domain?",
    ),
    Rule(
        "celebrity", "Celebrity, bank or government 'endorsement'", 10,
        [r"endorsed by", r"approved by the (government|national bank)", r"as seen on", r"celebrity",
         r"одобрен(о)? (государством|нацбанком|правительством)", r"рекомендует (аким|министр)", r"звезд"],
        "Fake endorsements and edited videos of famous people are a common scam hook.",
        "Where is this endorsement published on the official source itself?",
    ),
    Rule(
        "passive_income", "Effortless 'passive income' promises", 10,
        [r"passive income", r"easy money", r"get rich", r"financial freedom", r"double your money",
         r"x2\b", r"пассивн(ый|ого) доход", r"легкие деньги", r"лёгкие деньги", r"удво", r"оңай ақша"],
        "High returns always come with high risk. 'Easy' is a sales word, not a property of an investment.",
        "What is the worst realistic outcome, and how much could I lose?",
    ),
    Rule(
        "upfront_fee", "Fee required to withdraw or 'unlock' money", 20,
        [r"withdrawal fee", r"unlock (your )?(funds|account)", r"pay (a )?(tax|fee) to withdraw", r"verification fee",
         r"комисси(я|ю) (за|для) вывод", r"оплатите налог", r"разблокир", r"страховой взнос"],
        "Being asked to pay more before you can withdraw is a classic sign the money is already gone.",
        "Why can't the fee be deducted from my balance?",
    ),
]

SUSPICIOUS_TLDS = {"xyz", "top", "club", "online", "site", "icu", "buzz", "live", "click", "work", "info", "vip", "shop"}
SHORTENERS = {"bit.ly", "tinyurl.com", "t.co", "cutt.ly", "goo.su", "clck.ru", "is.gd", "rb.gy"}
CHAT_HOSTS = {"t.me", "telegram.me", "wa.me", "chat.whatsapp.com"}

URL_RE = re.compile(r"(https?://[^\s]+|www\.[^\s]+|\b[a-z0-9-]+\.(?:kz|com|net|org|io|xyz|top|club|online|site|info|vip|ru|me|shop|live|click)\b[^\s]*)", re.I)
PERCENT_RE = re.compile(
    r"(\d+(?:[.,]\d+)?)\s*%\s*(?:per|in|a|/|в|за|на)?\s*"
    r"(day|daily|week|weekly|month|monthly|year|annual|annually|день|сутки|недел\w*|месяц\w*|мес|год\w*|ай|апта|жыл)?",
    re.I,
)
MULTIPLIER_RE = re.compile(r"\b(x\s?[2-9]|[2-9]\s?x|удво\w*|утро\w*|double|triple)\b", re.I)

PERIODS_PER_YEAR = {"day": 365, "week": 52, "month": 12, "year": 1}


def _period(word: str | None) -> str | None:
    if not word:
        return None
    w = word.lower()
    if w.startswith(("day", "daily", "ден", "сут", "кү")):
        return "day"
    if w.startswith(("week", "недел", "апта")):
        return "week"
    if w.startswith(("month", "мес", "ай")):
        return "month"
    if w.startswith(("year", "annual", "год", "жыл")):
        return "year"
    return None


def annualize(rate_percent: float, period: str) -> float:
    """Compound a per-period rate to a yearly rate, in percent."""
    n = PERIODS_PER_YEAR[period]
    try:
        return round(((1 + rate_percent / 100) ** n - 1) * 100, 1)
    except OverflowError:
        return float("inf")


def extract_returns(text: str) -> list[dict]:
    found = []
    for m in PERCENT_RE.finditer(text):
        rate = float(m.group(1).replace(",", "."))
        period = _period(m.group(2))
        item = {"text": m.group(0).strip(), "rate_percent": rate, "period": period}
        if period:
            yearly = annualize(rate, period)
            item["annual_percent"] = yearly if yearly != float("inf") else None
        found.append(item)
    return found


def analyse_urls(text: str) -> list[dict]:
    results = []
    for raw in URL_RE.findall(text):
        url = raw.rstrip(".,);")
        parsed = urlparse(url if "://" in url else "http://" + url)
        host = (parsed.hostname or "").lower().removeprefix("www.")
        if not host:
            continue
        notes = []
        tld = host.rsplit(".", 1)[-1]
        if re.fullmatch(r"\d+\.\d+\.\d+\.\d+", host):
            notes.append("Link points to a bare IP address, not a company domain.")
        if tld in SUSPICIOUS_TLDS:
            notes.append(f"'.{tld}' domains are cheap and frequently used for short-lived scam sites.")
        if host in SHORTENERS:
            notes.append("Shortened link hides the real destination.")
        if host in CHAT_HOSTS:
            notes.append("Leads to a messenger chat rather than an official website.")
        if host.count("-") >= 2 or re.search(r"\d{3,}", host):
            notes.append("Domain looks auto-generated or imitates another brand.")
        if parsed.scheme == "http" and "://" in url:
            notes.append("Link is not HTTPS.")
        results.append({"url": url, "host": host, "notes": notes})
    return results


@dataclass
class ScanResult:
    risk_level: str
    risk_score: int
    flags: list[dict] = field(default_factory=list)
    returns: list[dict] = field(default_factory=list)
    links: list[dict] = field(default_factory=list)
    questions: list[str] = field(default_factory=list)
    summary: str = ""
    disclaimer: str = ("This is a text pattern check. It does not verify any company or query registries. "
                       "Few flags does not mean an offer is safe.")

    def to_dict(self) -> dict:
        return asdict(self)


def scan_offer(text: str, kind: str = "investment") -> ScanResult:
    text = (text or "").strip()
    lower = text.lower()
    flags, score = [], 0

    for rule in RULES:
        hits = [m.group(0) for p in rule.patterns for m in [re.search(p, lower)] if m]
        if hits:
            flags.append({"id": rule.id, "title": rule.title, "weight": rule.weight,
                          "matched": sorted(set(hits))[:3], "why": rule.why, "ask": rule.ask})
            score += rule.weight

    returns = extract_returns(text)
    for r in returns:
        yearly = r.get("annual_percent")
        if r["period"] and (yearly is None or yearly > 40):
            shown = "astronomically high" if yearly is None else f"about {yearly:,.0f}% a year"
            flags.append({
                "id": "unrealistic_return", "title": "Unrealistic promised return", "weight": 25,
                "matched": [r["text"]],
                "why": (f"{r['rate_percent']}% per {r['period']} compounds to {shown}. "
                        "That is far above what bank deposits pay, and long-run stock market averages "
                        "have been around 7–10% a year."),
                "ask": "How has this return been achieved in past years, and where is the audited report?",
            })
            score += 25
            break
    if MULTIPLIER_RE.search(lower) and not any(f["id"] == "unrealistic_return" for f in flags):
        flags.append({"id": "unrealistic_return", "title": "Promise to multiply your money", "weight": 20,
                      "matched": [MULTIPLIER_RE.search(lower).group(0)],
                      "why": "Promises to double or triple money quickly are typical of pyramids.",
                      "ask": "What asset could realistically produce that, and what is the downside?"})
        score += 20

    links = analyse_urls(text)
    if any(link["notes"] for link in links):
        flags.append({"id": "suspicious_link", "title": "Suspicious link", "weight": 10,
                      "matched": [link["host"] for link in links if link["notes"]][:3],
                      "why": "; ".join(n for link in links for n in link["notes"])[:400],
                      "ask": "Is this the exact domain listed in the official AFSA / ARDFM registry?"})
        score += 10

    score = min(score, 100)
    level = "High" if score >= 50 else "Medium" if score >= 20 else "Low"

    questions = [f["ask"] for f in flags]
    questions += [
        "What is the company's exact legal name and BIN, and is it in the ARDFM or AFSA registry?",
        "Can I get the full contract before paying anything?",
    ]

    if not text:
        summary = "No text was provided."
    elif not flags:
        summary = ("No known warning patterns were found in this text. That is not proof of safety: "
                   "check the license and read the contract.")
    else:
        summary = (f"Found {len(flags)} warning sign{'s' if len(flags) != 1 else ''}: "
                   + ", ".join(f["title"].lower() for f in flags) + ".")
    if kind != "investment" and text:
        summary += f" (Checked as: {kind}.)"

    return ScanResult(level, score, flags, returns, links, list(dict.fromkeys(questions)), summary)
