import pytest
import sys
import os
from unittest.mock import MagicMock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import main
from main import Verdict, Source, VerificationResult, ApiCheckResult


class TestVerdict:
    def test_all_four_values_exist(self):
        assert Verdict.VERIFIED.value == "VERIFIED"
        assert Verdict.PARTIALLY_VERIFIED.value == "PARTIALLY VERIFIED"
        assert Verdict.NOT_VERIFIED.value == "NOT VERIFIED"
        assert Verdict.NOT_SUPPORTED.value == "NOT SUPPORTED BY OFFICIAL DOCS"


class TestSource:
    def test_source_stores_url_and_description(self):
        src = Source(
            url="https://cloud.google.com/billing/docs/concepts",
            description="Cloud Billing concepts"
        )
        assert src.url == "https://cloud.google.com/billing/docs/concepts"
        assert src.description == "Cloud Billing concepts"


class TestVerificationResult:
    def test_result_stores_all_fields(self):
        src = Source(url="https://example.com", description="Test source")
        result = VerificationResult(
            claim_id=1,
            claim_text="Test claim",
            verdict=Verdict.VERIFIED,
            reasoning="Test reasoning",
            sources=[src],
            notes="Test note"
        )
        assert result.claim_id == 1
        assert result.claim_text == "Test claim"
        assert result.verdict == Verdict.VERIFIED
        assert result.reasoning == "Test reasoning"
        assert len(result.sources) == 1
        assert result.notes == "Test note"

    def test_notes_defaults_to_empty_string(self):
        result = VerificationResult(
            claim_id=1,
            claim_text="Test",
            verdict=Verdict.NOT_VERIFIED,
            reasoning="Test",
            sources=[]
        )
        assert result.notes == ""


class TestApiCheckResult:
    def test_result_stores_capability_and_status(self):
        result = ApiCheckResult(
            capability="generate_content",
            supported=True,
            details="Response: OK"
        )
        assert result.capability == "generate_content"
        assert result.supported is True
        assert result.details == "Response: OK"
        assert result.error is None

    def test_error_field_optional(self):
        result = ApiCheckResult(
            capability="count_tokens",
            supported=False,
            details="",
            error="API error"
        )
        assert result.error == "API error"


class TestLoadApiKey:
    def test_loads_gemini_api_key_from_env(self, monkeypatch):
        monkeypatch.setenv("GEMINI_API_KEY", "test-key-gemini")
        monkeypatch.delenv("GOOGLE_API_KEY", raising=False)
        assert main.load_api_key() == "test-key-gemini"

    def test_loads_google_api_key_as_fallback(self, monkeypatch):
        monkeypatch.delenv("GEMINI_API_KEY", raising=False)
        monkeypatch.setenv("GOOGLE_API_KEY", "test-key-google")
        assert main.load_api_key() == "test-key-google"

    def test_gemini_key_takes_precedence_over_google(self, monkeypatch):
        monkeypatch.setenv("GEMINI_API_KEY", "gemini-wins")
        monkeypatch.setenv("GOOGLE_API_KEY", "google-loses")
        assert main.load_api_key() == "gemini-wins"

    def test_returns_none_when_no_env_vars(self, monkeypatch):
        monkeypatch.delenv("GEMINI_API_KEY", raising=False)
        monkeypatch.delenv("GOOGLE_API_KEY", raising=False)
        assert main.load_api_key() is None
