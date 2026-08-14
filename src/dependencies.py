from fastapi import Depends
from fastapi.responses import JSONResponse
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from src.database import supabase


security = HTTPBearer(auto_error=False)


def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(security),
):
    if credentials is None or not credentials.credentials:
        return JSONResponse(
            status_code=401,
            content={"error": "Access token required"},
        )

    token = credentials.credentials

    try:
        response = supabase.auth.get_user(token)
        return response.user

    except Exception:
        return JSONResponse(
            status_code=401,
            content={"error": "Invalid access token"},
        )