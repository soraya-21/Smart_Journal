import json

from pydantic import BaseModel, ValidationError

from analysis.llm.client import LLMAnalysisError, call_gemini_json
from analysis.llm.prompts import WEEKLY_SYNTHESIS_SYSTEM_PROMPT


class WeeklyPattern(BaseModel):
    theme: str
    description: str


class WeeklySynthesisSchema(BaseModel):
    narrative: str
    patterns: list[WeeklyPattern]
    recommendations: list[str]


def synthesize_weekly(entries_payload: list[dict], stats_summary: dict) -> dict:
    user_prompt = json.dumps(
        {"entries": entries_payload, "stats_summary": stats_summary}, default=str
    )
    raw = call_gemini_json(WEEKLY_SYNTHESIS_SYSTEM_PROMPT, user_prompt)
    try:
        validated = WeeklySynthesisSchema(**raw)
    except ValidationError as exc:
        raise LLMAnalysisError(f"Weekly synthesis response failed schema validation: {exc}") from exc
    return {**validated.model_dump(), "raw": raw}
