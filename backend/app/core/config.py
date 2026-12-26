"""Application configuration loaded from environment variables."""

import os
from pathlib import Path

from dotenv import load_dotenv
from sqlalchemy.engine import URL


# Locate the project's root .env file.
PROJECT_ROOT = Path(__file__).resolve().parents[3]

load_dotenv(PROJECT_ROOT / ".env")


class Settings:
    """Runtime settings sourced from environment variables."""

    def __init__(self) -> None:

        self.database_url = os.getenv("DATABASE_URL")

        # Build a local PostgreSQL URL when DATABASE_URL is absent.
        if not self.database_url:
            username = os.getenv("POSTGRES_USER")
            password = os.getenv("POSTGRES_PASSWORD")
            database = os.getenv("POSTGRES_DB")

            if not all([username, password, database]):
                raise RuntimeError(
                    "Database configuration is missing. "
                    "Check DATABASE_URL or POSTGRES_* variables."
                )

            self.database_url = URL.create(
                drivername="postgresql+psycopg",
                username=username,
                password=password,
                host=os.getenv("DB_HOST", "localhost"),
                port=int(os.getenv("DB_PORT", "5432")),
                database=database,
            )

        self.project_context = os.getenv(
            "PROJECT_CONTEXT",
            "kind-incident-response",
        )

        self.app_name = os.getenv(
            "APP_NAME",
            "AI Cloud Incident Response API",
        )


settings = Settings()
