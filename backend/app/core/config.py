from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "incident-rca-agent"
    api_prefix: str = "/api/v1"

    postgres_dsn: str = "postgresql+psycopg://postgres:postgres@localhost:5432/incident_rca"
    redis_url: str = "redis://localhost:6379/0"

    dedup_window_seconds: int = 300
    datadog_api_base: str = "https://api.datadoghq.com/api/v1"
    datadog_app_base: str = "https://api.datadoghq.com/api/v2"
    datadog_timeout_seconds: float = 10.0

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")


settings = Settings()
