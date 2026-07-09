from pydantic import BaseModel, ValidationError

from analysis.llm.client import LLMAnalysisError, call_gemini_json
from analysis.llm.prompts import ENTRY_ANALYSIS_SYSTEM_PROMPT


class EntryAnalysisSchema(BaseModel):
    mood_score: float
    emotions: dict[str, float]
    themes: list[str]
    summary: str


def analyze_entry(entry_text: str) -> dict:
    raw = call_gemini_json(ENTRY_ANALYSIS_SYSTEM_PROMPT, entry_text)
    try:
        validated = EntryAnalysisSchema(**raw)
    except ValidationError as exc:
        raise LLMAnalysisError(f"Entry analysis response failed schema validation: {exc}") from exc
    return {**validated.model_dump(), "raw": raw}
