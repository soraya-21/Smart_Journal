import json
from unittest.mock import MagicMock, patch

from django.test import TestCase

from analysis.llm.client import LLMAnalysisError
from analysis.llm.entry_analysis import analyze_entry
from analysis.llm.weekly_synthesis import synthesize_weekly


def _fake_gemini_response(payload: dict, status_code: int = 200) -> MagicMock:
    response = MagicMock()
    response.status_code = status_code
    response.json.return_value = {
        "candidates": [{"content": {"parts": [{"text": json.dumps(payload)}]}}]
    }
    return response


def _mock_http_client(post_return_value=None, post_side_effect=None) -> MagicMock:
    client = MagicMock()
    client.__enter__.return_value = client
    if post_side_effect is not None:
        client.post.side_effect = post_side_effect
    else:
        client.post.return_value = post_return_value
    return client


class AnalyzeEntryTests(TestCase):
    @patch("analysis.llm.client._http_client")
    def test_analyze_entry_success(self, mock_http_client_factory):
        mock_http_client_factory.return_value = _mock_http_client(
            _fake_gemini_response(
                {
                    "mood_score": 0.4,
                    "emotions": {"joy": 0.6},
                    "themes": ["work"],
                    "summary": "A decent day.",
                }
            )
        )

        result = analyze_entry("Today was a decent day at work.")

        self.assertEqual(result["mood_score"], 0.4)
        self.assertEqual(result["themes"], ["work"])
        self.assertIn("raw", result)

    @patch("analysis.llm.client._http_client")
    def test_analyze_entry_invalid_schema_raises(self, mock_http_client_factory):
        mock_http_client_factory.return_value = _mock_http_client(
            _fake_gemini_response(
                {"mood_score": "not-a-float", "emotions": {}, "themes": [], "summary": ""}
            )
        )

        with self.assertRaises(LLMAnalysisError):
            analyze_entry("Some entry")

    @patch("analysis.llm.client._http_client")
    def test_analyze_entry_blocked_by_safety_filter_raises(self, mock_http_client_factory):
        response = MagicMock()
        response.status_code = 200
        response.json.return_value = {"promptFeedback": {"blockReason": "SAFETY"}}
        mock_http_client_factory.return_value = _mock_http_client(response)

        with self.assertRaises(LLMAnalysisError):
            analyze_entry("Some entry")


class SynthesizeWeeklyTests(TestCase):
    @patch("analysis.llm.client._http_client")
    def test_synthesize_weekly_success(self, mock_http_client_factory):
        mock_http_client_factory.return_value = _mock_http_client(
            _fake_gemini_response(
                {
                    "narrative": "A steady week.",
                    "patterns": [{"theme": "work", "description": "Recurring stress"}],
                    "recommendations": ["Take breaks"],
                }
            )
        )

        result = synthesize_weekly(
            [{"entry_date": "2026-06-01", "mood_score": 0.1, "themes": ["work"]}],
            {"day_of_week_mood": {}, "top_themes": [], "trend": {"slope": None, "rolling_mean": []}},
        )

        self.assertEqual(result["narrative"], "A steady week.")
        self.assertEqual(result["patterns"][0]["theme"], "work")
