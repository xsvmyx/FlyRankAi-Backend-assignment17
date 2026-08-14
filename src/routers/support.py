from fastapi import APIRouter

from src.config import LLM_STUB
from src.llm.schemas import SupportRequest, SupportResponse
from src.llm.prompts import load_support_prompt
from src.llm.client import groq_client

router = APIRouter(tags=["Support"])


@router.post("/support")
def support(request: SupportRequest):

    if LLM_STUB:
        return SupportResponse(
            category="other",
            urgency="normal",
            confidence=0.1,
            reason="Stub response for testing.",
        )

    prompt = load_support_prompt()

    response = groq_client.chat.completions.create(
        model="llama-3.1-8b-instant",
        temperature=0,
        messages=[
            {
                "role": "system",
                "content": prompt,
            },
            {
                "role": "user",
                "content": request.text,
            },
        ],
    )

    result = response.choices[0].message.content

    return result