import json

from fastapi import APIRouter, HTTPException

from src.config import LLM_STUB, GROQ_MODEL
from src.llm.schemas import SupportRequest, SupportResponse
from src.llm.prompts import load_support_prompt
from src.llm.client import groq_client
from pathlib import Path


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

    prompt = load_support_prompt()

    response = groq_client.chat.completions.create(
        model=GROQ_MODEL,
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
        temperature=0,
    )

    raw_output = response.choices[0].message.content

    
    try:
        data = json.loads(raw_output)
        result = SupportResponse.model_validate(data)
        return result

    except (json.JSONDecodeError, ValueError) as error:

        
        repair_response = groq_client.chat.completions.create(
            model=GROQ_MODEL,
            messages=[
                {
                    "role": "system",
                    "content": prompt,
                },
                {
                    "role": "user",
                    "content": request.text,
                },
                {
                    "role": "assistant",
                    "content": raw_output,
                },
                {
                    "role": "user",
                    "content": (
                        f"Your previous answer was rejected for this reason: {error}\n"
                        "Return only corrected JSON matching the schema."
                    ),
                },
            ],
            temperature=0,
        )

        repaired_output = repair_response.choices[0].message.content

        try:
            data = json.loads(repaired_output)
            result = SupportResponse.model_validate(data)
            return result

        except (json.JSONDecodeError, ValueError) as final_error:
                
            quarantine_path = Path("logs/quarantine.jsonl")
            quarantine_path.parent.mkdir(parents=True, exist_ok=True)

            entry = {
                "input": request.text,
                "error": str(final_error),
                "prompt_version": "support-v1",
                "raw_output": repaired_output,
            }

            with quarantine_path.open("a", encoding="utf-8") as f:
                f.write(json.dumps(entry, ensure_ascii=False) + "\n")

            raise HTTPException(
                status_code=422,
                detail=f"Model output failed validation: {final_error}",
            )