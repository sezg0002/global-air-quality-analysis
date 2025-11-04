"""
Configuration settings for the Global Air Quality Analysis pipeline.
Loads API keys and constants from the environment.
"""

import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

OPENAQ_API_KEY = os.getenv("OPENAQ_API_KEY")
OPENAQ_BASE_URL = "https://api.openaq.org/v3"

if not OPENAQ_API_KEY:
    print("[WARN] Missing OpenAQ API key. Please set it in your .env file.")
else:
    print("[INFO] API key loaded successfully.")
