import os
from typing import Optional
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    # API Settings
    api_host: str = "0.0.0.0"
    api_port: int = 8000

    # Ollama Settings
    ollama_base_url: str = "http://localhost:11434"
    model_name: str = "mistral"

    # Vector Store Settings
    vector_store_path: str = "./data/vector_store"
    chunk_size: int = 1000
    chunk_overlap: int = 200

    # Document Storage
    documents_path: str = "../data/documents"

    # Logging
    log_level: str = "INFO"

    model_config = SettingsConfigDict(
        env_file=".env",
        case_sensitive=False,
        protected_namespaces=('settings_',)
    )


settings = Settings()
