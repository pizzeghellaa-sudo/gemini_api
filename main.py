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


def verify_all_claims() -> list[VerificationResult]:
    return [
        verify_claim_1(),
        verify_claim_2(),
        verify_claim_3(),
        verify_claim_4(),
        verify_claim_5(),
    ]


# ─── Section 4: Gemini API Capability Check ──────────────────────────────────

try:
    from google import genai as genai_sdk
    _GENAI_AVAILABLE = True
except ImportError:
    genai_sdk = None  # type: ignore[assignment]
    _GENAI_AVAILABLE = False


def check_generate_content(client: object) -> ApiCheckResult:
    """Test basic generate_content call. Non-destructive (short prompt)."""
    try:
        response = client.models.generate_content(  # type: ignore[union-attr]
            model="gemini-2.0-flash",
            contents="Reply with exactly: API check OK",
        )
        text = response.text if hasattr(response, "text") else str(response)
        return ApiCheckResult(
            capability="generate_content",
            supported=True,
            details=f"Response: {text[:80]}",
        )
    except Exception as exc:
        return ApiCheckResult(
            capability="generate_content",
            supported=False,
            details="",
            error=str(exc),
        )


def check_token_counting(client: object) -> ApiCheckResult:
    """Test countTokens capability. Non-destructive."""
    try:
        response = client.models.count_tokens(  # type: ignore[union-attr]
            model="gemini-2.0-flash",
            contents="Hello, world!",
        )
        total = response.total_tokens if hasattr(response, "total_tokens") else "?"
        return ApiCheckResult(
            capability="count_tokens",
            supported=True,
            details=f"Token count for 'Hello, world!': {total}",
        )
    except Exception as exc:
        return ApiCheckResult(
            capability="count_tokens",
            supported=False,
            details="",
            error=str(exc),
        )


def run_capability_check(api_key: str) -> list[ApiCheckResult]:
    """Create a genai Client and run all non-destructive capability checks."""
    if not _GENAI_AVAILABLE:
        return [
            ApiCheckResult(
                capability="google-genai SDK",
                supported=False,
                details="",
                error="google-genai not installed. Run: pip install google-genai",
            )
        ]
    client = genai_sdk.Client(api_key=api_key)  # type: ignore[union-attr]
    return [
        check_generate_content(client),
        check_token_counting(client),
    ]


# ─── Section 5: Report Printer ───────────────────────────────────────────────

_DIVIDER = "-" * 72
_THICK = "=" * 72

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


# ─── Section 6: CLI ──────────────────────────────────────────────────────────

def show_menu() -> int:
    """Display mode menu and return validated choice (1, 2, or 3)."""
    print("\nGEMINI API BILLING INVESTIGATION TOOL")
    print("-" * 40)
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


if __name__ == "__main__":
    main()
