from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "NoMoreText"
    database_url: str = "sqlite:///./runtime/app.db"
    runtime_dir: str = "./runtime"
    default_ai_provider: str = "local"
    local_model_name: str = "local-model"
    api_model_name: str = "api-model"

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")


settings = Settings()
