from fastapi import FastAPI
from src.routers import auth , infos
from src.config import SUPABASE_URL, SUPABASE_KEY 
from src.database import supabase

app = FastAPI(
    title="FlyRank API",
    description="FlyRank API",
    version="1.0.0",
)



app.include_router(auth.router)
app.include_router(infos.router)

@app.get("/")
def read_root():
    return {"message": "Welcome to the FlyRank API"}

@app.get("/health")
def health_check():
    return {"status": "ok"}





