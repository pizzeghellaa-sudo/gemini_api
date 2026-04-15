# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Purpose

A Python 3 console application that investigates and verifies Gemini API / Google Cloud billing capabilities against **official Google documentation**. It evaluates five specific claims and prints a structured verdict for each.

Primary doc hub: https://ai.google.dev/gemini-api/docs

## Commands

```bash
# Install dependencies
pip install -r requirements.txt

# Run the app
python main.py

# Run with API key from env
GEMINI_API_KEY=your_key python main.py
# or
GOOGLE_API_KEY=your_key python main.py
```

## Architecture (single file: `main.py`)

The app is organized into logical sections within one file:

| Section | Responsibility |
|---|---|
| Config loading | Read `GEMINI_API_KEY` / `GOOGLE_API_KEY` from env or prompt |
| Claim definitions | `dataclass`-based claim objects with hardcoded doc citations and pre-established verdicts |
| Verification engine | Maps each claim to official source evidence and verdict |
| Gemini client (optional) | Non-destructive SDK calls: generate content, token counting via `countTokens` endpoint |
| Billing demo (optional) | Non-destructive examples: `CloudBillingClient`, BigQuery cost queries |
| Report printer | Structured stdout output: Claim / Verdict / Reasoning / Sources / Notes |

## System Responsibility Map

| Concern | System |
|---|---|
| API access | Gemini API |
| Token usage | Gemini API |
| Cost tracking | Google Cloud Billing |
| Cost querying | Cloud Billing (BigQuery / APIs) |
| Billing scope | Project level |

## Claims — Pre-Established Verdicts (from extended guide)

### Claim 1 — Project-level billing: `VERIFIED`
- API keys tied to a Google Cloud project; billing tied to a Cloud Billing account
- Costs aggregated at project level only
- API: `GET https://cloudbilling.googleapis.com/v1/projects/PROJECT_ID/billingInfo`
- SDK: `google.cloud.billing_v1.CloudBillingClient().get_project_billing_info(...)`
- Workaround for isolation: use separate projects

### Claim 2 — Multiple keys, no per-key cost: `VERIFIED`
- Multiple API keys per project supported; keys are authentication only
- No billing breakdown per key exists
- Workaround A: log (api_key, tokens, metadata) per request
- Workaround B: one project per service/key

### Claim 3 — Cost via Cloud Billing, not Gemini API: `VERIFIED`
- Gemini API has no billing endpoints
- Use Cloud Billing export to BigQuery (`gcp_billing_export_v1_*` / `gcp_billing_export_resource_v1_*`)
- SDK: `google.cloud.bigquery.Client()`
- SQL patterns: cost by project, cost by label, service discovery

### Claim 4 — No cost endpoint in Gemini API: `VERIFIED`
- Gemini provides: token counting, usage metadata
- Gemini does NOT provide: cost endpoints, billing APIs
- Token counting endpoint: `POST .../models/MODEL:countTokens`
- Cost estimation options: tokens × price_per_token (approximate) or BigQuery export (recommended)

### Claim 5 — Project creation unconstrained: **REQUIRES INVESTIGATION**
- Do NOT assume this is true
- Must check official Google Cloud quota/project-limit docs
- Report actual documented limits

## Recommended Architecture (per extended guide)

| Requirement | Solution |
|---|---|
| Total cost | BigQuery billing export |
| Per project cost | Filter `project.id` |
| Per service cost | `service.description` |
| Per feature cost | `labels` |
| Per API key | Not supported |

## Dependencies

```
google-generativeai       # Gemini SDK (generate content, countTokens)
google-cloud-billing      # CloudBillingClient
google-cloud-bigquery     # BigQuery cost queries
requests                  # Optional: direct REST calls
```

## CLI Flow

1. Menu: (1) docs-only, (2) API capability check, (3) both
2. API key source: env var (`GEMINI_API_KEY` / `GOOGLE_API_KEY`) / manual entry / continue without
3. Structured per-claim report to stdout

## Key Implementation Rules

- Documentation-based verification is primary; Gemini API calls are optional/supplementary.
- Claims 1–4 have pre-established `VERIFIED` verdicts — back each with the exact official doc URL.
- Claim 5 must be evaluated against quota/project-limit docs — do not assume it is unconstrained.
- Never fabricate billing dollar-amount support from the Gemini API; always direct to Cloud Billing.
- Hardcode official doc URLs in the source mapping — cite them in output and in README.
- Only non-destructive API calls allowed (generate content, countTokens, get billing info).

## Deliverables

- `main.py` — single-file app
- `requirements.txt`
- `README.md` — includes doc URL mapping per claim and example terminal output
