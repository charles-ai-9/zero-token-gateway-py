from __future__ import annotations
from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import Field


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")

    gateway_host: str = "127.0.0.1"
    gateway_port: int = 3001
    gateway_token: str = Field(default="change-me-please")

    chrome_debug_port: int = 9222
    chrome_user_data_dir: str = "~/.config/chrome-zero-token-debug"

    state_dir: str = ".state"
    log_level: str = "INFO"



settings = Settings()

