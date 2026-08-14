from fastapi import APIRouter, Depends

from src.dependencies import get_current_user

router = APIRouter(tags=["Infos"])


@router.get("/public/info")
def public_info():
    return {"message": "Hello Stranger"}


@router.get("/protected/profile")
def protected_profile(user=Depends(get_current_user)):
    return {
        "id": user.id,
        "email": user.email,
        "created_at": user.created_at,
    }