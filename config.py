import os
from pathlib import Path
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")

GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY", "").strip()
OPENWEATHER_API_KEY = os.getenv("OPENWEATHER_API_KEY", "").strip()
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")
EMBEDDING_MODEL = os.getenv("EMBEDDING_MODEL", "gemini-embedding-2")
MCP_SERVER_URL = os.getenv("MCP_SERVER_URL", "http://127.0.0.1:8000/mcp")
WEATHER_TIMEOUT = float(os.getenv("WEATHER_TIMEOUT") or 5)
FORCE_WEATHER = os.getenv("FORCE_WEATHER", "").strip().lower()

DB_PATH = BASE_DIR / "db" / "inventra.db"
FAISS_PATH = BASE_DIR / "db" / "notes.faiss"
META_PATH = BASE_DIR / "db" / "notes.json"