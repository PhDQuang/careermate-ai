from pathlib import Path
from dotenv import load_dotenv
import os

# Load environment variables from .env if available
load_dotenv()

# Project paths
BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
SAMPLE_CV_DIR = DATA_DIR / "sample_cv"
SAMPLE_JD_DIR = DATA_DIR / "sample_jd"
KNOWLEDGE_BASE_DIR = DATA_DIR / "knowledge_base"
DATABASE_DIR = BASE_DIR / "database"
CHROMA_DIR = BASE_DIR / "chroma_db"

# LLM config
LLM_PROVIDER = os.getenv("LLM_PROVIDER", "gemini")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-2.0-flash")
GEMINI_EMBEDDING_MODEL = os.getenv(
    "GEMINI_EMBEDDING_MODEL",
    "models/text-embedding-004"
)
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")