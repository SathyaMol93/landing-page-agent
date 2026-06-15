import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

class Config:
    # API Keys
    GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY", "").strip("'\" ")
    PEXELS_API_KEY = os.environ.get("PEXELS_API_KEY", "").strip("'\" ")

    # Models
    LLM_MODEL = "llama3.1"
    VISION_MODEL = "moondream"
    GENERATOR_MODEL = "gemini-2.0-flash" 
    MOCKUP_MODEL = "imagen-3.0-generate-001"

    # Settings
    LOG_FILE = "app.log"
    DEFAULT_PORT = 8000

    @classmethod
    def validate(cls):
        """Simple health check for required keys."""
        missing = []
        if not cls.GEMINI_API_KEY: missing.append("GEMINI_API_KEY")
        if not cls.PEXELS_API_KEY: missing.append("PEXELS_API_KEY")
        return missing
