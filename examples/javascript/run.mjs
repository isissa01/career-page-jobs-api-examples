// One-off snapshot: fetch the open jobs of a few companies from their career pages.
//
//   APIFY_TOKEN=... node run.mjs
//
// Cost: $2 per 1,000 jobs returned. With maxJobsPerCompany = 25 and four companies,
// this run returns at most 100 jobs (at most $0.20). maxTotalChargeUsd caps it anyway.

import { ApifyClient } from 'apify-client';

const token = process.env.APIFY_TOKEN;
if (!token) {
    console.error('Set the APIFY_TOKEN environment variable (Apify Console → Settings → API & Integrations).');
    process.exit(1);
}

const client = new ApifyClient({ token });

const input = {
    // Any mix of company websites, career-page URLs, and bare slugs.
    sources: [
        'stripe.com', // website: the actor finds the Greenhouse board behind it
        'https://jobs.lever.co/spotify', // Lever career-page URL
        'ramp', // bare slug: probed across Greenhouse, Lever, Ashby, SmartRecruiters, Personio
        'https://nvidia.wd5.myworkdayjobs.com/NVIDIAExternalCareerSite', // Workday URL
    ],
    maxJobsPerCompany: 25,
    includeDescriptions: false, // smaller records; set true for plain-text job descriptions
    // searchText: 'engineer', // keep only jobs whose title/department/team/location contains every word
};

const run = await client.actor('isissa01/career-page-jobs-api').call(input, { maxTotalChargeUsd: 1 });
console.log(`Run ${run.id} finished with status ${run.status}`);

const { items } = await client.dataset(run.defaultDatasetId).listItems();
console.log(`${items.length} jobs`);
console.table(
    items.map((job) => ({
        company: job.company,
        ats: job.ats,
        title: job.title,
        location: (job.locations ?? []).join('; '),
        remote: job.isRemote,
        salary: job.salaryText ?? '',
    })),
);

// Per-company counts (found / matched / pushed) and any sources that failed to resolve.
const store = client.keyValueStore(run.defaultKeyValueStoreId);
const summary = await store.getRecord('RUN_SUMMARY');
if (summary) console.log('RUN_SUMMARY:', JSON.stringify(summary.value, null, 2));
const errors = await store.getRecord('ERRORS');
if (errors) console.log('ERRORS:', JSON.stringify(errors.value, null, 2));
