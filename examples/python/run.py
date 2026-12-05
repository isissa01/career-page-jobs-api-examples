"""One-off snapshot: fetch the open jobs of a few companies from their career pages.

    APIFY_TOKEN=... python run.py

Cost: $2 per 1,000 jobs returned. With max_jobs_per_company = 25 and four companies,
this run returns at most 100 jobs (at most $0.20). max_total_charge_usd caps it anyway.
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
    # Any mix of company websites, career-page URLs, and bare slugs.
    "sources": [
        "stripe.com",  # website: the actor finds the Greenhouse board behind it
        "https://jobs.lever.co/spotify",  # Lever career-page URL
        "ramp",  # bare slug: probed across Greenhouse, Lever, Ashby, SmartRecruiters, Personio
        "https://nvidia.wd5.myworkdayjobs.com/NVIDIAExternalCareerSite",  # Workday URL
    ],
    "maxJobsPerCompany": 25,
    "includeDescriptions": False,  # smaller records; set True for plain-text job descriptions
    # "searchText": "engineer",  # keep only jobs whose title/department/team/location contains every word
}

run = client.actor("isissa01/career-page-jobs-api").call(
    run_input=run_input,
    max_total_charge_usd=Decimal("1"),
)
if run is None:
    sys.exit("The run did not start.")
print(f"Run {run.id} finished with status {run.status}")

jobs = list(client.dataset(run.default_dataset_id).iterate_items())
print(f"{len(jobs)} jobs")
for job in jobs:
    locations = "; ".join(job.get("locations", []))
    salary = job.get("salaryText", "")
    print(f"[{job['ats']}] {job['company']}: {job['title']} | {locations} | remote={job['isRemote']} {salary}")

# Per-company counts (found / matched / pushed) and any sources that failed to resolve.
store = client.key_value_store(run.default_key_value_store_id)
for key in ("RUN_SUMMARY", "ERRORS"):
    record = store.get_record(key)
    if record:
        print(f"{key}:", json.dumps(record["value"], indent=2))
