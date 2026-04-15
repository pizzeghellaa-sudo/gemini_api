# Gemini API Billing Investigation Tool

A Python 3 console app that evaluates five claims about Gemini API and
Google Cloud billing against official Google documentation.

## Quick Start

```bash
pip install -r requirements.txt
python main.py
```

Optionally set an API key to enable live capability checks:

```bash
GEMINI_API_KEY=your_key python main.py
# or
GOOGLE_API_KEY=your_key python main.py
```

## Claim → Documentation Mapping

| # | Claim | Verdict | Primary Source |
|---|---|---|---|
| 1 | Costs tracked at project level | VERIFIED | https://cloud.google.com/billing/docs/concepts |
| 2 | Per-key cost breakdown not supported | VERIFIED | https://cloud.google.com/docs/authentication/api-keys |
| 3 | Cloud Billing / BigQuery is the correct cost query path | VERIFIED | https://cloud.google.com/billing/docs/how-to/export-data-bigquery |
| 4 | Gemini API has no cost endpoint; only token counts | VERIFIED | https://ai.google.dev/gemini-api/docs/tokens |
| 5 | Project creation via API is unconstrained | NOT VERIFIED | https://cloud.google.com/resource-manager/docs/creating-managing-projects |

## Modes

| Mode | Description |
|---|---|
| 1 | Documentation-based verification only (no API key needed) |
| 2 | Live Gemini API capability check (API key required) |
| 3 | Both |

## Architecture

All logic lives in `main.py`, organized into six sections:

1. **Config** — `load_api_key()`, `ask_api_key_source()`
2. **Data Models** — `Verdict`, `Source`, `VerificationResult`, `ApiCheckResult`
3. **Verification Engine** — `verify_claim_N()`, `verify_all_claims()`
4. **Gemini API Check** — `check_generate_content()`, `check_token_counting()`, `run_capability_check()`
5. **Report Printer** — `print_result()`, `print_report()`, `print_summary()`
6. **CLI** — `show_menu()`, `main()`

## Running Tests

```bash
pytest tests/ -v
```

## Example Output

```
GEMINI API BILLING INVESTIGATION TOOL
----------------------------------------
  1) Run documentation-based verification only
  2) Run optional Gemini API capability check only
  3) Run both

Select mode [1-3]: 1

Running documentation-based verification...

========================================================================
  GEMINI API BILLING INVESTIGATION REPORT
  Generated: 2026-04-15 10:00:00
========================================================================

------------------------------------------------------------------------
CLAIM 1
------------------------------------------------------------------------
Statement : Gemini costs are tracked at the project level, not at the API key level.
Verdict   : [ VERIFIED ]

Reasoning:
  Official Cloud Billing documentation confirms that costs are aggregated
  at the Google Cloud project level...

Official Sources:
  [1] Cloud Billing concepts -- billing account linked to projects, not to keys
       https://cloud.google.com/billing/docs/concepts
  ...

Notes / Caveats:
  To isolate costs per team or service, use separate Google Cloud projects
  or apply resource labels and filter the billing export by label.

... (claims 2-4 follow same format) ...

------------------------------------------------------------------------
CLAIM 5
------------------------------------------------------------------------
Statement : Creating projects via API is unconstrained.
Verdict   : [ NOT VERIFIED ]

Reasoning:
  Official Google Cloud Resource Manager documentation explicitly states
  that there is a quota on the number of projects a user or service
  account can create. The default quota is 30 projects per Google
  account (billing account or user)...

========================================================================
  SUMMARY
========================================================================
  Claim 1: VERIFIED
  Claim 2: VERIFIED
  Claim 3: VERIFIED
  Claim 4: VERIFIED
  Claim 5: NOT VERIFIED
========================================================================
```
