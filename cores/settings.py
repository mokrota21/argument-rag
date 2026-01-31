from functools import cached_property
from pydantic_settings import BaseSettings
from dotenv import load_dotenv
from langfuse.openai import AzureOpenAI
from sqlalchemy import create_engine, event, text
from cores.tables import Base, after_create
from pathlib import Path

env_path = Path(__file__).parent / ".env"
load_dotenv(dotenv_path=env_path)

class Settings(BaseSettings):
    # Azure OpenAI
    azure_openai_endpoint: str
    azure_openai_api_key: str
    openai_api_type: str = "azure"
    openai_api_version: str = "2023-05-15"
    deployment_name: str
    model_name: str

    # Langfuse
    langfuse_public_key: str
    langfuse_secret_key: str
    langfuse_base_url: str

    # PostgreSQL
    pg_url: str | None = None

    # App parameters
    chunk_size: int = 1000

    @cached_property
    def llm_client(self):
        if self.openai_api_type == "azure":
            return AzureOpenAI(
                api_key=self.azure_openai_api_key,
                api_version=self.openai_api_version,
                azure_deployment=self.deployment_name
            )
        else:
            raise ValueError(f"Unsupported LLM provider: {self.openai_api_type}")

    def get_pg_engine(self):
        engine = create_engine(self.pg_url)
        # Initialize extension
        with engine.begin() as conn:
            conn.execute(text("CREATE EXTENSION IF NOT EXISTS vector"))
        # Attach event listeners before creating tables
        for table in Base.metadata.tables.values():    
            event.listen(table, "after_create", after_create)
        # Create all tables - this will fire the after_create events
        Base.metadata.create_all(engine)
        return engine

settings = Settings()