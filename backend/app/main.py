"""Aqyl Invest API (FastAPI)."""
from __future__ import annotations

import logging
import uuid
from datetime import datetime, timedelta, timezone

import bcrypt
import jwt
from fastapi import Depends, FastAPI, Header, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, EmailStr, Field
from sqlalchemy import func, select, text
from sqlalchemy.orm import Session

from . import config, licenses, scanner
from .agent import provider_status, run_agent
from .db import ChatMessage, LicensedEntity, OfferScan, SessionLocal, User, WaitlistEntry, init_db
from .lessons import LESSONS

logging.basicConfig(level=logging.INFO, format="%(levelname)s %(name)s: %(message)s")
log = logging.getLogger("aqyl")

app = FastAPI(title="Aqyl Invest API", version="1.0.0")
app.add_middleware(CORSMiddleware, allow_origins=config.CORS_ORIGINS, allow_credentials=True,
                   allow_methods=["*"], allow_headers=["*"])

STATE = {"db_ok": False, "db_error": ""}


@app.on_event("startup")
def startup() -> None:
    try:
        init_db()
        with SessionLocal() as db:
            n = licenses.seed_if_empty(db)
            if n:
                log.info("Seeded %s registry rows", n)
        STATE.update(db_ok=True, db_error="")
        log.info("Database ready")
    except Exception as exc:
        # The API still starts: scan and AI guide work without persistence.
        STATE.update(db_ok=False, db_error=str(exc).splitlines()[0][:200])
        log.error("Database unavailable: %s", STATE["db_error"])
    log.info("AI guide: %s", provider_status())


# ---------------------------------------------------------------- helpers

def db_session():
    """Yields a session, or None when PostgreSQL is not reachable."""
    if not STATE["db_ok"]:
        try:
            init_db()
            STATE.update(db_ok=True, db_error="")
        except Exception:
            yield None
            return
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def require_db(db: Session | None) -> Session:
    if db is None:
        raise HTTPException(503, f"Database is not reachable: {STATE['db_error']}. Check DATABASE_URL.")
    return db


def make_token(user: User) -> str:
    payload = {"sub": str(user.id), "exp": datetime.now(timezone.utc) + timedelta(days=config.JWT_DAYS)}
    return jwt.encode(payload, config.JWT_SECRET, algorithm="HS256")


def current_user(authorization: str | None = Header(default=None),
                 db: Session | None = Depends(db_session)) -> User | None:
    if not authorization or not authorization.lower().startswith("bearer ") or db is None:
        return None
    try:
        data = jwt.decode(authorization[7:], config.JWT_SECRET, algorithms=["HS256"])
    except jwt.PyJWTError:
        return None
    return db.get(User, int(data["sub"]))


def user_out(u: User) -> dict:
    return {"id": u.id, "email": u.email, "name": u.name}


# ---------------------------------------------------------------- health

@app.get("/api/health")
def health(db: Session | None = Depends(db_session)):
    db_ok = False
    if db is not None:
        try:
            db.execute(text("select 1"))
            db_ok = True
        except Exception as exc:
            STATE.update(db_ok=False, db_error=str(exc).splitlines()[0][:200])
    return {"status": "ok", "database": {"ok": db_ok, "error": None if db_ok else STATE["db_error"]},
            "ai": provider_status()}


# ---------------------------------------------------------------- offer scan

class ScanIn(BaseModel):
    text: str = Field(min_length=3, max_length=8000)
    kind: str = "investment"


@app.post("/api/scan")
def scan(body: ScanIn, db: Session | None = Depends(db_session), user: User | None = Depends(current_user)):
    result = scanner.scan_offer(body.text, body.kind).to_dict()
    if db is not None:
        lic_checks = []
        for link in result["links"][:3]:
            lic_checks.append(licenses.lookup(db, link["host"]))
        result["license_checks"] = lic_checks
        row = OfferScan(user_id=user.id if user else None, kind=body.kind, text_excerpt=body.text[:500],
                        risk_level=result["risk_level"], risk_score=result["risk_score"], result=result)
        db.add(row)
        db.commit()
        result["id"] = row.id
    return result


# ---------------------------------------------------------------- AI guide

class ChatIn(BaseModel):
    message: str = Field(min_length=1, max_length=4000)
    session_id: str | None = None


@app.post("/api/chat")
def chat(body: ChatIn, db: Session | None = Depends(db_session), user: User | None = Depends(current_user)):
    session_id = (body.session_id or uuid.uuid4().hex)[:64]
    history: list[dict] = []

    if db is not None:
        since = datetime.now(timezone.utc) - timedelta(days=1)
        who = (ChatMessage.user_id == user.id) if user else (ChatMessage.session_id == session_id)
        used = db.scalar(select(func.count()).select_from(ChatMessage)
                         .where(who, ChatMessage.role == "user", ChatMessage.created_at >= since)) or 0
        limit = config.USER_DAILY_LIMIT if user else config.GUEST_DAILY_LIMIT
        if used >= limit:
            raise HTTPException(429, f"Daily limit of {limit} messages reached."
                                     + ("" if user else " Create a free account for a higher limit."))
        rows = db.scalars(select(ChatMessage).where(ChatMessage.session_id == session_id)
                          .order_by(ChatMessage.created_at.desc()).limit(12)).all()
        history = [{"role": r.role, "content": r.content} for r in reversed(rows)]

        def lookup(q: str) -> dict:
            return licenses.lookup(db, q)
    else:
        def lookup(q: str) -> dict:
            return {"query": q, "found": False, "matches": [], "possible_clone_of": [],
                    "note": "Registry database is offline. Check the official registers directly.",
                    "official_registers": licenses.OFFICIAL_SOURCES}

    result = run_agent(body.message, history, lookup)

    if db is not None:
        uid = user.id if user else None
        db.add(ChatMessage(session_id=session_id, user_id=uid, role="user", content=body.message))
        db.add(ChatMessage(session_id=session_id, user_id=uid, role="assistant", content=result["reply"],
                           tools_used=result["tools"]))
        db.commit()
    result["session_id"] = session_id
    return result


@app.get("/api/chat/status")
def chat_status():
    return provider_status()


# ---------------------------------------------------------------- content & stats

@app.get("/api/lessons")
def get_lessons():
    return LESSONS


@app.get("/api/stats")
def stats(db: Session | None = Depends(db_session)):
    if db is None:
        return {"offers_scanned": 0, "questions_asked": 0, "accounts": 0, "lessons": len(LESSONS), "live": False}
    return {
        "offers_scanned": db.scalar(select(func.count()).select_from(OfferScan)) or 0,
        "questions_asked": db.scalar(select(func.count()).select_from(ChatMessage)
                                     .where(ChatMessage.role == "user")) or 0,
        "accounts": db.scalar(select(func.count()).select_from(User)) or 0,
        "lessons": len(LESSONS),
        "live": True,
    }


@app.get("/api/licenses/search")
def license_search(q: str, db: Session | None = Depends(db_session)):
    return licenses.lookup(require_db(db), q)


@app.get("/api/licenses/count")
def license_count(db: Session | None = Depends(db_session)):
    db = require_db(db)
    return {"count": db.scalar(select(func.count()).select_from(LicensedEntity)) or 0}


class WaitlistIn(BaseModel):
    email: EmailStr


@app.post("/api/waitlist")
def waitlist(body: WaitlistIn, db: Session | None = Depends(db_session)):
    db = require_db(db)
    email = body.email.lower()
    if not db.scalar(select(WaitlistEntry).where(WaitlistEntry.email == email)):
        db.add(WaitlistEntry(email=email))
        db.commit()
    return {"ok": True}


# ---------------------------------------------------------------- auth & history

class RegisterIn(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)
    name: str = Field(default="", max_length=120)


class LoginIn(BaseModel):
    email: EmailStr
    password: str


@app.post("/api/auth/register")
def register(body: RegisterIn, db: Session | None = Depends(db_session)):
    db = require_db(db)
    email = body.email.lower()
    if db.scalar(select(User).where(User.email == email)):
        raise HTTPException(409, "An account with this email already exists.")
    pw = bcrypt.hashpw(body.password.encode(), bcrypt.gensalt()).decode()
    user = User(email=email, name=body.name.strip(), password_hash=pw)
    db.add(user)
    db.commit()
    return {"token": make_token(user), "user": user_out(user)}


@app.post("/api/auth/login")
def login(body: LoginIn, db: Session | None = Depends(db_session)):
    db = require_db(db)
    user = db.scalar(select(User).where(User.email == body.email.lower()))
    if not user or not bcrypt.checkpw(body.password.encode(), user.password_hash.encode()):
        raise HTTPException(401, "Wrong email or password.")
    return {"token": make_token(user), "user": user_out(user)}


@app.get("/api/me")
def me(user: User | None = Depends(current_user)):
    if not user:
        raise HTTPException(401, "Not signed in.")
    return user_out(user)


@app.get("/api/me/scans")
def my_scans(user: User | None = Depends(current_user), db: Session | None = Depends(db_session)):
    if not user:
        raise HTTPException(401, "Not signed in.")
    db = require_db(db)
    rows = db.scalars(select(OfferScan).where(OfferScan.user_id == user.id)
                      .order_by(OfferScan.created_at.desc()).limit(50)).all()
    return [{"id": r.id, "created_at": r.created_at.isoformat(), "kind": r.kind, "excerpt": r.text_excerpt[:160],
             "risk_level": r.risk_level, "risk_score": r.risk_score,
             "flags": [f["title"] for f in r.result.get("flags", [])]} for r in rows]
