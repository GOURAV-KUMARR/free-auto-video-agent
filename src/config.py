import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    GROQ_API_KEY = os.getenv("GROQ_API_KEY")
    GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
    OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")
    
    IG_USER_ID = os.getenv("IG_USER_ID")
    IG_ACCESS_TOKEN = os.getenv("IG_ACCESS_TOKEN")
    
    MEDIA_HOST_REPO = os.getenv("MEDIA_HOST_REPO")
    MEDIA_HOST_TOKEN = os.getenv("MEDIA_HOST_TOKEN")
    
    GH_PAT = os.getenv("GH_PAT")
    
    PUBLISH_MODE = os.getenv("PUBLISH_MODE", "local_only")
    
    HISTORY_FILE = "data/history.json"
    
    @classmethod
    def validate(cls):
        if cls.PUBLISH_MODE == "instagram_api":
            required = [
                "IG_USER_ID", "IG_ACCESS_TOKEN", 
                "MEDIA_HOST_REPO", "MEDIA_HOST_TOKEN"
            ]
            missing = [var for var in required if not getattr(cls, var)]
            if missing:
                raise ValueError(f"Missing required env vars for instagram_api mode: {', '.join(missing)}")
        
        if not any([cls.GROQ_API_KEY, cls.GEMINI_API_KEY, cls.OPENROUTER_API_KEY]):
            raise ValueError("At least one LLM API key (GROQ_API_KEY, GEMINI_API_KEY, OPENROUTER_API_KEY) must be provided.")
