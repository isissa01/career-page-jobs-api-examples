"""Monitoring: return only jobs that earlier runs haven't delivered yet.

Run it daily (cron, GitHub Actions, or an Apify schedule) and you get, and pay for,
only the postings that appeared since the last run.

    APIFY_TOKEN=... python monitor_new_jobs.py

The first run for each company returns all of its current jobs and stores them as the
baseline. Set SKIP_BACKLOG=1 to record the baseline without returning or paying for it.

State lives in a key-value store named "ats-jobs-scraper-monitor" in your own Apify
account, separated by monitoringId. Change the ID to start a fresh watchlist.
"""

import json
import os
import sys
from decimal import Decimal

from apify_client import ApifyClient

token = os.environ.get("APIFY_TOKEN")
if not token:
    sys.exit("Set the APIFY_TOKEN environment variable (Apify Console -> Settings -> API & Integrations).")

client = ApifyClient(token)

run_input = {
    "sources": ["stripe.com", "figma.com", "notion.com"],
    "onlyNewJobs": True,
    "skipExistingOnFirstRun": os.environ.get("SKIP_BACKLOG") == "1",
    "monitoringId": "examples-watchlist",
    # Keep the cap above each company's job count when monitoring; otherwise a reshuffled
    # list can surface older jobs that the cap had hidden.
    "maxJobsPerCompany": 2000,
    "includeDescriptions": False,
}

run = client.actor("isissa01/career-page-jobs-api").call(
    run_input=run_input,
    max_total_charge_usd=Decimal("5"),
)
if run is None:
    sys.exit("The run did not start.")

new_jobs = list(client.dataset(run.default_dataset_id).iterate_items())
if not new_jobs:
    print("No new jobs since the last run.")
else:
    print(f"{len(new_jobs)} new jobs:")
    for job in new_jobs:
        locations = "; ".join(job.get("locations", []))
        print(f"- [{job['company']}] {job['title']} ({locations}) {job['applyUrl']}")

# In monitoring mode RUN_SUMMARY also reports, per company, whether this was the first run
# and how many previously delivered jobs are no longer listed (closed roles).
summary = client.key_value_store(run.default_key_value_store_id).get_record("RUN_SUMMARY")
if summary:
    print("RUN_SUMMARY:", json.dumps(summary["value"], indent=2))
