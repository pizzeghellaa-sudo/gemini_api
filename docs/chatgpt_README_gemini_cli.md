# Gemini Billing Capability Investigator

Single-file Python CLI that:
- verifies Gemini billing/cost capability claims from official docs
- optionally checks basic Gemini API capabilities with an API key
- uses only the Python standard library

## Run
```bash
python gemini_cli.py
```

## API key options
- set `GEMINI_API_KEY`
- or set `GOOGLE_API_KEY`
- or paste a key at runtime

## What it does
- prints verdicts for the main claims
- shows official documentation URLs
- shows Cloud Billing implementation mapping
- can optionally call Gemini `models.list` and `countTokens`

## What it does not do
- it does not fetch actual billed cost from your project by itself
- actual cost retrieval requires Cloud Billing / BigQuery setup and appropriate Google Cloud auth
