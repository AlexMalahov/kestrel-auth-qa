from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    # Обязательные поля — убраны дефолты, чтобы случайно не улететь на прод
    base_url: str
    api_key: str
    qa_email: str
    qa_password: str

    # Опциональные
    dev_base_url: str | None = None
    auth_code_cooldown_seconds: int = 60
    default_timeout: float = 15.0

    # Тестовый флаг (по-хорошему заменить на pytest-маркер slow)
    expect_cooldown: bool = False


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()