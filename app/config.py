import os  # environment ni value vaanchva
from pathlib import Path  # file/folder na path mate
from dotenv import load_dotenv  # .env file load karva

BASE_DIR = Path(__file__).resolve().parent.parent  # project nu main folder
load_dotenv(BASE_DIR / ".env")  # .env ni settings lo
DATA_DIR = BASE_DIR / "data"  # documents nu folder
DATA_DIR.mkdir(exist_ok=True)  # folder na hoy to banavo
API_KEY = os.getenv("API_KEY")  # API ni secret key
DB = {  # database ni vigat
    "host": os.getenv("DB_HOST", "localhost"),  # database kya chhe
    "port": os.getenv("DB_PORT", "5432"),  # port number
    "user": os.getenv("DB_USER", "postgres"),  # username
    "password": os.getenv("DB_PASSWORD", "postgres"),  # password
    "database": os.getenv("DB_NAME", "ragdb"),  # database nu naam
}
