"use client";

import Link from "next/link";
import { useEffect, useState } from "react";
import Header from "@/components/Header";
import { useAuth } from "@/components/AuthProvider";
import { api } from "@/lib/api";

export default function Dashboard() {
  const { user, ready } = useAuth();
  const [scans, setScans] = useState(null);
  const [error, setError] = useState("");

  useEffect(() => {
    if (!user) return;
    api("/me/scans").then(setScans).catch((e) => setError(e.message));
  }, [user]);

  return (
    <>
      <Header />
      <main className="section" style={{ minHeight: "calc(100vh - 66px)" }}>
        <div className="container">
          <p className="eyebrow">My account</p>
          <h2>Your <span className="it">scan history.</span></h2>
          {!ready ? null : !user ? (
            <p className="lead" style={{ marginTop: 20 }}><Link href="/signin" className="link-arrow">Sign in</Link> to see your saved scans.</p>
          ) : (
            <>
              <p className="lead" style={{ margin: "14px 0 28px" }}>Signed in as {user.email}. Scans you run while signed in are saved here.</p>
              {error && <p className="error">{error}</p>}
              {scans && scans.length === 0 && (
                <p className="lead">No scans yet. <Link href="/#offer-check" className="link-arrow">Scan your first offer</Link></p>
              )}
              {scans && scans.length > 0 && (
                <table className="table">
                  <thead><tr><th>Date</th><th>Offer</th><th>Level</th><th>Warning signs</th></tr></thead>
                  <tbody>
                    {scans.map((s) => (
                      <tr key={s.id}>
                        <td style={{ whiteSpace: "nowrap" }}>{new Date(s.created_at).toLocaleDateString()}</td>
                        <td>{s.excerpt}</td>
                        <td><span className={`badge ${s.risk_level}`}>{s.risk_level}</span></td>
                        <td>{s.flags.join(", ") || "None found"}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              )}
            </>
          )}
        </div>
      </main>
    </>
  );
}
