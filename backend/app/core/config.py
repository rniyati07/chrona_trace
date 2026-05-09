from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    APP_NAME: str = "CHRONATRACE"
    DATABASE_URL: str = "sqlite+aiosqlite:///./data/chronatrace.db"
    FEATHERLESS_API_KEY: str = "rc_917b3569c29b20c1bcf5977d79f03cf2fb6160f478a2564b5869d0fd058e10bd"
    FEATHERLESS_BASE_URL: str = "https://api.featherless.ai/v1"
    CHROMA_PERSIST_PATH: str = "./data/chroma_db"
    CHROMA_DB_DIR: str = "./data/chroma"
    UPLOAD_DIR: str = "./data/uploads"
    CACHE_DIR: str = "./data/cache"
    SECRET_KEY: str = "changeme"
    
    class Config:
        env_file = ".env"

settings = Settings()
