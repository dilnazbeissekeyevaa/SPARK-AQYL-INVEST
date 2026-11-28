"use client";

import Link from "next/link";
import { LogoMark } from "./Icons";
import { useAuth } from "./AuthProvider";

export default function Header() {
  const { user, signOut } = useAuth();
  return (
    <header className="header">
      <div className="container header-inner">
        <Link href="/" className="logo" aria-label="Aqyl Invest home">
          <LogoMark />
          <span><b style={{ color: "#fff" }}>Aqyl</b> Invest</span>
        </Link>
        <nav className="nav">
          <Link href="/#offer-check">Offer check</Link>
          <Link href="/#how-it-works">How it works</Link>
          <Link href="/#learn">Learn</Link>
          <Link href="/#plans">Plans</Link>
          <Link href="/#numbers">In numbers</Link>
        </nav>
        <div className="header-actions">
          {user ? (
            <>
              <Link href="/dashboard">My scans</Link>
              <button className="btn btn-white" onClick={signOut}>Sign out</button>
            </>
          ) : (
            <>
              <Link href="/signin">Sign in</Link>
              <Link href="/signup" className="btn btn-white">Create account</Link>
            </>
          )}
        </div>
      </div>
    </header>
  );
}
