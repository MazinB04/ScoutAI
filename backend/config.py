import os
from pydantic_settings import BaseSettings, SettingsConfigDict
from typing import Literal

class Settings(BaseSettings):
    OPENAI_API_KEY: str = ""
    GEMINI_API_KEY: str = ""
    TAVILY_API_KEY: str = ""
    SERPER_API_KEY: str = ""
    
    LLM_PROVIDER: Literal["openai", "gemini"] = "openai"
    DEFAULT_MODEL: str = "gpt-5.4-mini"
    CHROMA_PERSIST_DIRECTORY: str = "./chroma_db"
    
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

settings = Settings()
