from fastapi import APIRouter

from src.config import LLM_STUB
from src.llm.schemas import SupportRequest, SupportResponse


router = APIRouter(tags=["Support"])


@router.post("/support", response_model=SupportResponse)
def support(request: SupportRequest):

    if LLM_STUB:
        return SupportResponse(
            category="other",
            urgency="normal",
            confidence=0.1,
            reason="Stub response for testing.",
        )


       