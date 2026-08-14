import json
import random
import time
from pathlib import Path

from fastapi import APIRouter, HTTPException
from groq import APIStatusError, APITimeoutError

from src.config import LLM_STUB, LLM_ENABLED, GROQ_MODEL
from src.llm.client import groq_client
from src.llm.prompts import load_support_prompt
from src.llm.schemas import SupportRequest, SupportResponse


router = APIRouter(tags=["Support"])

PROMPT_VERSION = "support-v1"
LOG_PATH = Path("logs/llm_calls.jsonl")
QUARANTINE_PATH = Path("logs/quarantine.jsonl")


def log_llm_call(response, duration_ms, repaired=False):
    usage = getattr(response, "usage", None)

    entry = {
        "prompt_version": PROMPT_VERSION,
        "model": GROQ_MODEL,
        "input_tokens": getattr(usage, "prompt_tokens", 0),
        "output_tokens": getattr(usage, "completion_tokens", 0),
        "duration_ms": round(duration_ms, 2),
        "repaired": repaired,
    }

    LOG_PATH.parent.mkdir(parents=True, exist_ok=True)

    with LOG_PATH.open("a", encoding="utf-8") as f:
        f.write(json.dumps(entry) + "\n")


def call_groq(messages):
    delays = [1, 2, 4]

    for attempt in range(3):
        try:
            start = time.perf_counter()

            response = groq_client.chat.completions.create(
                model=GROQ_MODEL,
                messages=messages,
                temperature=0,
            )

            duration_ms = (time.perf_counter() - start) * 1000

            return response, duration_ms

        except APITimeoutError:
            if attempt == 2:
                raise

        except APIStatusError as error:
            status = error.status_code


            if status not in (429, 500, 502, 503, 504):
                raise

            if attempt == 2:
                raise


            retry_after = None

            if status == 429:
                headers = getattr(error, "response", None)

                if headers is not None:
                    retry_after = headers.headers.get("retry-after")

            if retry_after is not None:
                try:
                    delay = float(retry_after)
                except ValueError:
                    delay = delays[attempt]
            else:
                delay = delays[attempt] + random.uniform(0, 0.5)

            time.sleep(delay)

    raise RuntimeError("LLM request failed after retries")


@router.post("/support", response_model=SupportResponse)
def support(request: SupportRequest):


    if LLM_STUB:
        return SupportResponse(
            category="other",
            urgency="normal",
            confidence=0.1,
            reason="Stub response for testing.",
        )


    if not LLM_ENABLED:
        raise HTTPException(
            status_code=503,
            detail="LLM service is temporarily disabled",
        )

    prompt = load_support_prompt()


    try:
        response, duration_ms = call_groq([
            {
                "role": "system",
                "content": prompt,
            },
            {
                "role": "user",
                "content": request.text,
            },
        ])

    except APITimeoutError:
        raise HTTPException(
            status_code=504,
            detail="LLM request timed out",
        )

    except APIStatusError as error:
        raise HTTPException(
            status_code=error.status_code,
            detail="LLM request failed",
        )

    raw_output = response.choices[0].message.content

    # ---------------------------------------------------------
    # PARSE + VALIDATE
    # ---------------------------------------------------------

    try:
        data = json.loads(raw_output)

        result = SupportResponse.model_validate(data)

        # Successful first call
        log_llm_call(
            response=response,
            duration_ms=duration_ms,
            repaired=False,
        )

        return result

    except (json.JSONDecodeError, ValueError) as error:

        # -----------------------------------------------------
        # REPAIR CALL
        # -----------------------------------------------------

        try:
            repair_response, repair_duration_ms = call_groq([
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
            ])

        except APITimeoutError:
            raise HTTPException(
                status_code=504,
                detail="LLM repair request timed out",
            )

        except APIStatusError as repair_error:
            raise HTTPException(
                status_code=repair_error.status_code,
                detail="LLM repair request failed",
            )

        repaired_output = repair_response.choices[0].message.content

        # -----------------------------------------------------
        # VALIDATE REPAIRED OUTPUT
        # -----------------------------------------------------

        try:
            data = json.loads(repaired_output)

            result = SupportResponse.model_validate(data)


            log_llm_call(
                response=repair_response,
                duration_ms=repair_duration_ms,
                repaired=True,
            )

            return result

        except (json.JSONDecodeError, ValueError) as final_error:

            # -------------------------------------------------
            # QUARANTINE
            # -------------------------------------------------

            QUARANTINE_PATH.parent.mkdir(
                parents=True,
                exist_ok=True,
            )

            entry = {
                "input": request.text,
                "error": str(final_error),
                "prompt_version": PROMPT_VERSION,
                "raw_output": repaired_output,
            }

            with QUARANTINE_PATH.open(
                "a",
                encoding="utf-8",
            ) as f:
                f.write(
                    json.dumps(
                        entry,
                        ensure_ascii=False,
                    ) + "\n"
                )

            raise HTTPException(
                status_code=422,
                detail=f"Model output failed validation: {final_error}",
            )