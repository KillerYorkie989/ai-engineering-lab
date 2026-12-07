import os
from dataclasses import dataclass


@dataclass(frozen=True)
class Settings:
    ai_provider: str = "mock"


def load_settings() -> Settings:
    return Settings(
        ai_provider=os.getenv("AI_PROVIDER", "mock"),
    )
