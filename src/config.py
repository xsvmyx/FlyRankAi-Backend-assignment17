import os
from dotenv import load_dotenv
from src.settings import logger

load_dotenv()

SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_KEY")
PORT = os.getenv("PORT")

if not SUPABASE_URL or not SUPABASE_KEY or not PORT:
    raise RuntimeError("config.py: Missing Supabase Variables")
else:
    logger.info("Supabase Variables Loaded Successfully")
    logger.info("Port: %s", PORT)


GROQ_API_KEY = os.getenv("GROQ_API_KEY")
GROQ_MODEL = os.getenv("GROQ_MODEL")


if not GROQ_API_KEY or not GROQ_MODEL:
    raise RuntimeError("config.py: Missing Groq Variables")
else:
    logger.info("Groq Variables Loaded Successfully")
    logger.info("Groq Model: %s", GROQ_MODEL)


LLM_STUB = os.getenv("LLM_STUB", "0") == "1"
LLM_ENABLED = os.getenv("LLM_ENABLED", "true").lower() == "true"
CASES_PATH = "evals/cases.json"