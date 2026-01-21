import os
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    # Azure OpenAI Config
    azure_openai_api_key: str = "your_key"
    azure_openai_endpoint: str = "your_endpoint"
    azure_openai_deployment_name: str = "gpt-4o"
    azure_openai_api_version: str = "2024-08-01-preview"

    # Project Settings
    categories: list = ["Pricing", "UI/UX", "Performance", "Support"]
    
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

settings = Settings()