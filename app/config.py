from functools import lru_cache
from typing import Literal

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    model_config = {"env_file": ".env", "env_file_encoding": "utf-8"}

    openai_api_key: str | None = None
    anthropic_api_key: str | None = None

    llm_provider: Literal["openai", "anthropic"] = "openai"
    llm_model: str | None = None

    stt_provider: Literal["openai_whisper", "local"] = "openai_whisper"
    tts_provider: Literal["openai", "local"] = "local"

    system_prompt: str = (
        "You are a helpful voice assistant. "
        "Keep responses concise and conversational."
    )

    host: str = "0.0.0.0"
    port: int = 8000

    @property
    def resolved_llm_model(self) -> str:
        if self.llm_model:
            return self.llm_model
        if self.llm_provider == "anthropic":
            return "claude-sonnet-4-20250514"
        return "gpt-4o"


@lru_cache
def get_settings() -> Settings:
    return Settings()
