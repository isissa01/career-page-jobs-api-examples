# Career Page Jobs API examples: Greenhouse, Lever, Ashby, Workday jobs API

**Preview the output without a token:** [Open the saved job listings](sample-output/jobs.json). Compare `company`, `title` and `applyUrl` across hiring platforms. For a company-level summary of openings by department, see the [hiring signals example](https://github.com/isissa01/company-hiring-signals-examples).

Code, n8n workflows and sample output for the **[Career Page Jobs API](https://apify.com/isissa01/career-page-jobs-api)** actor on Apify (`isissa01/career-page-jobs-api`).

> **This is a client/examples repository.** The scraper runs on the Apify platform; this repo only holds examples that call it. The actor's own source code is not here.

The actor fetches **live job postings straight from company career pages** and returns them in one JSON schema. You give it company websites (`stripe.com`), career-page URLs (`https://boards.greenhouse.io/stripe`), or bare slugs (`figma`). It works out which applicant tracking system the company uses and reads that platform's public jobs feed:

| ATS | What you can pass |
|---|---|
| Greenhouse | website, `boards.greenhouse.io/<slug>` URL, or slug |
| Lever | website, `jobs.lever.co/<slug>` URL, or slug |
| Ashby | website, `jobs.ashbyhq.com/<slug>` URL, or slug |
| SmartRecruiters | website, `jobs.smartrecruiters.com/<slug>` URL, or slug |
| Personio | website, `<slug>.jobs.personio.de` URL, or slug |
| Workday | website or full `*.myworkdayjobs.com/<site>` URL |
| Workable | website, `apply.workable.com/<slug>` URL, or slug |
| Recruitee | website, career-page URL (including custom domains), or slug |
| Teamtailor | website, career-page URL (including custom domains), or slug |
| Breezy HR | website, `<slug>.breezy.hr` URL, or slug |
| Rippling | website, `ats.rippling.com/<slug>/jobs` URL, or slug |
| Oracle HCM | website or full Oracle HCM career-site URL |

So one API call can act as a **Greenhouse jobs API**, a **Lever jobs API**, an **Ashby jobs API** or a **Workday jobs scraper**: no login, no HTML parsing, and no per-platform code on your side.

![One sample run, one schema: jobs from Stripe, Spotify, Notion, Ubisoft, 1KOMMA5° and NVIDIA](https://api.apify.com/v2/key-value-stores/8hfblcZOJ1fvkGZWj/records/jobs-table.png)

## What's in this repo

| Path | What it does |
|---|---|
| [`examples/javascript/run.mjs`](examples/javascript/run.mjs) | One-off snapshot of several companies' open jobs (Node.js, `apify-client`) |
| [`examples/javascript/monitor-new-jobs.mjs`](examples/javascript/monitor-new-jobs.mjs) | Daily monitoring: only jobs that weren't delivered before |
| [`examples/python/run.py`](examples/python/run.py) | Same snapshot in Python |
| [`examples/python/monitor_new_jobs.py`](examples/python/monitor_new_jobs.py) | Same monitoring in Python |
| [`examples/curl/run-sync.sh`](examples/curl/run-sync.sh) | One HTTP call that runs the actor and returns the jobs (JSON or CSV) |
| [`n8n/new-jobs-to-slack.json`](n8n/new-jobs-to-slack.json) | n8n workflow: daily Slack digest of new jobs |
| [`n8n/new-jobs-to-google-sheets.json`](n8n/new-jobs-to-google-sheets.json) | n8n workflow: append new jobs to a Google Sheet |
| [`sample-output/`](sample-output) | 14 real records from one run, as JSON and CSV |

## Quick start

You need an [Apify account](https://console.apify.com/sign-up) and an API token from **Apify Console → Settings → API & Integrations**. Export it as `APIFY_TOKEN`. Never put it in a URL or commit it.

### Option 1: Apify Console (no code)

1. Open the [actor page](https://apify.com/isissa01/career-page-jobs-api) and click **Try for free**.
2. Paste companies into **Companies**, one per line: `stripe.com`, `https://jobs.lever.co/spotify`, `ramp`.
3. Click **Start**. Export the results as JSON, CSV or Excel.

![Input form: company websites stripe.com, figma.com and notion.com, with monitoring mode on](https://api.apify.com/v2/key-value-stores/8hfblcZOJ1fvkGZWj/records/input-form.png)

### Option 2: Node.js

```bash
cd examples/javascript
npm install
APIFY_TOKEN=<your token> node run.mjs
```

```js
import { ApifyClient } from 'apify-client';

const client = new ApifyClient({ token: process.env.APIFY_TOKEN });
const run = await client.actor('isissa01/career-page-jobs-api').call(
    { sources: ['stripe.com', 'https://jobs.lever.co/spotify', 'ramp'], maxJobsPerCompany: 25 },
    { maxTotalChargeUsd: 1 },
);
const { items } = await client.dataset(run.defaultDatasetId).listItems();
```

### Option 3: Python

```bash
cd examples/python
pip install -r requirements.txt
APIFY_TOKEN=<your token> python run.py
```

### Option 4: plain HTTP (curl)

```bash
curl -X POST "https://api.apify.com/v2/acts/isissa01~career-page-jobs-api/run-sync-get-dataset-items?format=json&maxTotalChargeUsd=1" \
  -H "Authorization: Bearer $APIFY_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"sources": ["stripe.com", "https://jobs.lever.co/spotify"], "maxJobsPerCompany": 20}'
```

Change `format=json` to `format=csv` to get a CSV file back.

## Monitor career pages for new jobs only

Set `onlyNewJobs: true` and run on a schedule (Apify Schedules, cron, GitHub Actions, n8n). Each run returns, and bills, **only postings that earlier runs haven't delivered**. In our test, a repeat monitoring run over the same companies billed 0 jobs.

```json
{
  "sources": ["stripe.com", "figma.com", "notion.com"],
  "onlyNewJobs": true,
  "skipExistingOnFirstRun": true,
  "monitoringId": "my-watchlist",
  "maxJobsPerCompany": 2000
}
```

- **First run** returns every current job as the baseline. With `skipExistingOnFirstRun: true` it records the baseline without returning or charging for it.
- **State** is stored per company in a key-value store named `ats-jobs-scraper-monitor` in *your* Apify account.
- **`monitoringId`** keeps separate watchlists apart. It defaults to the task ID when run from a saved task, otherwise `default`. Change it to start fresh.
- **Closed roles:** the run's `RUN_SUMMARY` record (default key-value store) reports per company how many previously delivered jobs are no longer listed.
- Keep `maxJobsPerCompany` **above** each company's job count when monitoring, or older jobs hidden by the cap can show up as "new".

See [`monitor-new-jobs.mjs`](examples/javascript/monitor-new-jobs.mjs) / [`monitor_new_jobs.py`](examples/python/monitor_new_jobs.py), or import one of the [n8n workflows](#n8n-workflows).

## Input

| Field | Type | Default | Notes |
|---|---|---|---|
| `sources` | string[] | required | Company websites, career-page URLs, or slugs. Mixing is fine. |
| `ats` | string | `auto` | Force `greenhouse`, `lever`, `ashby`, `smartrecruiters`, `personio` or `workday` |
| `maxJobsPerCompany` | integer | `500` | 1–5,000 per company |
| `includeDescriptions` | boolean | `true` | Plain-text descriptions. SmartRecruiters/Workday skip them above 300 jobs per company |
| `searchText` | string | `""` | Keep jobs whose title, department, team or location contains every word |
| `onlyNewJobs` | boolean | `false` | Monitoring mode (see above) |
| `skipExistingOnFirstRun` | boolean | `false` | With monitoring: don't return or bill the backlog on the first run |
| `monitoringId` | string | task ID or `default` | Watchlist ID |
| `proxyConfiguration` | object | Apify residential | Only Workday uses the proxy; its cost is included in the per-job price |

## Output

One dataset record per job. Fields a platform doesn't publish are omitted. Full examples: [`sample-output/jobs.json`](sample-output/jobs.json), [`sample-output/jobs.csv`](sample-output/jobs.csv).

| Field | Description |
|---|---|
| `id` | Stable ID `{ats}:{source}:{platform job id}`, good for dedup and diffing |
| `title`, `company` | Job title and company name |
| `ats`, `source` | Platform and the company slug (or Workday `tenant/site`) |
| `applyUrl` | Link to view or apply |
| `locations[]`, `isRemote` | Locations as published, and a remote flag |
| `department`, `team`, `employmentType`, `experienceLevel` | Where the platform publishes them |
| `salaryMin`, `salaryMax`, `salaryCurrency`, `salaryText` | Published pay (Ashby, Lever, Personio) |
| `postedAt`, `postedOnRaw`, `updatedAt` | ISO dates; Workday list pages give a relative `postedOnRaw` like "Posted 3+ Days Ago" |
| `description` | Job description, when `includeDescriptions` is on |

Each run also writes `RUN_SUMMARY` (per-company counts: found, matched, pushed, and closed roles in monitoring mode) and `ERRORS` (sources that failed, and why) to its default key-value store.

![Salary fields from Ramp's Ashby board: salaryMin, salaryMax, salaryCurrency, salaryText](https://api.apify.com/v2/key-value-stores/8hfblcZOJ1fvkGZWj/records/salary-table.png)

Salary coverage depends on the employer. In December 2026 tests, 96% of Ramp's and 78% of OpenAI's Ashby postings carried a pay range.

## n8n workflows

Both workflows use the verified Apify community node (`@apify/n8n-nodes-apify`), operation **Run actor and get dataset**. In n8n: **Workflows → Import from file**, then follow the yellow sticky note on the canvas.

- [`new-jobs-to-slack.json`](n8n/new-jobs-to-slack.json): every morning, posts one Slack message listing the new jobs grouped by company. Quiet days send nothing.
- [`new-jobs-to-google-sheets.json`](n8n/new-jobs-to-google-sheets.json): every morning, appends one row per new job to a Google Sheet.

Credentials are not included. Add your own Apify, Slack and Google Sheets credentials after import.

## Ready-made tasks on Apify

Each opens in Apify Console with the input already filled in:

- [Track new job postings at Stripe, Figma and Notion](https://apify.com/isissa01/career-page-jobs-api/examples/track-new-jobs-stripe-figma-notion)
- [Hiring-signal feed for B2B sales prospecting](https://apify.com/isissa01/career-page-jobs-api/examples/hiring-signals-b2b-sales-prospecting)
- [Collect published salary ranges from tech job postings](https://apify.com/isissa01/career-page-jobs-api/examples/tech-salary-ranges-from-job-postings)
- [Find remote engineering jobs at startups on Ashby](https://apify.com/isissa01/career-page-jobs-api/examples/remote-engineering-jobs-ashby-startups)
- [Get all open jobs from NVIDIA's Workday careers site](https://apify.com/isissa01/career-page-jobs-api/examples/nvidia-workday-jobs)
- [Export a company's Greenhouse job board to CSV](https://apify.com/isissa01/career-page-jobs-api/examples/export-greenhouse-job-board-csv)
- [Build a job-board feed from company career pages](https://apify.com/isissa01/career-page-jobs-api/examples/job-board-feed-from-career-pages)

## Pricing

Actor pricing: **$2 per 1,000 jobs returned** ($0.002 per job). Each run also has a small Actor start event ($0.00005 per GB of memory), including runs that find nothing. In only-new-jobs mode, repeat jobs are not billed. The API examples pass a `maxTotalChargeUsd` cap; adjust it to your watchlist. Separate platform or hosting charges may apply.

## Limitations

- **12 supported hiring platforms.** Companies on iCIMS, Taleo, SuccessFactors or a fully custom careers site are not supported.
- **You choose the companies.** This isn't a search over the whole job market like LinkedIn or Indeed. It reads the career pages you list.
- **Website lookup reads public HTML,** at most 6 pages per site. If a careers page builds its job-board link with JavaScript (common with Workday), paste the full board URL instead. In our tests, 24 of 24 company websites resolved to the right board, but other sites can fail.
- **Salary** appears only where the employer publishes it and the feed exposes it. Coverage varies across Ashby, Lever, Personio, Recruitee, Rippling and Breezy HR.
- **Descriptions on SmartRecruiters, Workday, Rippling and Oracle HCM** need one extra request per job, so they're skipped for companies with more than 300 open roles.
- **Workday dates:** list pages give relative strings (`postedOnRaw`). An ISO `postedAt` is added only when descriptions are fetched.
- **`run-sync` endpoints wait up to 300 seconds.** For large watchlists, start an async run and read the dataset when it finishes.
- **Freshness** is whatever the company's own job feed says at run time. Nothing is cached between runs except the monitoring state.

## FAQ

**Is there an official Greenhouse / Lever / Workday jobs API?**
Hiring platforms use different URL schemes, pagination and field names. The actor wraps the 12 supported platforms behind one input and output schema, and can look for the right board from a company's website.

**Do I need to know which ATS a company uses?**
No. Pass the company website and the actor finds the board. If you already know the board URL, passing it is faster.

**How do I scrape company career pages into CSV?**
Use [`run-sync.sh`](examples/curl/run-sync.sh) with `FORMAT=csv`, or export the dataset from Apify Console.

## Links

- Actor on Apify Store: https://apify.com/isissa01/career-page-jobs-api
- Apify API client for JavaScript: https://docs.apify.com/api/client/js/
- Apify API client for Python: https://docs.apify.com/api/client/python/
- Apify n8n integration: https://docs.apify.com/platform/integrations/n8n

Questions or a career page that doesn't resolve? Open an issue on the actor's [Issues tab](https://apify.com/isissa01/career-page-jobs-api/issues) with the URL.

## License

The examples in this repository are MIT licensed (see [LICENSE](LICENSE)). The actor itself is a paid service on Apify and is not covered by this license.
