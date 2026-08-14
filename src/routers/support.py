from fastapi import APIRouter


router = APIRouter(tags=["Support"])


@router.get("/support")
def support():
    return {"message": "Support"}