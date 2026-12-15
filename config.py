import os
from pathlib import Path
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parent
load_dotenv(ROOT / ".env")

OLLAMA_URL = os.getenv("OLLAMA_URL", "http://localhost:11434")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "llama3.2:3b")
BLOG_URL = os.getenv("BLOG_URL", "https://kbusinessideas.blogspot.com/")
GOOGLE_CREDENTIALS = ROOT / os.getenv("GOOGLE_CREDENTIALS", "credentials.json")
TOKEN_FILE = ROOT / "token.json"
TIMEZONE = os.getenv("TIMEZONE", "Asia/Kolkata")
POST_TIMES = [x.strip() for x in os.getenv("POST_TIMES", "09:00,18:00").split(",") if x.strip()]
POST_LANGUAGE = os.getenv("POST_LANGUAGE", "Indian English")
AUTHOR_STYLE = os.getenv("AUTHOR_STYLE", "simple, practical, conversational, helpful")
MIN_WORDS = int(os.getenv("MIN_WORDS", "900"))
MAX_WORDS = int(os.getenv("MAX_WORDS", "1300"))
