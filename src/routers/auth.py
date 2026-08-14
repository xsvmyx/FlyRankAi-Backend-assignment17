from fastapi import APIRouter
from src.schemas.authSchema import RegisterSchema, LoginSchema
from fastapi import HTTPException , status
import httpx
from src.config import SUPABASE_URL, SUPABASE_KEY


router = APIRouter(prefix="/auth", tags=["Auth"])

@router.post("/signup", status_code=status.HTTP_201_CREATED)
def signup(user: RegisterSchema):
    if user.email == "" or user.password == "":
        raise HTTPException(status_code=400, detail="Email and password are required")
    
    with httpx.Client() as client:
        response = client.post(
            url=f"{SUPABASE_URL}/auth/v1/signup",
            json={
                "email": user.email,
                "password": user.password,
            },
            headers={
                "apikey": SUPABASE_KEY,
                "Content-Type": "application/json",
            },
        )
        if response.status_code != 200:
            raise HTTPException(status_code=response.status_code, detail=response.json())
        
        data = response.json()
        return {
            "message": "Account Created Successfully",
            "user": data.get("user") or data
        }


@router.post("/login", status_code=status.HTTP_201_CREATED)
def login(user: LoginSchema):
    if user.email == "" or user.password == "":
        raise HTTPException(status_code=400, detail="Email and password are required")
    
    with httpx.Client() as client:
        response = client.post(
            url=f"{SUPABASE_URL}/auth/v1/token?grant_type=password",
            json={
                "email": user.email,
                "password": user.password,
            },
            headers={
                "apikey": SUPABASE_KEY,
                "Content-Type": "application/json",
            },
        )
        if response.status_code != 200:
            raise HTTPException(status_code=response.status_code, detail=response.json())
        
        data = response.json()
        return {
            "message": "Login Successful",
            "access_token": data.get("access_token"),
            "refresh_token": data.get("refresh_token"),
            "user": data.get("user") or data
        }
    