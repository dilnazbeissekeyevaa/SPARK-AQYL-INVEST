"""Deterministic money calculators the AI guide calls as tools (LLMs are bad at arithmetic)."""
from __future__ import annotations

from .scanner import PERIODS_PER_YEAR, annualize


def compound_growth(principal: float, annual_rate_percent: float, years: float,
                    monthly_contribution: float = 0.0, inflation_percent: float = 0.0) -> dict:
    """Future value with monthly compounding and optional monthly top-ups."""
    if years <= 0 or years > 60:
        return {"error": "years must be between 0 and 60"}
    months = int(round(years * 12))
    r = annual_rate_percent / 100 / 12
    balance = float(principal)
    contributed = float(principal)
    yearly = []
    for m in range(1, months + 1):
        balance = balance * (1 + r) + monthly_contribution
        contributed += monthly_contribution
        if m % 12 == 0 or m == months:
            yearly.append({"year": round(m / 12, 2), "balance": round(balance, 2)})
    real = balance / ((1 + inflation_percent / 100) ** years) if inflation_percent else balance
    return {
        "final_balance": round(balance, 2),
        "total_contributed": round(contributed, 2),
        "growth": round(balance - contributed, 2),
        "final_balance_in_todays_money": round(real, 2),
        "inflation_percent_used": inflation_percent,
        "by_year": yearly[-10:],
    }


def annualize_return(rate_percent: float, period: str) -> dict:
    """Turn '2% per day' into the yearly figure it implies."""
    period = period.lower().rstrip("s")
    if period in ("daily",):
        period = "day"
    if period in ("weekly",):
        period = "week"
    if period in ("monthly",):
        period = "month"
    if period in ("annual", "yearly", "annually"):
        period = "year"
    if period not in PERIODS_PER_YEAR:
        return {"error": "period must be day, week, month or year"}
    yearly = annualize(rate_percent, period)
    simple = rate_percent * PERIODS_PER_YEAR[period]
    if yearly == float("inf") or yearly > 1e9:
        verdict = "Mathematically absurd — no real business can sustain this."
        yearly_out = None
    elif yearly > 100:
        verdict = "Far beyond any sustainable legitimate investment. Strong scam signal."
        yearly_out = yearly
    elif yearly > 40:
        verdict = "Very high. Only extremely risky assets can produce this, never 'guaranteed'."
        yearly_out = yearly
    else:
        verdict = "Within a range real (risky) investments can reach — still check the license and the contract."
        yearly_out = yearly
    return {"rate_percent": rate_percent, "period": period, "compounded_annual_percent": yearly_out,
            "simple_annual_percent": round(simple, 1), "verdict": verdict}


def pyramid_math(monthly_return_percent: float, months: int = 12) -> dict:
    """How many new investors a scheme needs if it pays old investors from new money."""
    months = max(1, min(int(months), 36))
    factor = (1 + monthly_return_percent / 100) ** months
    return {
        "monthly_return_percent": monthly_return_percent,
        "months": months,
        "money_owed_multiplier": round(factor, 2),
        "explanation": (f"Every 1,000,000 ₸ deposited must turn into {factor * 1_000_000:,.0f} ₸ after {months} months. "
                        "If there is no real business behind it, that money can only come from new depositors, "
                        "so the number of new people needed grows every month until it collapses."),
    }
