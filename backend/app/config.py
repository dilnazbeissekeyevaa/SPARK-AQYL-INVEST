"""All settings come from environment variables (backend/.env)."""
import os
from pathlib import Path

from dotenv import load_dotenv

# Load backend/.env no matter which folder uvicorn is started from.
load_dotenv(Path(__file__).resolve().parent.parent / ".env")


def _env(name: str, default: str = "") -> str:
    return (os.getenv(name) or default).strip()


DATABASE_URL = _env("DATABASE_URL", "postgresql+psycopg://aqyl:aqyl@localhost:5432/aqyl")
# Neon / Heroku style URLs start with postgres:// or postgresql:// — SQLAlchemy needs the driver name.
if DATABASE_URL.startswith("postgres://"):
    DATABASE_URL = "postgresql+psycopg://" + DATABASE_URL[len("postgres://"):]
elif DATABASE_URL.startswith("postgresql://"):
    DATABASE_URL = "postgresql+psycopg://" + DATABASE_URL[len("postgresql://"):]

# LLM provider: "gemini", "openai" (any OpenAI-compatible API: OpenAI, Groq, OpenRouter, Ollama…)
# or "auto" (= gemini if GEMINI_API_KEY is set, else openai if OPENAI_API_KEY is set, else offline).
LLM_PROVIDER = _env("LLM_PROVIDER", "auto").lower()

GEMINI_API_KEY = _env("GEMINI_API_KEY")
GEMINI_MODEL = _env("GEMINI_MODEL", "gemini-2.5-flash")

OPENAI_API_KEY = _env("OPENAI_API_KEY")
OPENAI_BASE_URL = _env("OPENAI_BASE_URL", "https://api.openai.com/v1").rstrip("/")
OPENAI_MODEL = _env("OPENAI_MODEL", "gpt-4o-mini")

LLM_TIMEOUT_SECONDS = float(_env("LLM_TIMEOUT_SECONDS", "45"))

JWT_SECRET = _env("JWT_SECRET", "change-me-in-production")
JWT_DAYS = int(_env("JWT_DAYS", "14"))

# Daily AI-guide message limits (Free plan from the pitch).
GUEST_DAILY_LIMIT = int(_env("GUEST_DAILY_LIMIT", "15"))
USER_DAILY_LIMIT = int(_env("USER_DAILY_LIMIT", "50"))

CORS_ORIGINS = [o.strip() for o in _env("CORS_ORIGINS", "http://localhost:3000").split(",") if o.strip()]
