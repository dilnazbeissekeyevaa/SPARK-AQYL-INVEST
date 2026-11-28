"""Aqyl Academy lessons (served by /api/lessons and used by the AI guide)."""

LESSONS = [
    {
        "slug": "risk-and-return", "title": "Risk and return",
        "subtitle": "Why higher potential returns usually come with higher risk.",
        "body": "Every investment trades safety for potential return. A bank deposit is protected by the Kazakhstan "
                "Deposit Insurance Fund up to a limit and pays a modest, predictable rate. Shares can grow faster but "
                "can also fall 30–50% in a bad year. If someone offers high return and no risk at the same time, one "
                "of those two claims is false.",
        "takeaways": ["Ask 'what can go wrong?' before 'how much can I earn?'",
                      "Only invest money you will not need in the next few years.",
                      "'Guaranteed' and 'high return' together is a red flag."],
    },
    {
        "slug": "spotting-a-scam", "title": "Spotting a scam",
        "subtitle": "Red flags in investment offers.",
        "body": "Most investment scams share the same script: an unrealistically high fixed return, pressure to pay "
                "quickly, payment to a personal card, a move into Telegram or WhatsApp, bonuses for bringing friends, "
                "and fees to 'unlock' withdrawals. Any one of these deserves a pause; two or more is a strong signal.",
        "takeaways": ["Never pay to a personal card for an 'investment'.",
                      "Urgency is a tactic, not a feature.",
                      "If you can't withdraw without paying a fee, stop sending money."],
    },
    {
        "slug": "verifying-licenses", "title": "Verifying Financial Licenses in Kazakhstan (ARDFM & AFSA)",
        "subtitle": "How to verify brokers and funds in official registries.",
        "body": "Brokers, banks and investment funds working with the public in Kazakhstan need a license from the "
                "Agency for Regulation and Development of the Financial Market (ARDFM, finreg.kz) or, inside the "
                "Astana International Financial Centre, from the AFSA (public register: publicreg.myafsa.com). Search the "
                "exact legal name, check the license type covers what they offer you, and make sure the website "
                "and phone in the registry match the ones contacting you.",
        "takeaways": ["Search the exact legal name, not the brand.",
                      "Compare the website domain with the registry entry.",
                      "ARDFM also publishes a list of entities with signs of illegal activity."],
    },
    {
        "slug": "clone-firms", "title": "Clone Firms & Phishing Websites",
        "subtitle": "How scammers impersonate licensed brokers.",
        "body": "A clone firm copies the name, logo and even the license number of a real broker, but uses its own "
                "domain, phone and bank details. The license check passes, yet the money goes to criminals. Always "
                "contact the firm through details listed in the official registry, not through the ad.",
        "takeaways": ["A real license number can be stolen.",
                      "Check the domain letter by letter.",
                      "Call the firm using registry contacts to confirm."],
    },
    {
        "slug": "pyramids", "title": "Financial Pyramids vs. Legitimate Investing",
        "subtitle": "Why referral-driven returns inevitably collapse.",
        "body": "A pyramid pays early members with money from new members. Because promised returns compound, the "
                "scheme needs ever more newcomers; when recruitment slows, payouts stop. Organising a pyramid is a "
                "criminal offence in Kazakhstan, and late joiners usually lose most of their money.",
        "takeaways": ["Ask where the profit comes from if nobody new joins.",
                      "Referral bonuses are a structural warning sign.",
                      "Early payouts are bait, not proof."],
    },
    {
        "slug": "crypto-myths", "title": "Cryptocurrency, P2P & Arbitrage Myths",
        "subtitle": "Understanding volatility, custody, and regulatory rules in KZ.",
        "body": "Crypto prices can move tens of percent in days. 'Arbitrage' and 'P2P bots' that promise fixed daily "
                "profit are a common cover story for scams. In Kazakhstan, crypto exchanges serving the public must "
                "be licensed in the AIFC. Whoever holds the keys holds the coins — sending crypto to a 'manager' "
                "means giving it away.",
        "takeaways": ["Fixed daily crypto profit is a red flag.",
                      "Use only AIFC-licensed exchanges.",
                      "Never share seed phrases or let others 'manage' your wallet."],
    },
    {
        "slug": "diversification", "title": "Diversification",
        "subtitle": "Why putting everything in one basket is risky.",
        "body": "Spreading money across different assets, sectors and countries reduces the damage any one failure "
                "can do. Diversification does not remove market risk, but it protects you from losing everything "
                "because one company or one scheme fails.",
        "takeaways": ["No single investment should be able to ruin you.",
                      "Index funds are a simple way to diversify.",
                      "Diversifying across scams is not diversification."],
    },
    {
        "slug": "budgeting", "title": "Personal budgeting",
        "subtitle": "A foundation for financial resilience.",
        "body": "Before investing, know where your money goes. A simple rule of thumb is 50/30/20: about half on needs, "
                "30% on wants, 20% on savings and debt repayment. Track a month of spending first — most people "
                "find a few easy savings.",
        "takeaways": ["Track spending for one month.",
                      "Pay high-interest debt before investing.",
                      "Automate savings on payday."],
    },
    {
        "slug": "emergency-fund", "title": "Emergency fund",
        "subtitle": "Savings that keep you out of bad decisions.",
        "body": "An emergency fund of 3–6 months of essential expenses, kept in a deposit you can access, means a job "
                "loss or medical bill doesn't force you to sell investments at a loss or take an expensive loan. "
                "People with a cushion also feel less pressure to chase 'quick money' offers.",
        "takeaways": ["Target 3–6 months of essential costs.",
                      "Keep it liquid and separate.",
                      "Build it before taking investment risk."],
    },
    {
        "slug": "compound-growth", "title": "Inflation and compound growth",
        "subtitle": "How time, rates, and rising prices change your savings.",
        "body": "Compounding means earning returns on previous returns, so time matters more than the starting amount. "
                "Inflation works the other way: if prices rise 8% a year and your savings earn 5%, you lose buying "
                "power. Compare returns after inflation, not before.",
        "takeaways": ["Start early, even with small sums.",
                      "Real return = return minus inflation (roughly).",
                      "Ask the AI guide to run a compound calculation."],
    },
    {
        "slug": "fees", "title": "Fees, Commissions & Tax Impact",
        "subtitle": "How hidden costs quietly erode investment returns.",
        "body": "A 2% yearly fee sounds small, but over 20 years it can eat roughly a third of your final balance. "
                "Check brokerage commissions, fund management fees, currency conversion spreads and taxes on income "
                "before comparing returns.",
        "takeaways": ["Always compare returns after fees.",
                      "Ask for the full fee schedule in writing.",
                      "Low-cost index funds keep more money working for you."],
    },
    {
        "slug": "leverage", "title": "Leverage & Margin Trading Risks",
        "subtitle": "Why borrowed money magnifies losses faster than gains.",
        "body": "Leverage lets you trade with more money than you have. With 1:10 leverage a 10% price drop wipes out "
                "your whole deposit. Many 'forex' and 'CFD' offers aimed at beginners rely on high leverage, and most "
                "retail traders using it lose money.",
        "takeaways": ["Leverage multiplies losses as well as gains.",
                      "Beginners should avoid margin trading.",
                      "Be wary of 'account managers' who push leverage."],
    },
]


def find_lessons(query: str, limit: int = 3) -> list[dict]:
    import re
    stop = {"what", "how", "why", "the", "and", "is", "что", "как", "это", "такое", "почему", "про"}
    words = [w for w in re.findall(r"\w+", query.lower()) if len(w) > 3 and w not in stop]
    scored = []
    for lesson in LESSONS:
        hay = " ".join([lesson["title"], lesson["subtitle"], lesson["body"]]).lower()
        score = sum(hay.count(w) for w in words)
        if score:
            scored.append((score, lesson))
    scored.sort(key=lambda s: -s[0])
    return [l for _, l in scored[:limit]] or LESSONS[1:2]
