from pydantic_settings import BaseSettings, SettingsConfigDict
from typing import List, Optional


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore"
    )

    # Bot
    BOT_TOKEN: str
    ADMIN_IDS: str = ""

    # Database
    DATABASE_URL: str = "sqlite+aiosqlite:///./configora.db"

    # Web Admin
    WEB_SECRET_KEY: str = "change_this_to_a_very_strong_secret_key"
    WEB_HOST: str = "0.0.0.0"
    WEB_PORT: int = 8000

    # Language
    DEFAULT_LANGUAGE: str = "fa"

    # PasarGuard Panel
    PASARGUARD_BASE_URL: Optional[str] = None
    PASARGUARD_USERNAME: Optional[str] = None
    PASARGUARD_PASSWORD: Optional[str] = None
    PASARGUARD_VERIFY_SSL: bool = True

    @property
    def admin_ids(self) -> List[int]:
        if not self.ADMIN_IDS:
            return []
        return [int(x.strip()) for x in self.ADMIN_IDS.split(",") if x.strip()]


settings = Settings()
