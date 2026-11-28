"""Replace the local registry copy with a CSV exported from the official registers.

CSV columns: name,regulator,license_type,website,status,source
  regulator = AFSA or ARDFM

Usage (from backend/):  python -m scripts.import_registry path/to/registry.csv
"""
import csv
import sys

from sqlalchemy import delete

from app.db import LicensedEntity, SessionLocal, init_db


def main(path: str) -> None:
    init_db()
    with open(path, encoding="utf-8") as f:
        rows = [LicensedEntity(**{k: (r.get(k) or "").strip() for k in
                                  ("name", "regulator", "license_type", "website", "status", "source")})
                for r in csv.DictReader(f) if (r.get("name") or "").strip()]
    with SessionLocal() as db:
        db.execute(delete(LicensedEntity))
        db.add_all(rows)
        db.commit()
    print(f"Imported {len(rows)} entities")


if __name__ == "__main__":
    main(sys.argv[1])
