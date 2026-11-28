"use client";

import { useState } from "react";
import { api } from "@/lib/api";
import { openGuide } from "./AuthProvider";

const EXAMPLES = {
  "Telegram 'arbitrage' offer":
    "🔥 P2P arbitrage with guaranteed 3% per day! Only 7 spots left, hurry. Transfer to my Kaspi Gold card and invite friends for a 10% bonus. Join: https://t.me/profit_kz_24",
  "Пирамида (RU)":
    "Гарантированный доход 25% в месяц без риска! Лицензия не нужна, работаем через офшор. Приведи друга — получи бонус. Перевод на карту, успей до конца недели.",
  "Bank deposit":
    "Savings deposit at a second-tier bank: 12% per year, 12-month term, insured by the Kazakhstan Deposit Insurance Fund. Contract available at the branch.",
};

function levelSegments(level) {
  return level === "High" ? 5 : level === "Medium" ? 3 : 1;
}

export default function OfferCheck() {
  const [text, setText] = useState("");
  const [kind, setKind] = useState("investment");
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const [result, setResult] = useState(null);

  async function submit(e) {
    e.preventDefault();
    setError("");
    if (text.trim().length < 3) {
      setError("Paste the text of the offer first.");
      return;
    }
    setBusy(true);
    try {
      setResult(await api("/scan", { method: "POST", body: { text, kind } }));
    } catch (err) {
      setResult(null);
      setError(err.status === 502 ? "Cannot reach the server. Is the backend running?" : err.message);
    } finally {
      setBusy(false);
    }
  }

  const on = result ? levelSegments(result.risk_level) : 0;

  return (
    <section className="section" id="offer-check">
      <div className="container">
        <div className="section-head">
          <div>
            <p className="eyebrow">Start here</p>
            <h2>Look closer before <span className="it">you trust.</span></h2>
          </div>
          <p className="lead">Paste the text of an offer, advert or message. Aqyl scans it for known warning patterns and lists the questions to ask.</p>
        </div>

        <div className="check-grid">
          <form className="panel" onSubmit={submit}>
            <div className="field">
              <label className="field-label" htmlFor="offer">Offer text</label>
              <textarea id="offer" className="textarea" value={text} onChange={(e) => setText(e.target.value)}
                placeholder="e.g. Guaranteed 30% a month, transfer to my card…" maxLength={8000} />
            </div>
            <div className="examples">
              {Object.entries(EXAMPLES).map(([k, v]) => (
                <button type="button" className="chip" key={k} onClick={() => { setText(v); setResult(null); }}>{k}</button>
              ))}
            </div>
            <div className="field">
              <label className="field-label" htmlFor="kind">What are you looking at?</label>
              <select id="kind" className="select" value={kind} onChange={(e) => setKind(e.target.value)}>
                <option value="investment">Investment offer</option>
                <option value="crypto">Crypto / P2P / trading</option>
                <option value="job">Job or "earn online" offer</option>
                <option value="loan">Loan or credit offer</option>
                <option value="other">Something else</option>
              </select>
            </div>
            <button className="btn btn-ink" disabled={busy}>{busy ? "Scanning…" : "Scan for warning signs"}</button>
            <p className="fine">This is a text pattern check. It does not verify any company or query registries. Do not paste personal or account details.</p>
            {error && <p className="error">{error}</p>}

            {result && (
              <div className="result" aria-live="polite">
                <div className="result-head">
                  <b>Warning signs</b>
                  <span className={`badge ${result.risk_level}`}>{result.risk_level} · {result.risk_score}/100</span>
                </div>
                <div className="meter">{[0, 1, 2, 3, 4].map((i) => <i key={i} className={i < on ? "on" : ""} />)}</div>
                <div className="meter-legend"><span>Fewer</span><span>More</span></div>
                <p className="lead" style={{ marginTop: 12, fontSize: 14 }}>{result.summary}</p>

                {result.flags.map((f) => (
                  <div className="flag" key={f.id}>
                    <b>{f.title}</b>
                    <p>{f.why}</p>
                    {f.matched?.length > 0 && <p>Found: {f.matched.map((m) => <code key={m}>{m}</code>).reduce((a, b) => [a, " ", b])}</p>}
                  </div>
                ))}

                {result.license_checks?.some((c) => c.possible_clone_of?.length) && (
                  <>
                    <p className="subhead">Possible clone</p>
                    {result.license_checks.flatMap((c) => c.possible_clone_of).map((c) => (
                      <p className="fine" key={c.name}>Link resembles <b>{c.name}</b>, whose official site is {c.official_website}.</p>
                    ))}
                  </>
                )}

                <p className="subhead">Questions to ask before paying</p>
                <ol className="qlist">{result.questions.slice(0, 5).map((q) => <li key={q}>{q}</li>)}</ol>

                <button type="button" className="btn btn-outline" style={{ marginTop: 18, width: "100%" }}
                  onClick={() => openGuide(`Explain the risks in this offer in simple words and what I should check:\n\n${text}`)}>
                  Explain this with the AI guide
                </button>
              </div>
            )}
          </form>

          <div className="side-copy" style={{ paddingTop: 8 }}>
            <h3>Better decisions start with better questions.</h3>
            <p className="lead" style={{ marginBottom: 26 }}>Guaranteed returns? Pressure to pay quickly? Payments to a personal card? Learn to spot the details worth checking before you commit.</p>
            <a href="#learn" className="link-arrow">Learn about warning signs ↗</a>
          </div>
        </div>
      </div>
    </section>
  );
}
