import json
import logging
import time

import httpx
from django.conf import settings

logger = logging.getLogger(__name__)

GEMINI_API_BASE = "https://generativelanguage.googleapis.com/v1beta"
RETRYABLE_STATUS_CODES = {429, 500, 502, 503, 504}


class LLMAnalysisError(Exception):
    """Raised when the LLM call fails deterministically (bad request, invalid schema)."""


def _http_client() -> httpx.Client:
    if not settings.GEMINI_VERIFY_SSL:
        logger.warning(
            "GEMINI_VERIFY_SSL is disabled, TLS certificate verification is skipped "
            "for Gemini API calls. Intended for local dev behind a TLS-intercepting "
            "corporate proxy only, not for production."
        )
        return httpx.Client(verify=False)
    return httpx.Client()


def call_gemini_json(
    system_prompt: str,
    user_prompt: str,
    model: str | None = None,
    max_retries: int = 3,
    timeout: float = 30.0,
) -> dict:
    model = model or settings.GEMINI_MODEL
    url = f"{GEMINI_API_BASE}/models/{model}:generateContent"
    payload = {
        "contents": [{"role": "user", "parts": [{"text": user_prompt}]}],
        "systemInstruction": {"parts": [{"text": system_prompt}]},
        "generationConfig": {"responseMimeType": "application/json"},
    }
    backoffs = [1, 4, 9]
    last_error: Exception | None = None

    with _http_client() as client:
        for attempt in range(max_retries):
            try:
                response = client.post(
                    url,
                    params={"key": settings.GEMINI_API_KEY},
                    json=payload,
                    timeout=timeout,
                )
            except httpx.TransportError as exc:
                last_error = exc
                logger.warning(
                    "Gemini call failed (attempt %s/%s): %s", attempt + 1, max_retries, exc
                )
                if attempt < max_retries - 1:
                    time.sleep(backoffs[min(attempt, len(backoffs) - 1)])
                continue

            if response.status_code in RETRYABLE_STATUS_CODES:
                last_error = Exception(f"HTTP {response.status_code}: {response.text}")
                logger.warning(
                    "Gemini call failed (attempt %s/%s): %s", attempt + 1, max_retries, last_error
                )
                if attempt < max_retries - 1:
                    time.sleep(backoffs[min(attempt, len(backoffs) - 1)])
                continue

            if response.status_code >= 400:
                raise LLMAnalysisError(
                    f"Gemini call failed with status {response.status_code}: {response.text}"
                )

            try:
                data = response.json()
                candidates = data.get("candidates")
                if not candidates:
                    block_reason = data.get("promptFeedback", {}).get("blockReason", "unknown")
                    raise LLMAnalysisError(
                        f"Gemini returned no candidates (blockReason={block_reason})"
                    )
                text = candidates[0]["content"]["parts"][0]["text"]
                return json.loads(text)
            except (json.JSONDecodeError, KeyError, IndexError) as exc:
                raise LLMAnalysisError(f"Non-retryable LLM failure: {exc}") from exc

    raise LLMAnalysisError(f"Gemini call failed after {max_retries} attempts: {last_error}")
