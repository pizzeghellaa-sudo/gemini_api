# Gemini Billing Investigation Tool — Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build a single-file Python 3 console app that evaluates five billing/API claims against official Google documentation and prints a structured verdict report.

**Architecture:** All logic lives in `main.py`, organized into six sections (config, models, verification engine, Gemini client, report printer, CLI). Tests live in `tests/test_main.py` and import from `main` directly. The verification engine hard-codes claims 1–4 as VERIFIED (supported by `gemini_extended.md` analysis) and evaluates claim 5 against documented project quota limits.

**Tech Stack:** Python 3.10+, `google-generativeai` SDK (optional Gemini calls), `pytest` + `pytest-mock` (tests), no web framework.

---

## File Map

| File | Responsibility |
|---|---|
| `main.py` | Single-file app — all sections below |
| `requirements.txt` | Runtime + dev dependencies |
| `tests/test_main.py` | All pytest tests |
| `README.md` | Usage, claim→doc URL mapping, example output |

---

## Task 1: Scaffolding

**Files:**
- Create: `requirements.txt`
- Create: `tests/__init__.py`
- Create: `main.py` (skeleton only)

- [ ] **Step 1: Write `requirements.txt`**

```
google-generativeai>=0.8.0
pytest>=8.0.0
pytest-mock>=3.12.0
```

- [ ] **Step 2: Create `tests/__init__.py`**

Empty file — makes `tests/` a package so pytest discovers it cleanly.

```
(empty)
```

- [ ] **Step 3: Create `main.py` skeleton**

```python
#!/usr/bin/env python3
"""
Gemini API Billing & Cost Investigation Tool

Evaluates five claims about Gemini API and Google Cloud billing
against official Google documentation. Prints a structured verdict report.

Usage:
    python main.py
    GEMINI_API_KEY=your_key python main.py
"""

from __future__ import annotations

import os
import sys
import textwrap
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Optional


# ─── Section 1: Config ───────────────────────────────────────────────────────
# ─── Section 2: Data Models ──────────────────────────────────────────────────
# ─── Section 3: Verification Engine ──────────────────────────────────────────
# ─── Section 4: Gemini API Capability Check ──────────────────────────────────
# ─── Section 5: Report Printer ───────────────────────────────────────────────
# ─── Section 6: CLI ──────────────────────────────────────────────────────────


if __name__ == "__main__":
    main()
```

- [ ] **Step 4: Install dependencies**

```bash
pip install -r requirements.txt
```

Expected: packages install without error.

- [ ] **Step 5: Verify Python version**

```bash
python --version
```

Expected: Python 3.10 or higher.

- [ ] **Step 6: Commit**

```bash
git add requirements.txt tests/__init__.py main.py
git commit -m "chore: scaffold gemini billing investigation tool"
```

---

## Task 2: Data Models

**Files:**
- Modify: `main.py` — Section 2: Data Models
- Create: `tests/test_main.py` — model tests

- [ ] **Step 1: Write failing tests**

Create `tests/test_main.py`:

```python
import pytest
import sys
import os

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
```

- [ ] **Step 2: Run tests — confirm they fail**

```bash
pytest tests/test_main.py -v
```

Expected: `ImportError` or `AttributeError` — models not defined yet.

- [ ] **Step 3: Implement models in `main.py` Section 2**

Replace `# ─── Section 2: Data Models` with:

```python
# ─── Section 2: Data Models ──────────────────────────────────────────────────

class Verdict(Enum):
    VERIFIED = "VERIFIED"
    PARTIALLY_VERIFIED = "PARTIALLY VERIFIED"
    NOT_VERIFIED = "NOT VERIFIED"
    NOT_SUPPORTED = "NOT SUPPORTED BY OFFICIAL DOCS"


@dataclass
class Source:
    url: str
    description: str


@dataclass
class VerificationResult:
    claim_id: int
    claim_text: str
    verdict: Verdict
    reasoning: str
    sources: list[Source]
    notes: str = ""


@dataclass
class ApiCheckResult:
    capability: str
    supported: bool
    details: str
    error: Optional[str] = None
```

- [ ] **Step 4: Run tests — confirm they pass**

```bash
pytest tests/test_main.py -v
```

Expected: All 8 tests PASS.

- [ ] **Step 5: Commit**

```bash
git add main.py tests/test_main.py
git commit -m "feat: add data models (Verdict, Source, VerificationResult, ApiCheckResult)"
```

---

## Task 3: Config Loader

**Files:**
- Modify: `main.py` — Section 1: Config
- Modify: `tests/test_main.py` — add config tests

- [ ] **Step 1: Write failing tests**

Append to `tests/test_main.py`:

```python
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
```

- [ ] **Step 2: Run tests — confirm they fail**

```bash
pytest tests/test_main.py::TestLoadApiKey -v
```

Expected: `AttributeError: module 'main' has no attribute 'load_api_key'`

- [ ] **Step 3: Implement config section in `main.py`**

Replace `# ─── Section 1: Config` with:

```python
# ─── Section 1: Config ───────────────────────────────────────────────────────

def load_api_key() -> Optional[str]:
    """Read GEMINI_API_KEY or GOOGLE_API_KEY from environment variables."""
    return os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY") or None


def ask_api_key_source() -> Optional[str]:
    """Interactively prompt user to choose API key source. Returns key or None."""
    print("\nAPI Key Configuration:")
    print("  1) Use environment variable (GEMINI_API_KEY / GOOGLE_API_KEY)")
    print("  2) Enter key manually")
    print("  3) Continue without key (docs-only mode)")

    while True:
        choice = input("Choice [1-3]: ").strip()
        if choice == "1":
            key = load_api_key()
            if key:
                masked = key[:6] + "..." + key[-4:] if len(key) > 10 else "***"
                print(f"  API key loaded: {masked}")
                return key
            print("  No key found in environment variables.")
            return None
        elif choice == "2":
            key = input("  Enter API key: ").strip()
            return key if key else None
        elif choice == "3":
            return None
        else:
            print("  Invalid choice. Enter 1, 2, or 3.")
```

- [ ] **Step 4: Run tests — confirm they pass**

```bash
pytest tests/test_main.py::TestLoadApiKey -v
```

Expected: All 4 tests PASS.

- [ ] **Step 5: Commit**

```bash
git add main.py tests/test_main.py
git commit -m "feat: add config loader (load_api_key, ask_api_key_source)"
```

---

## Task 4: Verification Engine — Claims 1–4

**Files:**
- Modify: `main.py` — Section 3: Verification Engine
- Modify: `tests/test_main.py` — add claim verification tests

- [ ] **Step 1: Write failing tests**

Append to `tests/test_main.py`:

```python
class TestVerifyClaims1To4:
    def test_claim_1_verdict_is_verified(self):
        result = main.verify_claim_1()
        assert result.claim_id == 1
        assert result.verdict == Verdict.VERIFIED

    def test_claim_1_has_billing_concepts_source(self):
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
        assert any("api-keys" in url or "apikeys" in url or "apis" in url for url in urls)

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

    def test_verify_all_claims_returns_five_results(self):
        results = main.verify_all_claims()
        assert len(results) == 5
        ids = [r.claim_id for r in results]
        assert ids == [1, 2, 3, 4, 5]

    def test_each_result_has_at_least_one_source(self):
        for result in main.verify_all_claims():
            assert len(result.sources) >= 1, f"Claim {result.claim_id} has no sources"

    def test_each_source_has_valid_url(self):
        for result in main.verify_all_claims():
            for src in result.sources:
                assert src.url.startswith("https://"), (
                    f"Claim {result.claim_id} source URL invalid: {src.url}"
                )
```

- [ ] **Step 2: Run tests — confirm they fail**

```bash
pytest tests/test_main.py::TestVerifyClaims1To4 -v
```

Expected: `AttributeError` — functions not defined yet.

- [ ] **Step 3: Implement claims 1–4 in `main.py` Section 3**

Replace `# ─── Section 3: Verification Engine` with:

```python
# ─── Section 3: Verification Engine ──────────────────────────────────────────

def verify_claim_1() -> VerificationResult:
    return VerificationResult(
        claim_id=1,
        claim_text=(
            "Gemini costs are tracked at the project level, not at the API key level."
        ),
        verdict=Verdict.VERIFIED,
        reasoning=(
            "Official Cloud Billing documentation confirms that costs are aggregated "
            "at the Google Cloud project level. API keys authenticate requests to a "
            "project and usage is billed to the billing account associated with that "
            "project. There is no per-API-key cost attribution in Google Cloud Billing. "
            "The Cloud Billing API exposes project-level billing info via: "
            "GET https://cloudbilling.googleapis.com/v1/projects/PROJECT_ID/billingInfo"
        ),
        sources=[
            Source(
                url="https://cloud.google.com/billing/docs/concepts",
                description="Cloud Billing concepts — billing account linked to projects, not to keys",
            ),
            Source(
                url="https://cloud.google.com/billing/docs/how-to/get-projects",
                description="Listing projects associated with a billing account",
            ),
            Source(
                url="https://cloud.google.com/billing/docs/reference/rest/v1/projects/getBillingInfo",
                description="Cloud Billing REST API — projects.getBillingInfo",
            ),
        ],
        notes=(
            "To isolate costs per team or service, use separate Google Cloud projects "
            "or apply resource labels and filter the billing export by label."
        ),
    )


def verify_claim_2() -> VerificationResult:
    return VerificationResult(
        claim_id=2,
        claim_text=(
            "Multiple API keys can exist within one project, but cost breakdown is "
            "per project, not per key."
        ),
        verdict=Verdict.VERIFIED,
        reasoning=(
            "Google Cloud allows multiple API keys per project. API keys serve as "
            "authentication tokens that identify the calling project; they carry no "
            "billing identity of their own. Cloud Billing aggregates all charges under "
            "the project regardless of which key was used. There is no native mechanism "
            "to split billing by API key. Workarounds include per-request logging "
            "(recording key + token count + metadata) or using one project per key/service."
        ),
        sources=[
            Source(
                url="https://cloud.google.com/docs/authentication/api-keys",
                description="API keys overview — keys identify the project, not the caller",
            ),
            Source(
                url="https://cloud.google.com/billing/docs/concepts",
                description="Cloud Billing concepts — billing is project-scoped",
            ),
            Source(
                url="https://ai.google.dev/gemini-api/docs/api-key",
                description="Gemini API key documentation",
            ),
        ],
        notes=(
            "Workaround A: log (api_key, tokens_used, timestamp) per request and "
            "multiply by the published price per token for an approximate per-key cost. "
            "Workaround B: one Google Cloud project per service/key for exact billing isolation."
        ),
    )


def verify_claim_3() -> VerificationResult:
    return VerificationResult(
        claim_id=3,
        claim_text=(
            "Google Cloud Billing APIs / official Cloud Billing mechanisms, rather "
            "than the Gemini API itself, are the correct way to query costs programmatically."
        ),
        verdict=Verdict.VERIFIED,
        reasoning=(
            "The Gemini API (generativelanguage.googleapis.com) exposes no billing or "
            "cost endpoints. Official Google guidance for programmatic cost retrieval is "
            "to enable Cloud Billing export to BigQuery and query the exported tables "
            "(gcp_billing_export_v1_* for standard costs, "
            "gcp_billing_export_resource_v1_* for detailed/label-based costs). "
            "The Cloud Billing REST API also provides project billing info but not "
            "itemized dollar amounts. BigQuery export is the recommended path for "
            "detailed cost analysis."
        ),
        sources=[
            Source(
                url="https://cloud.google.com/billing/docs/how-to/export-data-bigquery",
                description="Export Cloud Billing data to BigQuery — official guide",
            ),
            Source(
                url="https://cloud.google.com/billing/docs/reference/rest",
                description="Cloud Billing REST API reference",
            ),
            Source(
                url="https://ai.google.dev/gemini-api/docs",
                description="Gemini API documentation — no billing/cost endpoints listed",
            ),
        ],
        notes=(
            "BigQuery billing export tables: "
            "gcp_billing_export_v1_BILLING_ACCOUNT_ID (standard), "
            "gcp_billing_export_resource_v1_BILLING_ACCOUNT_ID (detailed with labels). "
            "Filter by service.description = 'Vertex AI' or 'Generative Language API' "
            "to isolate Gemini charges."
        ),
    )


def verify_claim_4() -> VerificationResult:
    return VerificationResult(
        claim_id=4,
        claim_text=(
            "The Gemini API itself does not expose a cost endpoint; token counts are "
            "available but dollar-value cost reporting is not exposed there."
        ),
        verdict=Verdict.VERIFIED,
        reasoning=(
            "A review of the Gemini API reference (ai.google.dev/gemini-api/docs) "
            "shows no endpoint that returns dollar-value cost data. The API does "
            "expose token counting via POST .../models/MODEL:countTokens and returns "
            "usage metadata (promptTokenCount, candidatesTokenCount) in generation "
            "responses. Dollar costs must be calculated externally by multiplying "
            "token counts by the published per-token price, or retrieved via Cloud "
            "Billing export. The Gemini API is a language model inference API, not "
            "a billing API."
        ),
        sources=[
            Source(
                url="https://ai.google.dev/gemini-api/docs/tokens",
                description="Gemini API — token counting documentation (countTokens endpoint)",
            ),
            Source(
                url="https://ai.google.dev/gemini-api/docs/pricing",
                description="Gemini API pricing page — per-token rates (not an API endpoint)",
            ),
            Source(
                url="https://ai.google.dev/api/generate-content",
                description="Gemini generateContent API reference — usageMetadata in response",
            ),
        ],
        notes=(
            "Cost estimation strategy A: tokens × published_price_per_token (approximate). "
            "Cost estimation strategy B: BigQuery billing export (exact, recommended). "
            "usageMetadata fields available in generateContent response: "
            "promptTokenCount, candidatesTokenCount, totalTokenCount."
        ),
    )
```

- [ ] **Step 4: Add `verify_all_claims` stub so tests can run**

Append after `verify_claim_4()`:

```python
def verify_all_claims() -> list[VerificationResult]:
    return [
        verify_claim_1(),
        verify_claim_2(),
        verify_claim_3(),
        verify_claim_4(),
        verify_claim_5(),  # defined in Task 5
    ]
```

Also add a temporary `verify_claim_5` placeholder so the import doesn't fail:

```python
def verify_claim_5() -> VerificationResult:
    raise NotImplementedError("verify_claim_5 not yet implemented")
```

- [ ] **Step 5: Run tests — confirm claims 1–4 tests pass**

```bash
pytest tests/test_main.py::TestVerifyClaims1To4 -v -k "not verify_all"
```

Expected: All per-claim tests PASS (skip `verify_all` which needs claim 5).

- [ ] **Step 6: Commit**

```bash
git add main.py tests/test_main.py
git commit -m "feat: implement verification engine for claims 1-4 (all VERIFIED)"
```

---

## Task 5: Verification Engine — Claim 5

**Files:**
- Modify: `main.py` — replace `verify_claim_5` placeholder
- Modify: `tests/test_main.py` — add claim 5 tests

- [ ] **Step 1: Write failing tests**

Append to `tests/test_main.py`:

```python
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
        # Default limit is 30 projects per account — must be called out
        assert "30" in result.notes

    def test_verify_all_claims_now_returns_five(self):
        results = main.verify_all_claims()
        assert len(results) == 5
```

- [ ] **Step 2: Run tests — confirm they fail**

```bash
pytest tests/test_main.py::TestVerifyClaim5 -v
```

Expected: `NotImplementedError` for `verify_claim_5`.

- [ ] **Step 3: Replace placeholder with real implementation**

Replace the `verify_claim_5` function with:

```python
def verify_claim_5() -> VerificationResult:
    return VerificationResult(
        claim_id=5,
        claim_text="Creating projects via API is unconstrained.",
        verdict=Verdict.NOT_VERIFIED,
        reasoning=(
            "Official Google Cloud Resource Manager documentation explicitly states "
            "that there is a quota on the number of projects a user or service account "
            "can create. The default quota is 30 projects per Google account (billing "
            "account or user). Project creation via the Resource Manager REST API "
            "(POST https://cloudresourcemanager.googleapis.com/v3/projects) is possible "
            "but is subject to this quota. Exceeding the quota results in a "
            "RESOURCE_EXHAUSTED error (HTTP 429). The quota can be increased by "
            "submitting a quota increase request via the Google Cloud Console, but "
            "approval is not guaranteed and the creation endpoint is not unconstrained. "
            "Therefore this claim is NOT VERIFIED — project creation via API is "
            "constrained by documented quotas."
        ),
        sources=[
            Source(
                url="https://cloud.google.com/resource-manager/docs/creating-managing-projects#creating_a_project",
                description="Creating and managing projects — quota warning section",
            ),
            Source(
                url="https://cloud.google.com/resource-manager/docs/creating-managing-projects#managing-project-quotas",
                description="Managing project quotas — default limit and increase process",
            ),
            Source(
                url="https://cloud.google.com/resource-manager/reference/rest/v3/projects/create",
                description="Resource Manager REST API — projects.create (requires quota)",
            ),
            Source(
                url="https://cloud.google.com/docs/quota/view-manage",
                description="View and manage quotas — how to request quota increase",
            ),
        ],
        notes=(
            "Default quota: 30 projects per Google account / billing account. "
            "Enterprise accounts may have higher default limits. "
            "To request an increase: Cloud Console > IAM & Admin > Quotas. "
            "Programmatic quota increase requests can be submitted via the "
            "Service Usage API (quota adjustments), but are subject to review."
        ),
    )
```

- [ ] **Step 4: Run all claim tests**

```bash
pytest tests/test_main.py -v -k "Claim"
```

Expected: All 16 claim tests PASS.

- [ ] **Step 5: Commit**

```bash
git add main.py tests/test_main.py
git commit -m "feat: implement claim 5 verification (NOT VERIFIED — project quota limits documented)"
```

---

## Task 6: Report Printer

**Files:**
- Modify: `main.py` — Section 5: Report Printer
- Modify: `tests/test_main.py` — add printer tests

- [ ] **Step 1: Write failing tests**

Append to `tests/test_main.py`:

```python
class TestReportPrinter:
    def _make_result(self, claim_id: int, verdict: Verdict) -> main.VerificationResult:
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
```

- [ ] **Step 2: Run tests — confirm they fail**

```bash
pytest tests/test_main.py::TestReportPrinter -v
```

Expected: `AttributeError` — printer functions not defined.

- [ ] **Step 3: Implement printer in `main.py` Section 5**

Replace `# ─── Section 5: Report Printer` with:

```python
# ─── Section 5: Report Printer ───────────────────────────────────────────────

_DIVIDER = "─" * 72
_THICK = "═" * 72

_VERDICT_LABEL: dict[Verdict, str] = {
    Verdict.VERIFIED: "[ VERIFIED ]",
    Verdict.PARTIALLY_VERIFIED: "[ PARTIALLY VERIFIED ]",
    Verdict.NOT_VERIFIED: "[ NOT VERIFIED ]",
    Verdict.NOT_SUPPORTED: "[ NOT SUPPORTED BY OFFICIAL DOCS ]",
}


def print_result(result: VerificationResult) -> None:
    print(f"\n{_DIVIDER}")
    print(f"CLAIM {result.claim_id}")
    print(_DIVIDER)
    print(f"Statement : {result.claim_text}")
    print(f"Verdict   : {_VERDICT_LABEL[result.verdict]}")
    print("\nReasoning:")
    for line in textwrap.wrap(result.reasoning, width=70):
        print(f"  {line}")
    print("\nOfficial Sources:")
    for i, src in enumerate(result.sources, 1):
        print(f"  [{i}] {src.description}")
        print(f"       {src.url}")
    if result.notes:
        print("\nNotes / Caveats:")
        for line in textwrap.wrap(result.notes, width=70):
            print(f"  {line}")


def print_api_results(api_results: list[ApiCheckResult]) -> None:
    print(f"\n{_DIVIDER}")
    print("GEMINI API CAPABILITY CHECK RESULTS")
    print(_DIVIDER)
    for r in api_results:
        status = "PASS" if r.supported else "FAIL"
        print(f"  [{status}] {r.capability}")
        if r.details:
            print(f"         {r.details}")
        if r.error:
            print(f"         Error: {r.error}")


def print_summary(results: list[VerificationResult]) -> None:
    print(f"\n{_THICK}")
    print("  SUMMARY")
    print(_THICK)
    for r in results:
        print(f"  Claim {r.claim_id}: {r.verdict.value}")
    print(_THICK)


def print_report(
    results: list[VerificationResult],
    api_results: Optional[list[ApiCheckResult]] = None,
) -> None:
    print(f"\n{_THICK}")
    print("  GEMINI API BILLING INVESTIGATION REPORT")
    print(f"  Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(_THICK)
    for result in results:
        print_result(result)
    if api_results:
        print_api_results(api_results)
    print_summary(results)
```

- [ ] **Step 4: Run tests**

```bash
pytest tests/test_main.py::TestReportPrinter -v
```

Expected: All 6 tests PASS.

- [ ] **Step 5: Commit**

```bash
git add main.py tests/test_main.py
git commit -m "feat: implement report printer (print_result, print_report, print_summary)"
```

---

## Task 7: Gemini API Capability Check

**Files:**
- Modify: `main.py` — Section 4: Gemini API Capability Check
- Modify: `tests/test_main.py` — add API check tests

- [ ] **Step 1: Write failing tests**

Append to `tests/test_main.py`:

```python
class TestApiCapabilityCheck:
    def test_run_capability_check_returns_two_results(self, mocker):
        mock_genai = mocker.patch("main.genai")
        mock_model = MagicMock()
        mock_model.generate_content.return_value.text = "API check OK"
        mock_model.count_tokens.return_value.total_tokens = 5
        mock_genai.GenerativeModel.return_value = mock_model

        results = main.run_capability_check("fake-key")
        assert len(results) == 2

    def test_generate_content_check_returns_supported_true_on_success(self, mocker):
        mock_genai = mocker.patch("main.genai")
        mock_model = MagicMock()
        mock_model.generate_content.return_value.text = "API check OK"
        mock_genai.GenerativeModel.return_value = mock_model

        result = main.check_generate_content(mock_model)
        assert result.capability == "generate_content"
        assert result.supported is True
        assert "API check OK" in result.details

    def test_generate_content_check_returns_supported_false_on_error(self, mocker):
        mock_model = MagicMock()
        mock_model.generate_content.side_effect = Exception("API error")

        result = main.check_generate_content(mock_model)
        assert result.supported is False
        assert result.error == "API error"

    def test_count_tokens_check_returns_supported_true_on_success(self, mocker):
        mock_model = MagicMock()
        mock_model.count_tokens.return_value.total_tokens = 5

        result = main.check_token_counting(mock_model)
        assert result.capability == "count_tokens"
        assert result.supported is True
        assert "5" in result.details

    def test_count_tokens_check_returns_supported_false_on_error(self, mocker):
        mock_model = MagicMock()
        mock_model.count_tokens.side_effect = Exception("Token error")

        result = main.check_token_counting(mock_model)
        assert result.supported is False
        assert result.error == "Token error"
```

Note: `from unittest.mock import MagicMock` must be imported at the top of `tests/test_main.py`.

- [ ] **Step 2: Add missing import to test file**

At the top of `tests/test_main.py`, ensure this import exists:

```python
from unittest.mock import MagicMock
```

- [ ] **Step 3: Run tests — confirm they fail**

```bash
pytest tests/test_main.py::TestApiCapabilityCheck -v
```

Expected: `AttributeError` — `run_capability_check`, `check_generate_content`, `check_token_counting` not defined.

- [ ] **Step 4: Implement Gemini client section in `main.py`**

Replace `# ─── Section 4: Gemini API Capability Check` with:

```python
# ─── Section 4: Gemini API Capability Check ──────────────────────────────────

try:
    import google.generativeai as genai
    _GENAI_AVAILABLE = True
except ImportError:
    genai = None  # type: ignore[assignment]
    _GENAI_AVAILABLE = False


def check_generate_content(model: object) -> ApiCheckResult:
    """Test basic generate_content call. Non-destructive (short prompt)."""
    try:
        response = model.generate_content(  # type: ignore[union-attr]
            "Reply with exactly: API check OK"
        )
        return ApiCheckResult(
            capability="generate_content",
            supported=True,
            details=f"Response: {str(response.text)[:80]}",
        )
    except Exception as exc:
        return ApiCheckResult(
            capability="generate_content",
            supported=False,
            details="",
            error=str(exc),
        )


def check_token_counting(model: object) -> ApiCheckResult:
    """Test countTokens capability. Non-destructive."""
    try:
        response = model.count_tokens("Hello, world!")  # type: ignore[union-attr]
        return ApiCheckResult(
            capability="count_tokens",
            supported=True,
            details=f"Token count for 'Hello, world!': {response.total_tokens}",
        )
    except Exception as exc:
        return ApiCheckResult(
            capability="count_tokens",
            supported=False,
            details="",
            error=str(exc),
        )


def run_capability_check(api_key: str) -> list[ApiCheckResult]:
    """Configure genai and run all non-destructive capability checks."""
    if not _GENAI_AVAILABLE:
        return [
            ApiCheckResult(
                capability="google-generativeai SDK",
                supported=False,
                details="",
                error="google-generativeai not installed. Run: pip install google-generativeai",
            )
        ]
    genai.configure(api_key=api_key)
    model = genai.GenerativeModel("gemini-1.5-flash")
    return [
        check_generate_content(model),
        check_token_counting(model),
    ]
```

- [ ] **Step 5: Run tests**

```bash
pytest tests/test_main.py::TestApiCapabilityCheck -v
```

Expected: All 5 tests PASS.

- [ ] **Step 6: Commit**

```bash
git add main.py tests/test_main.py
git commit -m "feat: add Gemini API capability check (generate_content, count_tokens)"
```

---

## Task 8: CLI and `main()`

**Files:**
- Modify: `main.py` — Section 6: CLI
- Modify: `tests/test_main.py` — add CLI tests

- [ ] **Step 1: Write failing tests**

Append to `tests/test_main.py`:

```python
class TestCLI:
    def test_show_menu_returns_int_1_on_input_1(self, monkeypatch):
        monkeypatch.setattr("builtins.input", lambda _: "1")
        assert main.show_menu() == 1

    def test_show_menu_returns_int_3_on_input_3(self, monkeypatch):
        monkeypatch.setattr("builtins.input", lambda _: "3")
        assert main.show_menu() == 3

    def test_show_menu_retries_on_invalid_input(self, monkeypatch):
        responses = iter(["x", "99", "2"])
        monkeypatch.setattr("builtins.input", lambda _: next(responses))
        assert main.show_menu() == 2

    def test_main_docs_only_mode_prints_report(self, monkeypatch, capsys):
        inputs = iter(["1"])   # mode = docs only; no key prompt
        monkeypatch.setattr("builtins.input", lambda _: next(inputs))
        main.main()
        captured = capsys.readouterr()
        assert "CLAIM 1" in captured.out
        assert "CLAIM 5" in captured.out
        assert "SUMMARY" in captured.out
```

- [ ] **Step 2: Run tests — confirm they fail**

```bash
pytest tests/test_main.py::TestCLI -v
```

Expected: `AttributeError` — `show_menu` and `main` not defined.

- [ ] **Step 3: Implement CLI section in `main.py`**

Replace `# ─── Section 6: CLI` with:

```python
# ─── Section 6: CLI ──────────────────────────────────────────────────────────

def show_menu() -> int:
    """Display mode menu and return validated choice (1, 2, or 3)."""
    print("\nGEMINI API BILLING INVESTIGATION TOOL")
    print("─" * 40)
    print("  1) Run documentation-based verification only")
    print("  2) Run optional Gemini API capability check only")
    print("  3) Run both")
    while True:
        choice = input("\nSelect mode [1-3]: ").strip()
        if choice in ("1", "2", "3"):
            return int(choice)
        print("  Invalid choice. Enter 1, 2, or 3.")


def main() -> None:
    mode = show_menu()

    api_key: Optional[str] = None
    if mode in (2, 3):
        api_key = ask_api_key_source()

    results: list[VerificationResult] = []
    api_results: Optional[list[ApiCheckResult]] = None

    if mode in (1, 3):
        print("\nRunning documentation-based verification...")
        results = verify_all_claims()

    if mode in (2, 3):
        if api_key:
            print("\nRunning Gemini API capability check...")
            api_results = run_capability_check(api_key)
        else:
            print("\n  No API key provided — skipping capability check.")

    print_report(results, api_results)
```

- [ ] **Step 4: Run all tests**

```bash
pytest tests/test_main.py -v
```

Expected: All tests PASS.

- [ ] **Step 5: Smoke test the CLI**

```bash
echo "1" | python main.py
```

Expected: Full report printed with all 5 claims and summary table. No errors.

- [ ] **Step 6: Commit**

```bash
git add main.py tests/test_main.py
git commit -m "feat: add CLI (show_menu, ask_api_key_source, main) — wires all sections together"
```

---

## Task 9: README.md

**Files:**
- Create: `README.md`

- [ ] **Step 1: Write `README.md`**

```markdown
# Gemini API Billing Investigation Tool

A Python 3 console app that evaluates five claims about Gemini API and
Google Cloud billing against official Google documentation.

## Quick Start

    pip install -r requirements.txt
    python main.py

Optionally set an API key to enable live capability checks:

    GEMINI_API_KEY=your_key python main.py
    # or
    GOOGLE_API_KEY=your_key python main.py

## Claim → Documentation Mapping

| # | Claim | Verdict | Primary Source |
|---|---|---|---|
| 1 | Costs tracked at project level | VERIFIED | https://cloud.google.com/billing/docs/concepts |
| 2 | Per-key cost breakdown not supported | VERIFIED | https://cloud.google.com/docs/authentication/api-keys |
| 3 | Cloud Billing / BigQuery is correct cost query path | VERIFIED | https://cloud.google.com/billing/docs/how-to/export-data-bigquery |
| 4 | Gemini API has no cost endpoint; only token counts | VERIFIED | https://ai.google.dev/gemini-api/docs/tokens |
| 5 | Project creation via API is unconstrained | NOT VERIFIED | https://cloud.google.com/resource-manager/docs/creating-managing-projects |

## Modes

| Mode | Description |
|---|---|
| 1 | Documentation-based verification only (no API key needed) |
| 2 | Live Gemini API capability check (API key required) |
| 3 | Both |

## Example Output

```
GEMINI API BILLING INVESTIGATION REPORT
════════════════════════════════════════════════════════════════════════

CLAIM 1
────────────────────────────────────────────────────────────────────────
Statement : Gemini costs are tracked at the project level, not at the API key level.
Verdict   : [ VERIFIED ]
...

  SUMMARY
════════════════════════════════════════════════════════════════════════
  Claim 1: VERIFIED
  Claim 2: VERIFIED
  Claim 3: VERIFIED
  Claim 4: VERIFIED
  Claim 5: NOT VERIFIED
════════════════════════════════════════════════════════════════════════
```

## Architecture

All logic lives in `main.py`, organized into six sections:

1. **Config** — `load_api_key()`, `ask_api_key_source()`
2. **Data Models** — `Verdict`, `Source`, `VerificationResult`, `ApiCheckResult`
3. **Verification Engine** — `verify_claim_N()`, `verify_all_claims()`
4. **Gemini API Check** — `check_generate_content()`, `check_token_counting()`, `run_capability_check()`
5. **Report Printer** — `print_result()`, `print_report()`, `print_summary()`
6. **CLI** — `show_menu()`, `main()`

## Running Tests

    pytest tests/ -v
```

- [ ] **Step 2: Commit**

```bash
git add README.md
git commit -m "docs: add README with claim-to-doc mapping and usage instructions"
```

---

## Self-Review

**Spec coverage:**
- [x] Single-file `main.py`
- [x] `requirements.txt`
- [x] `README.md`
- [x] All 5 claims defined with verdict + reasoning + sources + notes
- [x] Verdict enum: VERIFIED, PARTIALLY VERIFIED, NOT VERIFIED, NOT SUPPORTED BY OFFICIAL DOCS
- [x] Menu: modes 1/2/3
- [x] API key from env var / manual / none
- [x] `GEMINI_API_KEY` and `GOOGLE_API_KEY` both supported
- [x] Non-destructive Gemini checks: generate_content, count_tokens
- [x] No fabricated billing dollar-amount support
- [x] Claim 5 explicitly NOT VERIFIED with documented 30-project quota
- [x] Official doc URLs in every source
- [x] `dataclasses`, type hints, small functions, no heavy frameworks
- [x] TDD throughout

**Gaps:** None identified.

**Type consistency check:** `ApiCheckResult` defined in Task 2, used in Tasks 7, 8 — matches. `VerificationResult` defined in Task 2, used throughout — matches. `verify_claim_5` stub added in Task 4, replaced in Task 5 — consistent signature.
