import os
from dotenv import load_dotenv

# Load variables from .env file into environment
load_dotenv()

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")
SENDER_EMAIL = os.getenv("SENDER_EMAIL", "")
SENDER_PASSWORD = os.getenv("SENDER_PASSWORD", "")

if not GROQ_API_KEY:
    print("WARNING: GROQ_API_KEY is not set in .env")
