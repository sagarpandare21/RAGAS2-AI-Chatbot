import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Gemini API Key
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

# Application settings
APP_NAME = "RAGAS2"
APP_VERSION = "1.0.0"

# Upload settings
UPLOAD_FOLDER = "backend/uploads"

# ChromaDB settings
CHROMA_DB_PATH = "backend/chroma_db"

# Embedding model
EMBEDDING_MODEL = "all-MiniLM-L6-v2"

# Gemini model
GEMINI_MODEL = "gemini-3.5-flash-lite"

if not GEMINI_API_KEY:
    raise ValueError("GEMINI_API_KEY not found. Check your .env file.")