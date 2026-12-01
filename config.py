from pathlib import Path
import os
from dotenv import load_dotenv

load_dotenv()

APP_NAME = "ResearchLens"
APP_SUBTITLE = "Research Paper Intelligence & Knowledge Extraction"
DB_PATH = Path(os.getenv("RESEARCHLENS_DB", "researchlens.db"))
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
EMBEDDING_MODEL = os.getenv(
    "EMBEDDING_MODEL", "sentence-transformers/all-MiniLM-L6-v2"
)
