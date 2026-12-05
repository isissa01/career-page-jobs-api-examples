// Monitoring: return only jobs that earlier runs haven't delivered yet.
// Run it daily (cron, GitHub Actions, or an Apify schedule) and you get, and pay for,
// only the postings that appeared since the last run.
//
//   APIFY_TOKEN=... node monitor-new-jobs.mjs
//
// The first run for each company returns all of its current jobs and stores them as the
// baseline. Set SKIP_BACKLOG=1 to record the baseline without returning or paying for it.
//
// State lives in a key-value store named "ats-jobs-scraper-monitor" in your own Apify
// account, separated by monitoringId. Change the ID to start a fresh watchlist.

import { ApifyClient } from 'apify-client';

const token = process.env.APIFY_TOKEN;
if (!token) {
    console.error('Set the APIFY_TOKEN environment variable (Apify Console → Settings → API & Integrations).');
    process.exit(1);
}

const client = new ApifyClient({ token });

const input = {
    sources: ['stripe.com', 'figma.com', 'notion.com'],
    onlyNewJobs: true,
    skipExistingOnFirstRun: process.env.SKIP_BACKLOG === '1',
    monitoringId: 'examples-watchlist',
    // Keep the cap above each company's job count when monitoring; otherwise a reshuffled
    // list can surface older jobs that the cap had hidden.
    maxJobsPerCompany: 2000,
    includeDescriptions: false,
};

const run = await client.actor('isissa01/career-page-jobs-api').call(input, { maxTotalChargeUsd: 5 });
const { items } = await client.dataset(run.defaultDatasetId).listItems();

if (items.length === 0) {
    console.log('No new jobs since the last run.');
} else {
    console.log(`${items.length} new jobs:`);
    for (const job of items) {
        console.log(`- [${job.company}] ${job.title} (${(job.locations ?? []).join('; ')}) ${job.applyUrl}`);
    }
}

// In monitoring mode RUN_SUMMARY also reports, per company, whether this was the first run
// and how many previously delivered jobs are no longer listed (closed roles).
const summary = await client.keyValueStore(run.defaultKeyValueStoreId).getRecord('RUN_SUMMARY');
if (summary) console.log('RUN_SUMMARY:', JSON.stringify(summary.value, null, 2));
