import os
from pathlib import Path
from typing import Optional


class Settings:
    _instance: Optional["Settings"] = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._load()
        return cls._instance

    def _load(self):
        self.DATABASE_URL: str = os.environ["DATABASE_URL"]
        self.API_BASE_URL: str = os.environ["API_BASE_URL"]
        self.API_USERNAME: str = os.environ["API_USERNAME"]
        self.API_PASSWORD: str = os.environ["API_PASSWORD"]

        self.CACHE_DIR: Path = Path(os.getenv("CACHE_DIR", "cache")).resolve()

        self.REQUEST_TIMEOUT: int = int(os.getenv("REQUEST_TIMEOUT", "10"))
        self.SCHEDULER_TIMEOUT: int = int(os.getenv("SCHEDULER_TIMEOUT", "600"))


settings = Settings()
