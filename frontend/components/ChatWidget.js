"use client";

import { useCallback, useEffect, useRef, useState } from "react";
import { api } from "@/lib/api";
import Markdown from "./Markdown";
import { Spark } from "./Icons";

const GREETING =
  "Hi! I'm the Aqyl guide. I can explain financial risks, scan an offer for warning signs, check a company in the license registry and run simple calculations. I can't give personal investment advice. You can write in Kazakh, Russian or English.";

const SUGGESTIONS = [
  "How do I spot an investment scam?",
  "They promise 3% per day. Is that realistic?",
  "Проверь лицензию halykfinance-invest.xyz",
  "If I save 20,000 ₸ a month at 14% for 5 years, how much will I have?",
];

function sessionId() {
  try {
    let id = localStorage.getItem("aqyl_chat_session");
    if (!id) {
      id = (crypto.randomUUID?.() || String(Date.now()) + Math.random()).replace(/-/g, "");
      localStorage.setItem("aqyl_chat_session", id);
    }
    return id;
  } catch {
    return undefined;
  }
}

function StatusLine({ status }) {
  if (!status) return <div className="chat-status"><span className="dot" />Connecting…</div>;
  if (status.down)
    return <div className="chat-status"><span className="dot bad" />Backend not reachable — start the API server</div>;
  if (status.mode === "llm")
    return (
      <div className="chat-status">
        <span className="dot ok" />AI connected · {status.provider === "gemini" ? "Google Gemini" : "LLM"} ({status.model})
      </div>
    );
  return (
    <div className="chat-status" title={status.reason}>
      <span className="dot warn" />Offline mode: built-in tools only ({status.reason})
    </div>
  );
}

export default function ChatWidget() {
  const [open, setOpen] = useState(false);
  const [status, setStatus] = useState(null);
  const [messages, setMessages] = useState([{ role: "bot", text: GREETING }]);
  const [input, setInput] = useState("");
  const [busy, setBusy] = useState(false);
  const bodyRef = useRef(null);
  const inputRef = useRef(null);
  const sidRef = useRef(undefined);

  const refreshStatus = useCallback(() => {
    api("/chat/status")
      .then(setStatus)
      .catch(() => setStatus({ down: true }));
  }, []);

  useEffect(() => {
    sidRef.current = sessionId();
  }, []);

  useEffect(() => {
    if (open) {
      refreshStatus();
      setTimeout(() => inputRef.current?.focus(), 50);
    }
  }, [open, refreshStatus]);

  useEffect(() => {
    bodyRef.current?.scrollTo({ top: bodyRef.current.scrollHeight, behavior: "smooth" });
  }, [messages, busy]);

  const send = useCallback(
    async (text) => {
      const message = (text ?? "").trim();
      if (!message || busy) return;
      setMessages((m) => [...m, { role: "user", text: message }]);
      setInput("");
      setBusy(true);
      try {
        const res = await api("/chat", { method: "POST", body: { message, session_id: sidRef.current } });
        if (res.session_id) sidRef.current = res.session_id;
        setMessages((m) => [...m, { role: "bot", text: res.reply, tools: res.tools, notice: res.notice, mode: res.mode }]);
        setStatus((s) => (s && !s.down ? { ...s, mode: res.mode === "llm" ? "llm" : s.mode } : s));
      } catch (e) {
        const text =
          e.code === "BACKEND_DOWN" || e.status === 502
            ? "Cannot reach the backend. Start it with `uvicorn app.main:app --reload` in the backend folder (or `docker compose up`)."
            : e.message;
        setMessages((m) => [...m, { role: "err", text }]);
        if (e.status === 502) setStatus({ down: true });
      } finally {
        setBusy(false);
      }
    },
    [busy]
  );

  // Other components can open the guide (and optionally ask something) via openGuide().
  useEffect(() => {
    const handler = (ev) => {
      setOpen(true);
      if (ev.detail?.message) send(ev.detail.message);
    };
    window.addEventListener("aqyl:open-guide", handler);
    return () => window.removeEventListener("aqyl:open-guide", handler);
  }, [send]);

  const onKey = (e) => {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      send(input);
    }
  };

  return (
    <>
      {open && (
        <section className="chat-panel" role="dialog" aria-label="Aqyl AI guide">
          <div className="chat-head">
            <span className="icon-circle"><Spark /></span>
            <div>
              <b>Aqyl AI guide</b>
              <small>Financial education assistant</small>
            </div>
            <button className="close" onClick={() => setOpen(false)} aria-label="Close">×</button>
          </div>
          <StatusLine status={status} />
          <div className="chat-body" ref={bodyRef}>
            {messages.map((m, i) => (
              <div key={i} className={`msg ${m.role}`}>
                {m.role === "user" ? m.text : <Markdown text={m.text} />}
                {m.tools?.length > 0 && (
                  <div className="tools-used">
                    {m.tools.map((t, j) => <span key={j}>✓ {t.label}</span>)}
                  </div>
                )}
                {m.notice && m.mode === "offline" && status?.mode === "llm" && (
                  <div className="notice">AI provider error: {m.notice.error}. {m.notice.hint}</div>
                )}
              </div>
            ))}
            {messages.length === 1 && !busy && (
              <div className="suggest">
                {SUGGESTIONS.map((s) => <button key={s} onClick={() => send(s)}>{s}</button>)}
              </div>
            )}
            {busy && (
              <div className="msg bot"><span className="typing"><i /><i /><i /></span></div>
            )}
          </div>
          <div className="chat-foot">
            <textarea
              ref={inputRef}
              value={input}
              onChange={(e) => setInput(e.target.value)}
              onKeyDown={onKey}
              placeholder="Ask a money question or paste an offer…"
              maxLength={4000}
            />
            <div className="chat-foot-row">
              <small>Don't share personal or account details.</small>
              <button className="btn btn-primary" disabled={!input.trim() || busy} onClick={() => send(input)}>Send</button>
            </div>
            <div className="chat-legal">Educational only, not financial advice. Messages are processed by an AI provider.</div>
          </div>
        </section>
      )}
      <button className="chat-fab" onClick={() => setOpen((o) => !o)} aria-expanded={open}>
        <Spark /> Aqyl AI guide
      </button>
    </>
  );
}
