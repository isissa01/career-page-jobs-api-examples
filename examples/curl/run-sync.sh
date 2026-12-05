#!/usr/bin/env bash
# Run the actor synchronously and get the jobs back in the HTTP response.
#
#   APIFY_TOKEN=... ./run-sync.sh            # JSON
#   APIFY_TOKEN=... FORMAT=csv ./run-sync.sh # CSV
#
# The token goes in the Authorization header, never in the URL.
# run-sync endpoints wait up to 300 seconds. For large watchlists, start the run
# asynchronously (POST /v2/acts/isissa01~career-page-jobs-api/runs) and read the
# dataset when it finishes.
# Cost: $2 per 1,000 jobs. maxTotalChargeUsd=1 caps this call at $1.

set -euo pipefail

: "${APIFY_TOKEN:?Set APIFY_TOKEN (Apify Console -> Settings -> API & Integrations)}"
FORMAT="${FORMAT:-json}"

curl --fail-with-body -sS -X POST \
  "https://api.apify.com/v2/acts/isissa01~career-page-jobs-api/run-sync-get-dataset-items?format=${FORMAT}&clean=true&maxTotalChargeUsd=1" \
  -H "Authorization: Bearer ${APIFY_TOKEN}" \
  -H "Content-Type: application/json" \
  -d '{
    "sources": [
      "stripe.com",
      "https://jobs.lever.co/spotify",
      "https://jobs.ashbyhq.com/ramp"
    ],
    "maxJobsPerCompany": 20,
    "includeDescriptions": false
  }'
