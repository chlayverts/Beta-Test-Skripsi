from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    database_url: str = "postgresql+psycopg://po_user:po_password@localhost:5432/po_extraction"
    model_config = SettingsConfigDict(env_file='.env', extra='ignore')

settings = Settings()
