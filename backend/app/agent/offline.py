"""Offline guide: used when no LLM key is configured or the provider fails.

It is not a language model. It routes the question to the same tools by simple
intent rules and formats the result, so the core scenario still works on stage.
"""
from __future__ import annotations

import re

from .tools import ToolRunner

CYR = re.compile(r"[а-яёәіңғүұқөһ]", re.I)
PCT_PERIOD = re.compile(
    r"(\d+(?:[.,]\d+)?)\s*%\s*(?:per|a|in|/|в|за)?\s*(day|daily|week|month|year|день|сутки|недел\w*|месяц\w*|мес|год\w*)",
    re.I)
DOMAIN = re.compile(r"\b([a-z0-9-]+\.(?:kz|com|net|org|io|xyz|top|club|online|site|info|vip|ru|global|me))\b", re.I)
OFFER_WORDS = re.compile(r"(guarantee|invest|profit|income|return|bonus|deposit|доход|гарант|инвест|прибыл|вклад|"
                         r"бонус|процент|заработ|табыс|пайда)", re.I)
LICENSE_WORDS = re.compile(r"(licen[cs]e?\w*|лиценз\w*|регистр\w*|registry|legit|настоящ\w*|"
                           r"проверь( компанию)?|check( the)?( company)?|тексер\w*)", re.I)
GROWTH_WORDS = re.compile(r"(compound|save|savings|grow|сложн|накоп|сбереж|вырастет|депозит)", re.I)

T = {
    "en": {
        "intro_scan": "I scanned the text for known warning patterns.",
        "risk": "Warning level: **{level}** ({score}/100).",
        "no_flags": "No known warning patterns were found. That is not proof of safety — check the license and read the contract.",
        "ask": "Questions to ask before paying:",
        "license_found": "**{name}** is in our local copy of the {reg} registry ({ltype}).",
        "license_not": "I could not find **{q}** in our local copy of the AFSA / ARDFM registries. That is a warning sign, but our copy may be incomplete.",
        "clone": "The domain looks similar to **{name}** (official site: {site}). It may be a clone firm.",
        "verify": "Confirm on the official registers: finreg.kz (ARDFM) and publicreg.myafsa.com (AFSA).",
        "annual": "{rate}% per {period} compounds to **{yearly}** a year. {verdict}",
        "absurd": "an astronomically large figure",
        "growth": "{p:,.0f} at {r}% a year for {y:g} years{c} grows to about **{fv:,.0f}** (you put in {tc:,.0f}).",
        "growth_c": " with {m:,.0f} added monthly",
        "lesson": "From Aqyl Academy — **{title}**: {body}",
        "footer": "_Offline mode: the AI model is not connected, so I answered with Aqyl's built-in tools. Education only, not investment advice._",
    },
    "ru": {
        "intro_scan": "Я проверила текст на известные признаки мошенничества.",
        "risk": "Уровень тревоги: **{level}** ({score}/100).",
        "no_flags": "Известных признаков не найдено. Это не гарантия безопасности — проверьте лицензию и прочитайте договор.",
        "ask": "Что спросить до оплаты:",
        "license_found": "**{name}** есть в нашей копии реестра {reg} ({ltype}).",
        "license_not": "Не нашла **{q}** в нашей копии реестров AFSA / АРРФР. Это тревожный знак, но копия может быть неполной.",
        "clone": "Домен похож на **{name}** (официальный сайт: {site}). Возможно, это клон.",
        "verify": "Проверьте в официальных реестрах: finreg.kz (АРРФР) и publicreg.myafsa.com (AFSA).",
        "annual": "{rate}% в {period} — это **{yearly}** годовых со сложным процентом. {verdict}",
        "absurd": "астрономическая сумма",
        "growth": "{p:,.0f} под {r}% годовых за {y:g} лет{c} вырастет примерно до **{fv:,.0f}** (вложено {tc:,.0f}).",
        "growth_c": " с пополнением {m:,.0f} в месяц",
        "lesson": "Из Aqyl Academy — **{title}**: {body}",
        "footer": "_Офлайн-режим: ИИ-модель не подключена, поэтому я ответила встроенными инструментами Aqyl. Это обучение, а не инвестиционный совет._",
    },
}
PERIOD_MAP = {"day": "day", "daily": "day", "день": "day", "сутки": "day", "week": "week", "month": "month",
              "year": "year"}
VERDICT_RU = {
    "Mathematically absurd": "Математически невозможно — ни один реальный бизнес такого не выдержит.",
    "Far beyond": "Намного выше любой устойчивой легальной доходности. Сильный признак мошенничества.",
    "Very high": "Очень много. Такое дают только очень рискованные активы и никогда «гарантированно».",
    "Within a range": "Реальные (рискованные) инвестиции могут столько дать — но всё равно проверьте лицензию и договор.",
}
PERIOD_RU = {"day": "день", "week": "неделю", "month": "месяц", "year": "год"}


def _period(word: str) -> str:
    w = word.lower()
    if w in PERIOD_MAP:
        return PERIOD_MAP[w]
    if w.startswith("недел"):
        return "week"
    if w.startswith("мес"):
        return "month"
    if w.startswith("год"):
        return "year"
    return "month"


def _verdict(v: str, lang: str) -> str:
    if lang == "ru":
        for k, ru in VERDICT_RU.items():
            if v.startswith(k):
                return ru
    return v


def answer(question: str, tools: ToolRunner) -> str:
    lang = "ru" if CYR.search(question) else "en"
    t = T[lang]
    q = question.strip()
    out: list[str] = []

    # 0. Savings growth with numbers
    nums = [float(x.replace(",", ".")) for x in re.findall(r"\d+(?:[.,]\d+)?", q.replace(" ", ""))]
    growth_done = False
    if GROWTH_WORDS.search(q) and len(nums) >= 3 and not PCT_PERIOD.search(q.replace("годовых", "")):
        p, r_, y = nums[0], nums[1], nums[2]
        mc = nums[3] if len(nums) > 3 else 0
        g = tools.run("compound_growth", {"principal": p, "annual_rate_percent": r_, "years": y,
                                          "monthly_contribution": mc})
        if "error" not in g:
            out.append(t["growth"].format(p=p, r=r_, y=y, c=t["growth_c"].format(m=mc) if mc else "",
                                          fv=g["final_balance"], tc=g["total_contributed"]))
            growth_done = True

    # 1. Promised % per period
    m = None if growth_done else PCT_PERIOD.search(q)
    if m:
        rate, period = float(m.group(1).replace(",", ".")), _period(m.group(2))
        r = tools.run("annualize_return", {"rate_percent": rate, "period": period})
        yearly = r.get("compounded_annual_percent")
        yearly_s = f"{yearly:,.0f}%" if yearly is not None else t["absurd"]
        out.append(t["annual"].format(rate=f"{rate:g}", period=PERIOD_RU[period] if lang == "ru" else period,
                                      yearly=yearly_s, verdict=_verdict(r.get("verdict", ""), lang)))

    # 2. Offer text -> scan
    if not growth_done and (len(q) > 80 or (OFFER_WORDS.search(q) and m)):
        s = tools.run("scan_offer", {"text": q})
        out.append(t["intro_scan"] + " " + t["risk"].format(level=s["risk_level"], score=s["risk_score"]))
        if s["flags"]:
            out += [f"- **{f['title']}** — {f['why']}" for f in s["flags"][:5]]
            out.append(t["ask"])
            out += [f"- {x}" for x in s["questions"][:3]]
        else:
            out.append(t["no_flags"])

    # 3. Company / domain -> license
    dm = DOMAIN.search(q)
    if not growth_done and (dm or (LICENSE_WORDS.search(q) and len(q) < 120)):
        query = dm.group(1) if dm else re.sub(LICENSE_WORDS, "", q).strip(" ?.!:«»\"")
        if query and (dm or len(query.split()) <= 4):
            lic = tools.run("check_license", {"query": query})
            if lic.get("found"):
                e = lic["matches"][0]
                out.append(t["license_found"].format(name=e["name"], reg=e["regulator"], ltype=e["license_type"]))
            else:
                out.append(t["license_not"].format(q=query[:60]))
                for c in lic.get("possible_clone_of", [])[:1]:
                    out.append(t["clone"].format(name=c["name"], site=c["official_website"]))
            out.append(t["verify"])

    # 5. Otherwise: teach
    if not out:
        les = tools.run("find_lesson", {"topic": q}).get("lessons", [])
        for l in les[:1]:
            out.append(t["lesson"].format(title=l["title"], body=l["summary"]))
            out += [f"- {x}" for x in l["takeaways"]]

    out.append("")
    out.append(t["footer"])
    return "\n".join(out)
