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


class TestVerifyClaims1To4:
    def test_claim_1_verdict_is_verified(self):
        result = main.verify_claim_1()
        assert result.claim_id == 1
        assert result.verdict == Verdict.VERIFIED

    def test_claim_1_has_billing_source(self):
        result = main.verify_claim_1()
        urls = [s.url for s in result.sources]
        assert any("cloud.google.com/billing" in url for url in urls)

    def test_claim_2_verdict_is_verified(self):
        result = main.verify_claim_2()
        assert result.claim_id == 2
        assert result.verdict == Verdict.VERIFIED

    def test_claim_2_references_api_keys_doc(self):
        result = main.verify_claim_2()
        urls = [s.url for s in result.sources]
        assert any("api-keys" in url or "apikeys" in url or "apis" in url or "authentication" in url for url in urls)

    def test_claim_3_verdict_is_verified(self):
        result = main.verify_claim_3()
        assert result.claim_id == 3
        assert result.verdict == Verdict.VERIFIED

    def test_claim_3_references_bigquery_export(self):
        result = main.verify_claim_3()
        full_text = result.reasoning + " ".join(s.url for s in result.sources)
        assert "bigquery" in full_text.lower() or "export" in full_text.lower()

    def test_claim_4_verdict_is_verified(self):
        result = main.verify_claim_4()
        assert result.claim_id == 4
        assert result.verdict == Verdict.VERIFIED

    def test_claim_4_references_count_tokens(self):
        result = main.verify_claim_4()
        full_text = result.reasoning + " ".join(s.url for s in result.sources)
        assert "counttoken" in full_text.lower() or "count_token" in full_text.lower() or "countTokens" in full_text

    def test_each_claim_1_to_4_has_at_least_one_source(self):
        for fn in [main.verify_claim_1, main.verify_claim_2, main.verify_claim_3, main.verify_claim_4]:
            result = fn()
            assert len(result.sources) >= 1

    def test_each_source_url_starts_with_https(self):
        for fn in [main.verify_claim_1, main.verify_claim_2, main.verify_claim_3, main.verify_claim_4]:
            result = fn()
            for src in result.sources:
                assert src.url.startswith("https://"), f"Bad URL in claim {result.claim_id}: {src.url}"


class TestVerifyClaim5:
    def test_claim_5_verdict_is_not_verified(self):
        result = main.verify_claim_5()
        assert result.claim_id == 5
        assert result.verdict == Verdict.NOT_VERIFIED

    def test_claim_5_references_resource_manager(self):
        result = main.verify_claim_5()
        urls = [s.url for s in result.sources]
        assert any("resource-manager" in url for url in urls)

    def test_claim_5_mentions_quota_in_reasoning(self):
        result = main.verify_claim_5()
        assert "quota" in result.reasoning.lower()

    def test_claim_5_notes_mention_default_limit(self):
        result = main.verify_claim_5()
        assert "30" in result.notes

    def test_verify_all_claims_returns_five_results(self):
        results = main.verify_all_claims()
        assert len(results) == 5
        ids = [r.claim_id for r in results]
        assert ids == [1, 2, 3, 4, 5]

    def test_all_sources_have_https_urls(self):
        result = main.verify_claim_5()
        for src in result.sources:
            assert src.url.startswith("https://"), f"Bad URL: {src.url}"


class TestReportPrinter:
    def _make_result(self, claim_id: int, verdict) -> main.VerificationResult:
        return main.VerificationResult(
            claim_id=claim_id,
            claim_text=f"Test claim {claim_id}",
            verdict=verdict,
            reasoning="Test reasoning",
            sources=[main.Source(url="https://example.com", description="Test")],
            notes="Test note"
        )

    def test_print_result_shows_claim_id(self, capsys):
        result = self._make_result(1, Verdict.VERIFIED)
        main.print_result(result)
        captured = capsys.readouterr()
        assert "CLAIM 1" in captured.out

    def test_print_result_shows_verdict(self, capsys):
        result = self._make_result(2, Verdict.NOT_VERIFIED)
        main.print_result(result)
        captured = capsys.readouterr()
        assert "NOT VERIFIED" in captured.out

    def test_print_result_shows_source_url(self, capsys):
        result = self._make_result(1, Verdict.VERIFIED)
        main.print_result(result)
        captured = capsys.readouterr()
        assert "https://example.com" in captured.out

    def test_print_result_shows_notes(self, capsys):
        result = self._make_result(1, Verdict.VERIFIED)
        main.print_result(result)
        captured = capsys.readouterr()
        assert "Test note" in captured.out

    def test_print_summary_shows_all_five_claims(self, capsys):
        results = [
            self._make_result(1, Verdict.VERIFIED),
            self._make_result(2, Verdict.VERIFIED),
            self._make_result(3, Verdict.VERIFIED),
            self._make_result(4, Verdict.VERIFIED),
            self._make_result(5, Verdict.NOT_VERIFIED),
        ]
        main.print_summary(results)
        captured = capsys.readouterr()
        for i in range(1, 6):
            assert f"Claim {i}" in captured.out

    def test_print_report_includes_header(self, capsys):
        results = main.verify_all_claims()
        main.print_report(results)
        captured = capsys.readouterr()
        assert "GEMINI API BILLING INVESTIGATION REPORT" in captured.out


class TestApiCapabilityCheck:
    def test_run_capability_check_returns_two_results(self, mocker):
        mock_sdk = mocker.patch("main.genai_sdk")
        mock_client = MagicMock()
        mock_client.models.generate_content.return_value.text = "API check OK"
        mock_client.models.count_tokens.return_value.total_tokens = 5
        mock_sdk.Client.return_value = mock_client

        results = main.run_capability_check("fake-key")
        assert len(results) == 2

    def test_generate_content_check_returns_supported_true_on_success(self, mocker):
        mock_client = MagicMock()
        mock_client.models.generate_content.return_value.text = "API check OK"

        result = main.check_generate_content(mock_client)
        assert result.capability == "generate_content"
        assert result.supported is True
        assert "API check OK" in result.details

    def test_generate_content_check_returns_supported_false_on_error(self, mocker):
        mock_client = MagicMock()
        mock_client.models.generate_content.side_effect = Exception("API error")

        result = main.check_generate_content(mock_client)
        assert result.supported is False
        assert result.error == "API error"

    def test_count_tokens_check_returns_supported_true_on_success(self, mocker):
        mock_client = MagicMock()
        mock_client.models.count_tokens.return_value.total_tokens = 5

        result = main.check_token_counting(mock_client)
        assert result.capability == "count_tokens"
        assert result.supported is True
        assert "5" in result.details

    def test_count_tokens_check_returns_supported_false_on_error(self, mocker):
        mock_client = MagicMock()
        mock_client.models.count_tokens.side_effect = Exception("Token error")

        result = main.check_token_counting(mock_client)
        assert result.supported is False
        assert result.error == "Token error"


class TestCLI:
    def test_show_menu_returns_1_on_input_1(self, monkeypatch):
        monkeypatch.setattr("builtins.input", lambda _: "1")
        assert main.show_menu() == 1

    def test_show_menu_returns_3_on_input_3(self, monkeypatch):
        monkeypatch.setattr("builtins.input", lambda _: "3")
        assert main.show_menu() == 3

    def test_show_menu_retries_on_invalid_input(self, monkeypatch):
        responses = iter(["x", "99", "2"])
        monkeypatch.setattr("builtins.input", lambda _: next(responses))
        assert main.show_menu() == 2

    def test_main_docs_only_mode_prints_report(self, monkeypatch, capsys):
        monkeypatch.setattr("builtins.input", lambda _: "1")
        main.main()
        captured = capsys.readouterr()
        assert "CLAIM 1" in captured.out
        assert "CLAIM 5" in captured.out
        assert "SUMMARY" in captured.out
