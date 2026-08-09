from functools import lru_cache
from os import environ


class Settings:
    database_url: str = environ.get("DATABASE_URL", "sqlite:///./data/advertisements.db")


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
