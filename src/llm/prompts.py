from pathlib import Path


PROMPT_PATH = Path(__file__).resolve().parents[2] / "prompts" / "support-v1.md"


def load_support_prompt() -> str:
    return PROMPT_PATH.read_text(encoding="utf-8")