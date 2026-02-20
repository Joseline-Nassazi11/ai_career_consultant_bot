"""
Configuration constants for AI Career Consultant Bot
All configuration values centralized for easy modification
"""

import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# API CONFIGURATION

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")

# MODEL CONFIGURATION

# Model costs per 1K tokens (USD)
MODEL_COSTS = {
    "gpt-4o":      {"input": 0.005,  "output": 0.015},
    "gpt-4o-mini": {"input": 0.00015,"output": 0.0006},
    "gpt-3.5-turbo":{"input": 0.0005,"output": 0.0015},
}

# Default model settings
DEFAULT_MODEL = os.getenv("DEFAULT_MODEL", "gpt-4o-mini")
DEFAULT_TEMPERATURE = float(os.getenv("DEFAULT_TEMPERATURE", "0.7"))
MAX_TOKENS = 4000  # Maximum tokens for completion

# RATE LIMITING

RATE_LIMIT_REQUESTS = 10
RATE_LIMIT_WINDOW = 60  # seconds

# CONVERSATION SETTINGS

CONVERSATION_SUMMARY_THRESHOLD = 10  # Messages before summarizing
MAX_HISTORY_MESSAGES = 6  # Number of previous messages to include in context

# RAG SETTINGS

CHUNK_SIZE = 1000
CHUNK_OVERLAP = 200
SIMILARITY_THRESHOLD = 0.9
TOP_K_DOCUMENTS = 5

# INPUT VALIDATION

MAX_INPUT_LENGTH = 2000
MAX_SUSPICIOUS_INPUT_LENGTH = 500

# RETRY SETTINGS

MAX_RETRY_ATTEMPTS = 3
INITIAL_RETRY_DELAY = 1.0  # seconds

# STREAMLIT PAGE CONFIGURATION

PAGE_TITLE = "AI Career Consultant"
PAGE_ICON = "💼"
LAYOUT = "wide"
INITIAL_SIDEBAR_STATE = "expanded"