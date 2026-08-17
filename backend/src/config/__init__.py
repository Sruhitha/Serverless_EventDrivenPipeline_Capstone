import os
from pathlib import Path
from urllib.parse import quote

from dotenv import load_dotenv

project_root = Path(__file__).resolve().parents[3]
load_dotenv(project_root / ".env", override=True)
config = os.environ

DB_USERNAME = config.get("DB_USERNAME", "root")
DB_PASSWORD = config.get("DB_PASSWORD", "password")
DB_HOST = config.get("DB_HOST", "localhost")
DB_PORT = int(config.get("DB_PORT", 3306))
DB_NAME = config.get("DB_NAME", "ecommerce")
CORS_ORIGINS = config.get(
    "CORS",
    "http://localhost:5173,http://127.0.0.1:5173",
)

encoded_username = quote(DB_USERNAME, safe="")
encoded_password = quote(DB_PASSWORD, safe="")

DATABASE_URL = (
    f"mysql+pymysql://{encoded_username}:{encoded_password}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
    "?charset=utf8mb4"
)

config["DB_USERNAME"] = DB_USERNAME
config["DB_PASSWORD"] = DB_PASSWORD
config["DB_HOST"] = DB_HOST
config["DB_PORT"] = str(DB_PORT)
config["DB_NAME"] = DB_NAME
config["DATABASE_URL"] = DATABASE_URL
config["CORS"] = CORS_ORIGINS