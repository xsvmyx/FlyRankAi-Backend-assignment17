import json
import random
import time

from fastapi import HTTPException
from groq import APIStatusError, APITimeoutError

from src.config import GROQ_MODEL, LLM_ENABLED, LLM_STUB
from src.llm.client import groq_client
from src.llm.logger import log_llm_call, log_quarantine
from src.llm.prompts import load_support_prompt
from src.llm.schemas import SupportRequest, SupportResponse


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


def process_support_request(request: SupportRequest) -> SupportResponse:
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

            log_quarantine(
                input_text=request.text,
                error_msg=str(final_error),
                repaired_output=repaired_output,
            )

            raise HTTPException(
                status_code=422,
                detail=f"Model output failed validation: {final_error}",
            )
