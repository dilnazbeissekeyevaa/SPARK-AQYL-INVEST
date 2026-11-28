"use client";

import { useEffect, useState } from "react";
import { api } from "@/lib/api";
import { openGuide } from "./AuthProvider";
import { Bars, Book, Chat, Search, Shield, Trend } from "./Icons";
import { FALLBACK_LESSONS } from "@/lib/lessons";

export function Hero() {
  return (
    <section className="hero">
      <div className="container hero-grid">
        <div>
          <p className="eyebrow">Financial clarity starts here</p>
          <h1>Question the offer.<span className="it">Protect your future.</span></h1>
          <p className="lead">Paste an investment offer, spot the warning signs, and ask an AI guide to explain the risks in plain language.</p>
          <div className="hero-cta">
            <a href="#offer-check" className="btn btn-primary">Check an offer</a>
            <a href="#how-it-works" className="btn btn-ghost">How it works ↓</a>
          </div>
          <div className="trust">
            <span className="trust-icon"><Shield /></span>
            <div><b>Understand first. Decide second.</b><small>Education, not investment advice</small></div>
          </div>
        </div>
        <div className="hero-art" aria-hidden="true">
          <span className="ring" style={{ width: 380, height: 300, left: "4%", top: -10 }} />
          <span className="ring" style={{ width: 300, height: 240, left: "14%", top: 30 }} />
          <div className="offer-card">
            <div className="top"><span>OFFER OVERVIEW</span><span>•••</span></div>
            <div className="company">
              <span className="mono">N</span>
              <div><b>Northstar Capital</b><small>Illustrative example</small></div>
              <span className="tag">SAMPLE</span>
            </div>
            <div className="meter-legend" style={{ fontSize: 12.5, color: "#0d1b33", fontWeight: 600 }}>
              <span>Warning signs</span><span style={{ fontWeight: 400, color: "#6b7890", fontSize: 10.5 }}>Illustration</span>
            </div>
            <div className="meter">{[0, 1, 2, 3, 4].map((i) => <i key={i} className="on" />)}</div>
            <div className="meter-legend"><span>Fewer</span><span>More</span></div>
            <div className="note">This is a sample layout, not an analysis of a real company.</div>
          </div>
          <div className="look-closer">
            <span className="check">✓</span>
            <div><b>Look closer</b><small>at the details that matter</small></div>
          </div>
          <span className="hero-caption">Know where your money is going.</span>
        </div>
      </div>
    </section>
  );
}

export function Steps() {
  const steps = [
    { n: 1, icon: <Search />, t: "Explore the offer", d: "Gather the company name, website and the exact wording of the offer. Start with what you already know." },
    { n: 2, icon: <Shield />, t: "Understand the risks", d: "Scan the promises, the transparency of the terms and what needs further checking." },
    { n: 3, icon: <Trend />, t: "Choose your next step", d: "Ask the AI guide, read a lesson, or take your questions to a licensed professional." },
  ];
  return (
    <section className="section mid" id="how-it-works">
      <div className="container">
        <div className="section-head">
          <div>
            <p className="eyebrow">A clearer approach</p>
            <h2>Three steps toward a <span className="it">clearer decision.</span></h2>
          </div>
          <p className="lead">Useful tools in one place, so you can approach financial decisions with your eyes open.</p>
        </div>
        <div className="cards3">
          {steps.map((s) => (
            <div className="step" key={s.n}>
              <div className="step-top"><span>Step {s.n}</span><span className="icon-circle">{s.icon}</span></div>
              <h3>{s.t}</h3>
              <p>{s.d}</p>
            </div>
          ))}
        </div>
      </div>
    </section>
  );
}

export function Tools() {
  return (
    <section className="section">
      <div className="container">
        <div className="section-head">
          <div>
            <p className="eyebrow">Tools for you</p>
            <h2>Money benefits from <span className="it">understanding.</span></h2>
          </div>
          <p className="lead">Aqyl is not a promise of quick profits. It is knowledge and support to help you make more informed decisions.</p>
        </div>
        <div className="cards3">
          <div className="tool featured">
            <span className="icon-circle"><Bars /></span>
            <h3>Offer scan</h3>
            <p>Paste an offer and see guaranteed-return claims, pressure tactics and unrealistic percentages flagged.</p>
            <a href="#offer-check">Scan an offer ↗</a>
          </div>
          <div className="tool">
            <span className="icon-circle"><Book /></span>
            <h3>Academy</h3>
            <p>Short lessons on risk, scams, diversification, budgeting, emergency savings and compound growth.</p>
            <a href="#learn">Read the lessons ↗</a>
          </div>
          <div className="tool">
            <span className="icon-circle"><Chat /></span>
            <h3>AI guide</h3>
            <p>Ask in plain words. The guide runs real calculators and scans, and explains the result in your language.</p>
            <button className="linkish" onClick={() => openGuide()}>Open the guide ↗</button>
          </div>
        </div>
      </div>
    </section>
  );
}

export function Academy() {
  const [lessons, setLessons] = useState(FALLBACK_LESSONS);
  const [open, setOpen] = useState(null);
  useEffect(() => {
    api("/lessons").then((l) => Array.isArray(l) && l.length && setLessons(l)).catch(() => {});
  }, []);
  return (
    <section className="section darker" id="learn">
      <div className="container academy-grid">
        <div className="sticky">
          <p className="eyebrow">Aqyl Academy</p>
          <h2>Knowledge is an <span className="it" style={{ display: "block" }}>asset.</span></h2>
          <p className="lead" style={{ marginTop: 22, maxWidth: 340 }}>Explore financial concepts at your own pace. Clear language, practical examples, no jargon.</p>
        </div>
        <div className="accordion">
          {lessons.map((l, i) => (
            <div className={`acc-item ${open === i ? "open" : ""}`} key={l.slug}>
              <button className="acc-btn" onClick={() => setOpen(open === i ? null : i)} aria-expanded={open === i}>
                <span className="acc-num">{String(i + 1).padStart(2, "0")}</span>
                <span className="acc-title">{l.title}<span className="acc-sub">{l.subtitle}</span></span>
                <span className="acc-plus">+</span>
              </button>
              {open === i && (
                <div className="acc-body">
                  {l.body}
                  {l.takeaways?.length > 0 && <ul>{l.takeaways.map((t) => <li key={t}>{t}</li>)}</ul>}
                  <button className="linkish" onClick={() => openGuide(`Explain "${l.title}" with a simple example.`)}>Ask the AI guide about this ↗</button>
                </div>
              )}
            </div>
          ))}
        </div>
      </div>
    </section>
  );
}

export function Plans() {
  const [email, setEmail] = useState("");
  const [state, setState] = useState({ ok: false, error: "" });
  async function join(e) {
    e.preventDefault();
    setState({ ok: false, error: "" });
    try {
      await api("/waitlist", { method: "POST", body: { email } });
      setState({ ok: true, error: "" });
      setEmail("");
    } catch (err) {
      setState({ ok: false, error: err.message });
    }
  }
  return (
    <section className="section" id="plans">
      <div className="container">
        <div className="section-head">
          <div>
            <p className="eyebrow">Simple and transparent</p>
            <h2>Start for free. <span className="it">Grow at your own pace.</span></h2>
          </div>
          <p className="lead">Free is available now. Plus is not on sale yet: join the waitlist and we will email you when it exists.</p>
        </div>
        <div className="plans">
          <div className="plan">
            <p className="eyebrow">Free</p>
            <h3>Essentials</h3>
            <p className="desc">A thoughtful starting point for learning about investing.</p>
            <div className="price">0 <small>₸ / forever</small></div>
            <ul className="ticks">
              <li>Offer scan and Academy lessons</li>
              <li>AI guide with a daily message limit</li>
              <li>Higher limit and scan history with a free account</li>
            </ul>
            <a href="/signup" className="btn btn-outline">Create a free account</a>
          </div>
          <div className="plan plus">
            <p className="eyebrow">Coming later</p>
            <h3>Plus</h3>
            <p className="desc">For people who want to explore offers in more depth.</p>
            <div className="price" style={{ borderColor: "#cdd9ee" }}>Not priced yet</div>
            <ul className="ticks">
              <li>Saved offer history and comparisons</li>
              <li>Question templates for professionals</li>
              <li>Higher AI limits</li>
            </ul>
            <form onSubmit={join}>
              <input className="input" type="email" required placeholder="you@example.com" value={email} onChange={(e) => setEmail(e.target.value)} />
              <button className="btn btn-primary">Join the Plus waitlist</button>
              {state.ok && <span className="ok">You're on the list. Thank you!</span>}
              {state.error && <span className="error">{state.error}</span>}
            </form>
          </div>
        </div>
      </div>
    </section>
  );
}

export function Numbers() {
  const [s, setS] = useState(null);
  useEffect(() => {
    api("/stats").then(setS).catch(() => setS(null));
  }, []);
  const items = [
    [s?.offers_scanned, "offers scanned"],
    [s?.questions_asked, "questions asked to the AI guide"],
    [s?.accounts, "registered accounts"],
    [s?.lessons ?? 12, "Academy lessons"],
  ];
  return (
    <section className="section dark" id="numbers">
      <div className="container">
        <p className="eyebrow">Transparency matters</p>
        <h2>Aqyl <span className="it">in numbers.</span></h2>
        <p className="lead" style={{ marginTop: 14, maxWidth: 560 }}>Counted live from the platform's own database. Early numbers are small, and that is what they are.</p>
        <div className="numbers">
          {items.map(([v, label]) => (
            <div key={label}><b>{v ?? "—"}</b><span>{label}</span></div>
          ))}
        </div>
      </div>
    </section>
  );
}

const FAQ = [
  ["Is this investment advice?", "No. Aqyl explains risks and warning signs so you can ask better questions. It never tells you to buy or sell anything. For personal advice, talk to a licensed professional."],
  ["Does the offer scan verify companies?", "The scan only checks the wording of the offer for known warning patterns. The AI guide can also look a company up in our copy of the AFSA and ARDFM registries, but always confirm on the official registers (finreg.kz and publicreg.myafsa.com)."],
  ["What can the AI guide do?", "It answers money questions in Kazakh, Russian or English and uses real tools: the offer scanner, the license lookup, return and compound-growth calculators and the Academy lessons. It explains the results in plain language."],
  ["What data do you store?", "Scans and chat messages are stored to count usage and, if you have an account, to show your history. Don't paste card numbers, passwords or ID numbers. Chat messages are sent to the AI provider to generate answers."],
  ["Is Plus a paid subscription?", "Not yet. Plus is not on sale. You can join the waitlist and we will email you when it is ready."],
];

export function Faq() {
  const [open, setOpen] = useState(null);
  return (
    <section className="section light">
      <div className="container faq-grid">
        <div>
          <p className="eyebrow">Good to know</p>
          <h2>Questions <span className="it">that matter.</span></h2>
          <p className="lead" style={{ marginTop: 22, maxWidth: 300 }}>Transparency matters, including what the product can and cannot do.</p>
        </div>
        <div className="accordion">
          {FAQ.map(([q, a], i) => (
            <div className={`acc-item ${open === i ? "open" : ""}`} key={q}>
              <button className="acc-btn" onClick={() => setOpen(open === i ? null : i)} aria-expanded={open === i}>
                <span className="acc-title">{q}</span>
                <span className="acc-plus">+</span>
              </button>
              {open === i && <div className="acc-body">{a}</div>}
            </div>
          ))}
        </div>
      </div>
    </section>
  );
}

export function Cta() {
  return (
    <section className="darker cta">
      <div className="container">
        <p className="eyebrow">Aqyl Invest</p>
        <h2>Think about your future. <span className="it">Start with clarity.</span></h2>
        <p>Financial confidence starts with asking the right questions.</p>
        <button className="btn btn-primary" onClick={() => openGuide()}>Ask your first question</button>
      </div>
    </section>
  );
}

export function Footer() {
  return (
    <footer className="footer">
      <div className="container footer-inner">
        <span>Aqyl Invest · Supernova team</span>
        <span>Clearer thinking for your financial future</span>
        <span>© {new Date().getFullYear()} · Education, not investment advice</span>
      </div>
    </footer>
  );
}
