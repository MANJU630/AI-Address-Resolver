import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# ==============================
# GEMINI CONFIGURATION
# ==============================

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
GEMINI_MODEL = "gemini-3-flash-preview"

# ==============================
# OPENSTREETMAP (NOMINATIM)
# ==============================

NOMINATIM_BASE_URL = "https://nominatim.openstreetmap.org/search"

HEADERS = {
    "User-Agent": "AI-Address-Resolver-Hackathon/1.0"
}

# ==============================
# CONFIDENCE SCORE SETTINGS
# ==============================

LANDMARK_WEIGHT = 40
CITY_WEIGHT = 25
STATE_WEIGHT = 15
PINCODE_WEIGHT = 20

MAX_CONFIDENCE = 100

# ==============================
# FILE PATHS
# ==============================

PINCODE_DATA_PATH = "data/pincode.csv"

# ==============================
# APPLICATION SETTINGS
# ==============================

APP_NAME = "AI Address Intelligence"

DEBUG = False