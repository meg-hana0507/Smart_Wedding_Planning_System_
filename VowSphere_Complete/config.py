from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

class Config:
    DATABASE_URL = f"sqlite:///{BASE_DIR / 'eventsphere.db'}"
    SECRET_KEY = "change-this-before-deployment"

config = Config()