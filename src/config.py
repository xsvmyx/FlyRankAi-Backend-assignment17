import os
from dotenv import load_dotenv

load_dotenv()

SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_KEY")
PORT = os.getenv("PORT")

if not SUPABASE_URL or not SUPABASE_KEY or not PORT:
    raise RuntimeError("config.py: Missing Supabase Variables")
else:
    print("Supabase Variables Loaded Successfully")
    print("Port: ", PORT)