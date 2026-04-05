from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "dlp-monitoring-hub"
    api_prefix: str = "/api"
    database_url: str = "sqlite:///./dlp_monitoring_hub.db"
    cors_origins: list[str] = ["http://127.0.0.1:5173", "http://localhost:5173"]
    mock_user_email: str = "alex.analyst@example.com"
    mock_user_name: str = "Alex Analyst"
    mock_user_role: str = "analyst"

    model_config = SettingsConfigDict(env_file=".env", env_prefix="DLP_HUB_")


settings = Settings()
