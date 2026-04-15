#!/usr/bin/env python3
"""
Gemini billing capability investigator CLI.

Purpose:
- Verify documented Gemini / Google Cloud billing behaviors
- Optionally perform a lightweight Gemini API capability check
- Keep everything in a single file with stdlib only

Environment variables supported:
- GEMINI_API_KEY
- GOOGLE_API_KEY
"""

from __future__ import annotations

import json
import os
import sys
import textwrap
import urllib.error
import urllib.parse
import urllib.request
from dataclasses import dataclass, field
from typing import List, Optional


DOCS = {
    "gemini_docs": "https://ai.google.dev/gemini-api/docs",
    "api_key": "https://ai.google.dev/gemini-api/docs/api-key",
    "billing": "https://ai.google.dev/gemini-api/docs/billing",
    "quickstart": "https://ai.google.dev/gemini-api/docs/quickstart",
    "api_reference": "https://ai.google.dev/api",
    "cloud_billing_api": "https://docs.cloud.google.com/billing/docs/reference/rest",
    "cloud_billing_get_project": "https://docs.cloud.google.com/billing/docs/reference/rest/v1/projects/getBillingInfo",
    "billing_export": "https://docs.cloud.google.com/billing/docs/how-to/export-data-bigquery",
    "billing_export_tables": "https://docs.cloud.google.com/billing/docs/how-to/export-data-bigquery-tables",
    "billing_standard_usage": "https://docs.cloud.google.com/billing/docs/how-to/export-data-bigquery-tables/standard-usage",
    "pricing": "https://ai.google.dev/gemini-api/docs/pricing",
}


@dataclass
class ClaimResult:
    claim: str
    verdict: str
    reasoning: str
    sources: List[str]
    workaround: Optional[str] = None
    implementation_mapping: Optional[str] = None


@dataclass
class GeminiCheckResult:
    attempted: bool = False
    success: bool = False
    model_used: Optional[str] = None
    message: str = ""
    details: dict = field(default_factory=dict)


def hr(char: str = "-", width: int = 78) -> str:
    return char * width


def wrap(text: str, indent: int = 0) -> str:
    prefix = " " * indent
    return textwrap.fill(text, width=78, initial_indent=prefix, subsequent_indent=prefix)


def read_api_key_interactive() -> Optional[str]:
    print("API key source:")
    print("  1) Use environment variable")
    print("  2) Enter key manually")
    print("  3) Continue without key")
    choice = input("> ").strip()

    if choice == "1":
        key = os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")
        if key:
            print("Found API key in environment.")
            return key
        print("No GEMINI_API_KEY or GOOGLE_API_KEY found.")
        return None

    if choice == "2":
        key = input("Paste Gemini API key: ").strip()
        return key or None

    return None


def build_claim_results() -> List[ClaimResult]:
    return [
        ClaimResult(
            claim="Gemini costs are tracked at the project level, not at the API key level.",
            verdict="YES",
            reasoning=(
                "Official Gemini billing docs tie billing behavior, tiers, spend caps, and rate "
                "limits to projects linked to a Cloud Billing account. Official API key docs say "
                "Gemini API keys are associated with a Google Cloud project, but do not document "
                "API keys as a billing boundary."
            ),
            sources=[
                DOCS["billing"],
                DOCS["api_key"],
            ],
            workaround=None,
            implementation_mapping=(
                "Treat project as the cost boundary. For programmatic linkage checks, use "
                "Cloud Billing projects.getBillingInfo. For cost analysis, query Cloud Billing "
                "exports filtered by project.id."
            ),
        ),
        ClaimResult(
            claim="Multiple API keys can exist within one project, but cost breakdown is per project, not per key.",
            verdict="YES",
            reasoning=(
                "The API key docs describe keys as project-associated credentials and recommend "
                "key management practices, but official billing docs do not expose per-key cost "
                "reporting. Cost and billing controls are documented at project / billing account scope."
            ),
            sources=[
                DOCS["api_key"],
                DOCS["billing"],
            ],
            workaround=(
                "If you need per-key attribution, log usage in your own app by key and correlate "
                "that with project-level billing totals, or split workloads across separate projects."
            ),
            implementation_mapping=(
                "Use separate keys for auth segmentation only. Use app-side logs or separate projects "
                "for finer-grained cost attribution."
            ),
        ),
        ClaimResult(
            claim="Google Cloud Billing APIs / official Cloud Billing mechanisms, rather than the Gemini API itself, are the correct way to query costs programmatically.",
            verdict="YES",
            reasoning=(
                "Official Cloud Billing docs provide the programmatic APIs and BigQuery export for "
                "billing data. Gemini docs do not provide a cost-query endpoint and instead describe "
                "billing in terms of Cloud Billing accounts and pricing."
            ),
            sources=[
                DOCS["cloud_billing_api"],
                DOCS["cloud_billing_get_project"],
                DOCS["billing_export"],
                DOCS["billing"],
            ],
            workaround=None,
            implementation_mapping=(
                "Use Cloud Billing API for project-to-billing-account information and use Cloud Billing "
                "BigQuery export for detailed cost analysis by project, service, and labels."
            ),
        ),
        ClaimResult(
            claim="The Gemini API itself does not expose a cost endpoint; token counts are available but dollar-value cost reporting is not exposed there.",
            verdict="YES",
            reasoning=(
                "Official Gemini API reference documents utility endpoints such as token counting, "
                "while cost reporting is documented through Cloud Billing and pricing pages rather than "
                "a Gemini API billing endpoint."
            ),
            sources=[
                DOCS["api_reference"],
                DOCS["pricing"],
                DOCS["billing"],
            ],
            workaround=(
                "Use token counting for usage estimates, and use Cloud Billing export / APIs for actual "
                "billed cost."
            ),
            implementation_mapping=(
                "Call Gemini utility endpoints for token counts, then combine that with pricing docs for "
                "estimation or Cloud Billing export for authoritative cost data."
            ),
        ),
    ]


def print_claim_results(results: List[ClaimResult]) -> None:
    print("\n" + hr("="))
    print("DOCUMENTATION-BASED VERIFICATION")
    print(hr("="))
    for idx, result in enumerate(results, start=1):
        print(f"\n{idx}. {result.claim}")
        print(f"Verdict: {result.verdict}")
        print(wrap(f"Reasoning: {result.reasoning}"))
        if result.workaround:
            print(wrap(f"Workaround: {result.workaround}"))
        if result.implementation_mapping:
            print(wrap(f"Implementation mapping: {result.implementation_mapping}"))
        print("Official sources:")
        for source in result.sources:
            print(f"  - {source}")


def http_json(
    url: str,
    *,
    method: str = "GET",
    headers: Optional[dict] = None,
    payload: Optional[dict] = None,
    timeout: int = 30,
) -> dict:
    body = None
    req_headers = {"Content-Type": "application/json"}
    if headers:
        req_headers.update(headers)
    if payload is not None:
        body = json.dumps(payload).encode("utf-8")

    req = urllib.request.Request(url, data=body, headers=req_headers, method=method)
    with urllib.request.urlopen(req, timeout=timeout) as response:
        raw = response.read().decode("utf-8")
        return json.loads(raw) if raw else {}


def try_gemini_capability_check(api_key: Optional[str]) -> GeminiCheckResult:
    result = GeminiCheckResult(attempted=True)
    if not api_key:
        result.message = "Skipped: no API key provided."
        return result

    encoded_key = urllib.parse.quote(api_key, safe="")
    headers = {"x-goog-api-key": api_key}

    # Step 1: list models
    try:
        models_url = f"https://generativelanguage.googleapis.com/v1beta/models?key={encoded_key}"
        models_data = http_json(models_url, headers=headers)
        models = models_data.get("models", [])
        result.details["models_count"] = len(models)
    except urllib.error.HTTPError as exc:
        result.message = f"Model list failed with HTTP {exc.code}."
        return result
    except Exception as exc:  # noqa: BLE001
        result.message = f"Model list failed: {exc}"
        return result

    preferred = None
    for model in models_data.get("models", []):
        name = model.get("name", "")
        if "gemini-2.5-flash" in name:
            preferred = name
            break
    if not preferred and models_data.get("models"):
        preferred = models_data["models"][0].get("name")

    if not preferred:
        result.message = "No usable Gemini models returned."
        return result

    result.model_used = preferred

    # Step 2: try countTokens if supported
    try:
        count_url = f"https://generativelanguage.googleapis.com/v1beta/{preferred}:countTokens?key={encoded_key}"
        payload = {
            "contents": [
                {
                    "parts": [
                        {"text": "Return the single word OK."}
                    ]
                }
            ]
        }
        count_data = http_json(count_url, method="POST", headers=headers, payload=payload)
        result.details["countTokens"] = count_data
        result.success = True
        result.message = "Gemini capability check succeeded."
        return result
    except urllib.error.HTTPError as exc:
        result.message = f"Model list succeeded, but countTokens failed with HTTP {exc.code}."
        return result
    except Exception as exc:  # noqa: BLE001
        result.message = f"Model list succeeded, but countTokens failed: {exc}"
        return result


def print_gemini_check(result: GeminiCheckResult) -> None:
    print("\n" + hr("="))
    print("OPTIONAL GEMINI API CAPABILITY CHECK")
    print(hr("="))
    print(f"Attempted: {'YES' if result.attempted else 'NO'}")
    print(f"Success: {'YES' if result.success else 'NO'}")
    if result.model_used:
        print(f"Model used: {result.model_used}")
    print(wrap(f"Message: {result.message}"))
    if result.details:
        print("Details:")
        print(json.dumps(result.details, indent=2))


def print_cloud_billing_examples() -> None:
    print("\n" + hr("="))
    print("IMPLEMENTATION MAPPING")
    print(hr("="))
    print(wrap(
        "Project-to-billing-account linkage can be checked with the Cloud Billing "
        "projects.getBillingInfo method:"
    ))
    print("  GET https://cloudbilling.googleapis.com/v1/projects/PROJECT_ID/billingInfo")
    print()
    print(wrap(
        "Detailed cost analysis should usually use Cloud Billing export to BigQuery. "
        "Typical filters include project.id, service.description, and labels."
    ))
    print()
    print("Example BigQuery SQL:")
    sql = """
SELECT
  project.id,
  service.description,
  SUM(cost) AS total_cost
FROM `PROJECT.DATASET.gcp_billing_export_v1_BILLING_ACCOUNT_ID`
WHERE project.id = 'YOUR_PROJECT_ID'
GROUP BY project.id, service.description
ORDER BY total_cost DESC;
""".strip()
    print(sql)
    print()
    print("Official references:")
    print(f"  - {DOCS['cloud_billing_get_project']}")
    print(f"  - {DOCS['billing_export']}")
    print(f"  - {DOCS['billing_standard_usage']}")


def main() -> int:
    print(hr("="))
    print("Gemini Billing Capability Investigator")
    print(hr("="))
    print("Choose mode:")
    print("  1) Run documentation-based verification only")
    print("  2) Run optional Gemini API capability check")
    print("  3) Run both")
    mode = input("> ").strip()

    api_key = None
    if mode in {"2", "3"}:
        api_key = read_api_key_interactive()

    if mode in {"1", "3"}:
        print_claim_results(build_claim_results())
        print_cloud_billing_examples()

    if mode in {"2", "3"}:
        result = try_gemini_capability_check(api_key)
        print_gemini_check(result)

    if mode not in {"1", "2", "3"}:
        print("Invalid choice.")
        return 1

    print("\nDone.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
