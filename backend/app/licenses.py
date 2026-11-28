"""License lookup against the local copy of AFSA / ARDFM registries in PostgreSQL."""
from __future__ import annotations

import csv
import re
from pathlib import Path

from sqlalchemy import select
from sqlalchemy.orm import Session

from .db import LicensedEntity

SEED_CSV = Path(__file__).resolve().parent.parent / "data" / "licensed_entities.csv"

OFFICIAL_SOURCES = {
    "AFSA": "https://publicreg.myafsa.com/",
    "ARDFM": "https://www.finreg.kz/",
}

_STOP = {"jsc", "llp", "plc", "ltd", "ао", "тоо", "llc", "inc", "the", "kz", "company", "компания"}


def _norm(s: str) -> str:
    s = re.sub(r"[\"«»'.,()]", " ", s.lower())
    return " ".join(w for w in s.split() if w not in _STOP)


def seed_if_empty(db: Session) -> int:
    if db.scalar(select(LicensedEntity.id).limit(1)) is not None or not SEED_CSV.exists():
        return 0
    with SEED_CSV.open(encoding="utf-8") as f:
        rows = [LicensedEntity(**{k: (v or "").strip() for k, v in r.items()}) for r in csv.DictReader(f)]
    db.add_all(rows)
    db.commit()
    return len(rows)


def lookup(db: Session, query: str) -> dict:
    q = _norm(query)
    host = ""
    m = re.search(r"([a-z0-9-]+\.[a-z.]{2,})", query.lower())
    if m:
        host = m.group(1).removeprefix("www.")
    matches = []
    if q or host:
        for e in db.scalars(select(LicensedEntity)).all():
            name = _norm(e.name)
            site = e.website.lower().removeprefix("https://").removeprefix("http://").removeprefix("www.").strip("/")
            if (q and (q in name or name in q)) or (host and site and (host == site or host.endswith("." + site))):
                matches.append({"name": e.name, "regulator": e.regulator, "license_type": e.license_type,
                                "website": e.website, "status": e.status})
    lookalike = []
    if host and not matches:
        for e in db.scalars(select(LicensedEntity)).all():
            site = e.website.lower().removeprefix("https://").removeprefix("www.").strip("/")
            base = site.split(".")[0]
            if base and len(base) > 3 and base in host:
                lookalike.append({"name": e.name, "official_website": e.website})
    return {
        "query": query,
        "found": bool(matches),
        "matches": matches[:5],
        "possible_clone_of": lookalike[:3],
        "note": ("Found in Aqyl's local copy of the registry. Confirm on the official register and make sure the "
                 "contacts reaching you match the registry entry." if matches else
                 "Not found in Aqyl's local copy of the registry. That is a warning sign, but the copy may be "
                 "incomplete — search the official registers before deciding."),
        "official_registers": OFFICIAL_SOURCES,
    }
