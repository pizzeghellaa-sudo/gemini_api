# Gemini API Billing & Cost Investigation -- Extended Implementation Guide

## Overview

This document provides a **detailed, implementation-ready mapping** of
how Gemini API usage, billing, and cost tracking work, based on official
Google documentation.

------------------------------------------------------------------------

## Architecture Overview

  Concern         System Responsible
  --------------- ---------------------------------
  API access      Gemini API
  Token usage     Gemini API
  Cost tracking   Google Cloud Billing
  Cost querying   Cloud Billing (BigQuery / APIs)
  Billing scope   Project level

------------------------------------------------------------------------

## 1. Project-Level Billing (NOT API Key Level)

### Status

**VERIFIED**

### Explanation

-   Gemini API keys are tied to a **Google Cloud project**
-   Billing is tied to a **Cloud Billing account**
-   Costs are aggregated at **project level only**

### API Mapping

#### Get Project Billing Info

GET
https://cloudbilling.googleapis.com/v1/projects/PROJECT_ID/billingInfo

### Python Example

``` python
from google.cloud import billing_v1

client = billing_v1.CloudBillingClient()
info = client.get_project_billing_info(name="projects/PROJECT_ID")
print(info)
```

### Workaround

-   Use **separate projects** to isolate costs

------------------------------------------------------------------------

## 2. Multiple API Keys, No Per-Key Cost Attribution

### Status

**VERIFIED**

### Explanation

-   Multiple API keys per project are supported
-   API keys are **authentication only**
-   No billing breakdown per key

### Example Call

POST
https://generativelanguage.googleapis.com/v1beta/models/gemini-pro:generateContent\
Header: x-goog-api-key: YOUR_API_KEY

### Workarounds

#### Option A -- Logging

Track: - API key - tokens used - request metadata

#### Option B -- Project Isolation

-   One project per service / key

------------------------------------------------------------------------

## 3. Cost Retrieval via Cloud Billing (NOT Gemini API)

### Status

**VERIFIED**

### Explanation

-   Gemini API does not provide billing endpoints
-   Use Cloud Billing export to BigQuery

------------------------------------------------------------------------

## BigQuery Billing Export

### Tables

  Table                                Description
  ------------------------------------ --------------------
  gcp_billing_export_v1\_\*            Standard cost data
  gcp_billing_export_resource_v1\_\*   Detailed + labels

------------------------------------------------------------------------

## Queries

### Cost by Project

``` sql
SELECT
  project.id,
  service.description,
  SUM(cost) AS total_cost
FROM `PROJECT.DATASET.gcp_billing_export_v1_BILLING_ACCOUNT_ID`
WHERE project.id = 'YOUR_PROJECT_ID'
GROUP BY project.id, service.description;
```

------------------------------------------------------------------------

### Discover Services

``` sql
SELECT DISTINCT service.description
FROM `PROJECT.DATASET.gcp_billing_export_v1_BILLING_ACCOUNT_ID`
ORDER BY service.description;
```

------------------------------------------------------------------------

### Cost by Labels

``` sql
SELECT
  project.id,
  service.description,
  l.key,
  l.value,
  SUM(cost) AS total_cost
FROM `PROJECT.DATASET.gcp_billing_export_resource_v1_BILLING_ACCOUNT_ID`,
UNNEST(labels) AS l
GROUP BY project.id, service.description, l.key, l.value;
```

------------------------------------------------------------------------

### Python Example

``` python
from google.cloud import bigquery

client = bigquery.Client()

query = "SELECT project.id, SUM(cost) as cost FROM `PROJECT.DATASET.TABLE` GROUP BY project.id"
for row in client.query(query):
    print(row)
```

------------------------------------------------------------------------

## 4. No Cost Endpoint in Gemini API

### Status

**VERIFIED**

### Explanation

Gemini provides: - token counting - usage metadata

Gemini does NOT provide: - cost endpoints - billing APIs

------------------------------------------------------------------------

## Token Counting

POST
https://generativelanguage.googleapis.com/v1beta/models/MODEL:countTokens

### Python Example

``` python
import requests

url = "https://generativelanguage.googleapis.com/v1beta/models/gemini-pro:countTokens"

headers = {
    "Content-Type": "application/json",
    "x-goog-api-key": "YOUR_API_KEY"
}

data = {"contents": [{"parts": [{"text": "Hello"}]}]}

print(requests.post(url, headers=headers, json=data).json())
```

------------------------------------------------------------------------

## Cost Estimation Strategies

### Option A -- Token-Based Estimation

tokens × price_per_token

### Option B -- Billing Export (Recommended)

Use BigQuery for real costs

------------------------------------------------------------------------

## Recommended Architecture

  Requirement        Solution
  ------------------ -------------------------
  Total cost         BigQuery billing export
  Per project cost   Filter project.id
  Per service cost   service.description
  Per feature cost   labels
  Per API key        Not supported

------------------------------------------------------------------------

## Final Summary

  Capability                    Supported   Mechanism
  ----------------------------- ----------- ---------------
  Project-level cost tracking   YES         Cloud Billing
  Per-key cost tracking         NO          Workaround
  Cost endpoint in Gemini       NO          Use Billing
  Token tracking                YES         Gemini API
