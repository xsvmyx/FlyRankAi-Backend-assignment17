from fastapi import APIRouter , Depends
from fastapi.responses import JSONResponse
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer


router = APIRouter(tags=["Infos"])

security = HTTPBearer(auto_error=False)



@router.get("/public/info")
def public_info():
    return {"message": "Hello Stranger"}



@router.get("/protected/profile")
def protected_profile(
    credentials: HTTPAuthorizationCredentials | None = Depends(security),
):
    if credentials is None or not credentials.credentials:
        return JSONResponse(
            status_code=401,
            content={"error": "Access token required"},
        )

    token = credentials.credentials

    return {"message": "Access token received"}