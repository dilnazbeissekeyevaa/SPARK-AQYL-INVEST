"use client";

import Link from "next/link";
import { useRouter } from "next/navigation";
import { useState } from "react";
import { api } from "@/lib/api";
import { useAuth } from "./AuthProvider";

export default function AuthForm({ mode }) {
  const isSignup = mode === "signup";
  const router = useRouter();
  const { signIn } = useAuth();
  const [form, setForm] = useState({ name: "", email: "", password: "" });
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const set = (k) => (e) => setForm({ ...form, [k]: e.target.value });

  async function submit(e) {
    e.preventDefault();
    setError("");
    setBusy(true);
    try {
      const body = isSignup ? form : { email: form.email, password: form.password };
      const res = await api(isSignup ? "/auth/register" : "/auth/login", { method: "POST", body });
      signIn(res.token, res.user);
      router.push("/dashboard");
    } catch (err) {
      setError(err.status === 502 ? "Cannot reach the server. Is the backend running?" : err.message);
    } finally {
      setBusy(false);
    }
  }

  return (
    <div className="auth-wrap">
      <form className="auth-card" onSubmit={submit}>
        <p className="eyebrow">{isSignup ? "Free account" : "Welcome back"}</p>
        <h1>{isSignup ? "Create account" : "Sign in"}</h1>
        <p className="lead">{isSignup ? "Save your scan history and get a higher AI guide limit." : "See your saved scans."}</p>
        {isSignup && (
          <div className="field">
            <label className="field-label" htmlFor="name">Name</label>
            <input id="name" className="input" value={form.name} onChange={set("name")} autoComplete="name" />
          </div>
        )}
        <div className="field">
          <label className="field-label" htmlFor="email">Email</label>
          <input id="email" type="email" required className="input" value={form.email} onChange={set("email")} autoComplete="email" />
        </div>
        <div className="field">
          <label className="field-label" htmlFor="password">Password</label>
          <input id="password" type="password" required minLength={isSignup ? 8 : 1} className="input" value={form.password}
            onChange={set("password")} autoComplete={isSignup ? "new-password" : "current-password"} />
        </div>
        <button className="btn btn-primary" disabled={busy}>{busy ? "Please wait…" : isSignup ? "Create account" : "Sign in"}</button>
        {error && <p className="error">{error}</p>}
        <p className="switch">
          {isSignup ? <>Already have an account? <Link href="/signin">Sign in</Link></> : <>New here? <Link href="/signup">Create a free account</Link></>}
        </p>
      </form>
    </div>
  );
}
