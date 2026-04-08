from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "Integrated AI Backend Technical Test"
    environment: str = "development"
    openai_api_key: str = ""
    openai_model: str = "gpt-4o-mini"
    openai_embedding_model: str = "text-embedding-3-small"
    search_enable_lexical_fallback: bool = False
    log_level: str = "info"
    database_url: str = "sqlite:///./app.db"
    vector_store_path: str = "vector_store"

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")


settings = Settings()
