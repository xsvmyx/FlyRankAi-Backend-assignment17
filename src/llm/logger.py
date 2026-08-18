import json
from pathlib import Path

from src.config import GROQ_MODEL

PROMPT_VERSION = "support-v1"
LOG_PATH = Path("logs/llm_calls.jsonl")
QUARANTINE_PATH = Path("logs/quarantine.jsonl")


def log_llm_call(response, duration_ms: float, repaired: bool = False):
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


def log_quarantine(input_text: str, error_msg: str, repaired_output: str):
    QUARANTINE_PATH.parent.mkdir(parents=True, exist_ok=True)

    entry = {
        "input": input_text,
        "error": error_msg,
        "prompt_version": PROMPT_VERSION,
        "raw_output": repaired_output,
    }

    with QUARANTINE_PATH.open("a", encoding="utf-8") as f:
        f.write(json.dumps(entry, ensure_ascii=False) + "\n")
