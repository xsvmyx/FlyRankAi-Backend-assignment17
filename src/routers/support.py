from fastapi import APIRouter , Depends
from src.dependencies import get_current_user
from src.llm.schemas import SupportRequest, SupportResponse
from src.llm.service import process_support_request

router = APIRouter(tags=["Support"])


@router.post("/support", response_model=SupportResponse)
def support(request: SupportRequest,user=Depends(get_current_user)) -> SupportResponse:
    return process_support_request(request)