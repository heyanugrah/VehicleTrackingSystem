from pathlib import Path
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
from urllib.parse import quote_plus
from pydantic_settings import BaseSettings, SettingsConfigDict


BASE_DIR = Path(__file__).resolve().parent


class Settings(BaseSettings):
    db_password: str
    db_user: str
    db_host: str
    db_port: int
    db_name: str = "tracking_db" # Good practice to also make the DB name configurable
    secret_key: str

    model_config = SettingsConfigDict(env_file=BASE_DIR/".env", env_file_encoding="utf-8",extra="ignore")

settings = Settings()

# URL encode the password to safely handle special characters like '@'
safe_password = quote_plus(settings.db_password)

# Access all other variables via the 'settings' object
SQLALCHEMY_DATABASE_URL = (
    f"mysql+pymysql://{settings.db_user}:{safe_password}"
    f"@{settings.db_host}:{settings.db_port}/{settings.db_name}"
)

# create_engine and sessionmaker setup
engine = create_engine(SQLALCHEMY_DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()


# Dependency to create a new database session for every request
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()