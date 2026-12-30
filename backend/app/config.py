"""Application settings, read from environment variables and the .env file."""
import os
from pathlib import Path

from dotenv import load_dotenv

# backend/.env (variables already set in the environment take priority)
load_dotenv(Path(__file__).resolve().parent.parent / ".env")


class Settings:
    DATABASE_URL: str = os.getenv("DATABASE_URL", "")
    SECRET_KEY: str = os.getenv("SECRET_KEY", "")
    ALGORITHM: str = os.getenv("ALGORITHM", "HS256")
    ACCESS_TOKEN_EXPIRE_MINUTES: int = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "1440"))
    CORS_ORIGINS: list[str] = [
        origin.strip()
        for origin in os.getenv("CORS_ORIGINS", "http://localhost:5173,http://127.0.0.1:5173").split(",")
        if origin.strip()
    ]


settings = Settings()

# Fail early with a clear message instead of using an unsafe default.
if not settings.DATABASE_URL or not settings.SECRET_KEY:
    raise RuntimeError(
        "DATABASE_URL and SECRET_KEY must be set. Run 'python setup_env.py' inside backend/, "
        "or copy .env.example to .env and fill it in."
    )
