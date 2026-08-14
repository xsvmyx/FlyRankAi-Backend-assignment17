from supabase import create_client, Client
from src.config import SUPABASE_URL, SUPABASE_KEY
from src.settings import logger

try:
    supabase: Client = create_client(
        SUPABASE_URL,
        SUPABASE_KEY
    )



    logger.info("Supabase connection successful")

except Exception as e:
    logger.error("Supabase connection failed: %s", e)
    raise