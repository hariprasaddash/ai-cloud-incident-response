"""Application configuration loaded from environment variables."""

import os


class Settings:
    """Runtime settings sourced from environment variables."""

    def __init__(self) -> None:
        self.database_url = os.getenv("DATABASE_URL")
        if not self.database_url:
            raise RuntimeError("DATABASE_URL environment variable is missing")
        self.project_context = os.getenv("PROJECT_CONTEXT", "kind-incident-response")
        self.app_name = os.getenv("APP_NAME", "AI Cloud Incident Response API")


settings = Settings()
