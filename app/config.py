import os
from dotenv import load_dotenv


load_dotenv()

class Settings:
    GEMINI_API_KEY: str | None = os.getenv("GEMINI_API_KEY")

    MONGO_DB_URI: str | None = os.getenv("MONGO_DB_URI")

    if not GEMINI_API_KEY:
        raise ValueError("GEMINI API KEY not found in environment variables")

    
    if not MONGO_DB_URI:
        raise ValueError("MONGO DB URI not found in environment variables")
    
settings = Settings()