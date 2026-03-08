# reddit-problem-finder MVP plan

Research date: March 8, 2026

## Product thesis

The source idea is simple: repeated complaints in Reddit communities can reveal unmet needs. The product opportunity is not "find angry posts"; it is "turn noisy Reddit complaints into ranked, evidence-backed SaaS wedges."

There is already visible product demand for "mine Reddit for pains and opportunities" workflows, which validates the category even if the implementation details differ.[^6]

For an OpenClaw skill, the best MVP is a local, transparent research workflow that:

1. Finds relevant subreddits for a market or accepts user-provided subreddits.
2. Collects recent, high-signal threads and validating comments.
3. Extracts atomic pain points, workarounds, and buying signals.
4. Clusters recurring problems across authors, threads, and subreddits.
5. Scores each cluster by pain intensity, recurrence, monetization potential, and feasibility.
6. Produces a Markdown + JSON opportunity brief with permalinks, evidence counts, and suggested product wedges.

The skill should optimize for research compression, not full automation. The output should help a founder decide what to interview, prototype, or ignore next.

## Assumptions from source post

The inspiration post appears to describe a manual niche-mining workflow: go to Reddit, find a subreddit with meaningful size, review top posts from the last month, read complaints, and treat repeated complaints as a niche signal.[^1] The attached image and trailing text were not fully recoverable from oEmbed, so the assumptions below are partly inferred.

- The post treats subreddit size as a proxy for market size. For the MVP, this should be a soft prior, not a hard rule. Many valuable B2B or expert communities are well below 50k members.
- The post treats "top this month" as a freshness filter. The MVP should preserve that, but compare it with a longer window so one viral rant does not dominate the result.
- The post uses recurrence as the core signal. This is directionally right, but the skill should define recurrence as repeated pain across unique authors and threads, not repeated comments in one thread.
- The post assumes complaints are enough to infer product opportunity. The MVP should add two extra checks: willingness-to-pay signals and buildability.
- The post implies that once complaints recur, "the product writes itself." In practice, the output should stop at problem framing, wedge ideas, and evidence. It should not pretend validation is complete.

## User stories

- As an indie founder, I want to enter a market prompt like "bookkeeping for freelancers" and get a ranked list of recurring Reddit pain points with evidence links.
- As a founder with a hypothesis, I want to analyze specific subreddits I already know so I can validate whether the problem is recurring or just anecdotal.
- As a product marketer, I want clusters labeled in the audience's own language so I can turn them into positioning, content, and interview questions.
- As a researcher, I want raw evidence preserved as permalinked references so I can audit every claim the skill makes.
- As a cautious operator, I want usernames minimized and sensitive communities excluded by default so the workflow stays compliant and low-risk.
- As a user blocked on Reddit API approval, I want to analyze user-supplied JSON exports or a list of thread URLs so the analysis pipeline is still useful before live collection is available.
- As an analyst, I want machine-readable output so I can move the findings into a spreadsheet, issue tracker, or follow-up workflow.

## Data sources + collection strategy

### Principles

- Default to official Reddit access only. Do not design the MVP around HTML scraping or third-party scrapers.[^2][^3][^5]
- Separate collection from analysis. This is the biggest architecture decision in the plan.
- Use recent top content for the first pass, then use comments to validate intensity, workaround behavior, and recurrence.
- Store the minimum raw content needed for the active run and aggressively purge cached content to comply with deletion rules.[^3][^5]

### MVP sources

| Source | What it provides | MVP use | Notes |
| --- | --- | --- | --- |
| User market prompt | ICP terms, jobs-to-be-done, keywords | Seeds discovery and report framing | Always available |
| User-provided subreddit allowlist | Known audience communities | Fast analysis mode | Best path when discovery is not needed |
| `/subreddits/search` | Candidate subreddits by title/description | Discovery mode | Official listing endpoint supports `q`, `limit`, and relevance/activity sorting.[^7] |
| `/r/{subreddit}/about` | Description, subscriber count, metadata | Community fit and quality scoring | Official subreddit metadata endpoint.[^8] |
| `/r/{subreddit}/top?t=month` via listing/sort | High-signal recent threads | Mirrors the source post heuristic | Official listing supports time filters including month/year.[^9] |
| `/r/{subreddit}/search` | Complaint-intent targeted retrieval | Optional enrichment after top posts | Useful for non-viral pains if search quality is acceptable.[^10] |
| `/comments/{article}` + `/api/morechildren` | Comment tree, agreement, workarounds, tool mentions | Recurrence and pain validation | Comment retrieval should happen only for shortlisted threads to conserve request budget.[^11] |
| User-supplied JSON/URL fixtures | Pre-collected Reddit data | Analysis-only fallback | Needed if API approval is unavailable |

### Recommended MVP collection flow

1. Require either a market prompt or seed subreddits.
2. If the user starts with a market prompt, run subreddit discovery with `/subreddits/search`.
3. Score candidate subreddits by relevance, text density, activity proxy, and community type.
4. Fetch `/about` for the top candidate subreddits.
5. Pull `top?t=month` for each chosen subreddit. Optionally pull `top?t=year` for stability comparison.
6. Run a cheap first-pass classifier on post title/body to shortlist likely complaint threads.
7. Fetch comments only for shortlisted threads.
8. Extract complaint units, workaround units, money talk, competitor mentions, and explicit solution requests.
9. Cluster and score.
10. Emit a Markdown brief and structured JSON.

### Practical request budget for MVP

Use conservative defaults so one run stays well within the documented 100 QPM ceiling.[^3]

- Default subreddit count: 5
- Default top posts per subreddit: 40
- Default shortlisted threads for comments per subreddit: 10
- Default comment depth: 2
- Default additional children requests: capped and sequential
- Internal throttle target: 60 QPM soft cap even if the documented limit is higher

This keeps the skill safe even if Reddit tightens practical enforcement or if some endpoints are slower than expected.

## Scoring model (pain intensity, recurrence, monetization potential, feasibility)

Every cluster gets four primary scores on a 0-100 scale plus a final weighted opportunity score.

### 1) Pain intensity

Signals:

- Explicit frustration language: "frustrating", "hate", "annoying", "broken", "manual", "waste of time"
- Consequence language: lost money, missed deadlines, churn, rework, compliance risk
- Workaround language: spreadsheet, copy/paste, duct tape, switching between tools
- Engagement quality: strong upvotes plus many agreeing comments
- Urgency: "every day", "every week", "constantly", "again"

Suggested formula:

`pain_intensity = 0.30 severity + 0.20 consequence + 0.20 workaround_cost + 0.15 urgency + 0.15 engagement`

### 2) Recurrence

Signals:

- Number of unique authors mentioning the same pain
- Number of distinct threads
- Number of subreddits where the pain appears
- Time spread across the selected window
- Similarity stability inside the cluster

Suggested formula:

`recurrence = 0.35 unique_authors + 0.30 unique_threads + 0.20 temporal_spread + 0.15 cross_subreddit_repeat`

Hard gate for MVP:

- Reject or heavily down-rank clusters with fewer than 3 unique authors.
- Down-rank clusters dominated by one thread, one rant, or one meme format.

### 3) Monetization potential

Signals:

- Direct money talk: "I'd pay", "what tool do you use", pricing complaints, budget mentions
- B2B/workflow context rather than pure entertainment complaints
- Existing spend: users mention current tools, consultants, VAs, agencies, or paid alternatives
- Job criticality: revenue, reporting, customer delivery, operations, compliance
- Buyer clarity: clear persona and use case

Suggested formula:

`monetization = 0.30 money_talk + 0.25 job_criticality + 0.20 existing_spend + 0.15 buyer_clarity + 0.10 business_context`

### 4) Feasibility

Signals:

- Problem narrowness and clear scope
- Workflow clarity: recognizable input -> transform -> output pattern
- Existing workaround simplicity: spreadsheets and manual routines are good wedge signals
- Integration burden
- Policy/data/compliance burden
- Crowding risk from entrenched incumbents

Suggested formula:

`feasibility = 0.30 workflow_clarity + 0.20 narrow_scope + 0.20 low_integration_burden + 0.15 low_compliance_risk + 0.15 low_build_complexity`

### Final score

`opportunity_score = 0.30 pain_intensity + 0.30 recurrence + 0.25 monetization + 0.15 feasibility`

Also compute:

- `confidence_score`: sample size, evidence diversity, cluster cohesion
- `novelty_score`: optional later feature to identify under-served or emerging pains

## Clustering/normalization approach

The system should cluster complaint units, not whole threads. A single thread often contains multiple pains.

### Normalization pipeline

1. Clean text: strip Markdown noise, links, obvious bot boilerplate, and deleted/removed placeholders.
2. Redact user identifiers in working memory unless explicitly needed for compliance checks.
3. Split post/comment text into atomic complaint candidates at sentence or clause level.
4. Classify each unit into one or more tags:
   - `pain`
   - `solution_request`
   - `workaround`
   - `money_talk`
   - `competitor_complaint`
   - `feature_gap`
5. Lemmatize and normalize common variants:
   - "copy paste", "copy-pasting", "manually moving data" -> manual transfer
   - "excel", "spreadsheet", "google sheets" -> spreadsheet workaround
6. Generate embeddings for each normalized unit.
7. Cluster with a density-based method such as HDBSCAN so cluster size can vary.
8. Use an LLM only for cluster labeling and brief synthesis, not for the primary grouping logic.
9. Merge near-duplicate clusters with a second-pass similarity threshold and shared keyword overlap.

### Why hybrid clustering

Pure keyword rules miss paraphrases. Pure LLM summaries are hard to test and drift over time. A hybrid approach gives:

- deterministic retrieval and grouping
- auditable evidence membership
- stable tests
- better cluster names after LLM labeling

### Canonical label format

Each cluster should resolve to:

- `persona`
- `job_to_be_done`
- `canonical_problem`
- `current_workaround`
- `desired_outcome`

Example label:

`Solo bookkeepers struggle to reconcile invoices across email and spreadsheets without dropping follow-ups.`

## Output schema examples

### Problem cluster example

```json
{
  "problem_id": "pain_014",
  "canonical_problem": "Manual follow-up and status tracking across email and spreadsheets",
  "persona": "solo recruiter",
  "job_to_be_done": "keep candidates moving without losing context",
  "current_workarounds": [
    "Google Sheets pipeline tracker",
    "calendar reminders",
    "copy/paste from email threads"
  ],
  "scores": {
    "pain_intensity": 81,
    "recurrence": 74,
    "monetization": 69,
    "feasibility": 72,
    "opportunity_score": 75,
    "confidence_score": 78
  },
  "signals": {
    "unique_authors": 11,
    "unique_threads": 7,
    "unique_subreddits": 2,
    "money_talk_mentions": 3,
    "workaround_mentions": 9,
    "competitor_mentions": 4
  },
  "evidence": [
    {
      "subreddit": "recruiting",
      "thread_id": "abc123",
      "comment_id": "def456",
      "permalink": "https://reddit.com/...",
      "excerpt_redacted": "I am still juggling Gmail and a spreadsheet to remember who needs follow-up.",
      "upvotes": 89,
      "created_utc": "2026-02-17T12:03:00Z"
    }
  ]
}
```

### Opportunity brief example

```json
{
  "run_id": "2026-03-08T21:00:00Z",
  "query": "recruiter workflows",
  "subreddits_analyzed": ["recruiting", "sales", "smallbusiness"],
  "time_window_days": 90,
  "top_opportunities": [
    {
      "problem_id": "pain_014",
      "title": "Lightweight follow-up CRM for solo recruiters",
      "why_now": "Users repeatedly describe email-plus-spreadsheet workflows and missed follow-ups.",
      "who_pays": "solo recruiters and small agencies",
      "product_wedge": "email sync, candidate status board, reminder automation",
      "risks": [
        "crowded ATS market",
        "email provider integration needed"
      ],
      "next_interview_questions": [
        "What breaks first in your current workflow?",
        "Which step would you pay to automate today?",
        "What tool did you try before falling back to spreadsheets?"
      ]
    }
  ]
}
```

## CLI/skill UX

### Natural language skill triggers

- "Find Reddit pain points for freelance bookkeepers."
- "Analyze r/freelance and r/smallbusiness for repeated complaints that could become SaaS ideas."
- "Turn these Reddit threads into ranked product opportunities."

### Recommended CLI shape

```bash
reddit-problem-finder discover "freelance bookkeeping" --limit-subreddits 8
reddit-problem-finder analyze --subreddits freelance,smallbusiness,bookkeeping --window 90d
reddit-problem-finder analyze --input tests/fixtures/reddit/freelance-bookkeeping.json
reddit-problem-finder report runs/2026-03-08T21-00-00Z/opportunities.json
```

### UX flow

1. Ask the user for either a market prompt or explicit subreddits.
2. Ask whether approved Reddit API access is available.
3. If not, switch to fixture/import mode instead of failing.
4. Show the planned scope before collection:
   - subreddit count
   - time window
   - expected request budget
5. Produce two outputs:
   - concise Markdown brief for humans
   - JSON for downstream automation

### What the skill should say by default

- what communities were analyzed
- how many unique threads/comments were processed
- the top 5 problem clusters
- why each cluster ranked highly
- what evidence supports it
- what a plausible software wedge is
- what should be validated next with humans

## Safety/compliance/rate limits

This section is the biggest non-product constraint in the whole plan.

### Policy constraints as of March 8, 2026

- As of November 11, 2025, Reddit's Responsible Builder Policy says API access requires explicit approval and forbids misrepresenting or masking the use case.[^2]
- As of March 2, 2026, the Reddit Data API Wiki says OAuth is required, traffic without OAuth can be blocked, unique User-Agent strings are required where possible, deleted content must be removed, and the free usage ceiling is 100 QPM per OAuth client ID averaged over a 10-minute window.[^3]
- Reddit's Data API Terms restrict access to approved methods, allow Reddit to enforce limits at its discretion, and prohibit training ML/AI models on user content without the necessary permission.[^4]
- Reddit's Public Content Policy says deleted content, private communities, quarantined/private material, and sensitive profiling use cases are out of bounds for licensees and other authorized access patterns.[^5]

### MVP compliance posture

- Official API only for live collection.
- BYO approved credentials.
- Read-only analysis. No posting, commenting, messaging, or outreach automation.
- Default exclusion of NSFW, private, quarantined, and obviously sensitive categories.
- Default minimization of usernames in outputs.
- Raw content cache TTL at or under 48 hours; faster purge is better.[^3]
- Recompute old reports from fresh data before sharing them externally.
- Prefer local embeddings/classifiers. If external model APIs are used later, they must have no-training / low-retention guarantees and should be optional.

### Sensitive-domain guardrails

Block by default, or require explicit opt-in with extra warnings, for communities centered on:

- health and mental health
- addiction and recovery
- sexual orientation or sex life
- religion or political affiliation
- criminal history
- minors
- acute financial hardship

Reason: Reddit explicitly restricts profiling or segmenting users based on sensitive characteristics.[^2][^5]

## Architecture and file layout

The skill should be built so that collection is swappable and analysis is testable offline.

```text
reddit-problem-finder/
├── docs/
│   └── plan.md
├── SKILL.md
├── agents/
│   └── openai.yaml
├── references/
│   ├── reddit-policy-notes.md
│   ├── scoring-rubric.md
│   └── output-schemas.md
├── scripts/
│   ├── reddit_problem_finder.py
│   └── lib/
│       ├── collectors.py
│       ├── reddit_client.py
│       ├── normalize.py
│       ├── extract.py
│       ├── cluster.py
│       ├── score.py
│       ├── report.py
│       └── schemas.py
├── tests/
│   ├── fixtures/
│   │   ├── reddit/
│   │   └── golden/
│   ├── test_cli.py
│   ├── test_normalize.py
│   ├── test_clustering.py
│   ├── test_scoring.py
│   └── test_policy_guards.py
└── runs/
    └── .gitignore
```

### Module responsibilities

- `collectors.py`: API collector and import-mode collector behind one interface
- `reddit_client.py`: OAuth, rate-limit awareness, retries, and deletion-aware fetch helpers
- `normalize.py`: cleaning, redaction, atomic complaint extraction prep
- `extract.py`: heuristics and model-assisted classification for pain/workaround/money signals
- `cluster.py`: embeddings, clustering, labeling
- `score.py`: score computation and thresholding
- `report.py`: Markdown and JSON output rendering
- `schemas.py`: typed output contracts

## Test strategy

The MVP should be testable without live Reddit access in CI.

### Unit tests

- normalization and redaction rules
- complaint/workaround/money-talk tagging
- score formulas and threshold behavior
- safety filters and sensitive-domain blocking

### Fixture-based integration tests

- sanitized subreddit fixture -> stable cluster labels
- multi-thread fixture -> recurrence score behaves correctly
- stale or deleted content fixture -> purge path works

### Contract tests

- run only when approved credentials are available
- verify OAuth, User-Agent, rate-limit parsing, and pagination behavior
- verify retry/backoff on rate-limit headers

### Golden report tests

- fixed input fixture should produce stable top opportunities and stable JSON shape
- allow light wording variance in summaries, but enforce stable IDs, counts, and scores within tolerance

### Manual evaluation

Prepare a small benchmark set of 3-5 markets where a human reviewer labels:

- true recurring pains
- false positives
- obvious monetization signals
- obvious non-starters

Success criteria for MVP:

- top 5 output contains at least 3 clusters a human reviewer would investigate further
- each top cluster has at least 3 distinct evidence items
- no usernames or sensitive communities leak into default report output

## Milestones (MVP, v1)

### MVP

Goal: produce a trustworthy research brief from either approved Reddit API access or user-supplied fixtures.

Scope:

- analyze user-specified subreddits or discovered subreddits from a market prompt
- collect top monthly threads and selected comments
- extract complaint, workaround, and money-talk signals
- cluster recurring pains
- score and rank opportunities
- output Markdown + JSON
- enforce policy guardrails and conservative throttling

Non-goals:

- no dashboard
- no auto-posting or outreach
- no full-web crawling
- no automated competitive teardown beyond simple tool mention extraction

### v1

Goal: make the skill stronger at discovery, comparison, and repeatable founder workflows.

Scope additions:

- cross-subreddit discovery ranking
- month vs year trend comparison to separate spikes from durable pains
- saved run diffing so users can track emerging pains over time
- better persona extraction and "who pays" detection
- competitor mention mining and incumbent weakness summaries
- export adapters for CSV, Notion, or issue trackers
- richer interview-question generation

### Recommendation on sequence

Because Reddit access approval is now a gating risk, the smartest sequence is:

1. build the analysis pipeline against sanitized fixtures first
2. add the official collector second
3. ship discovery/search enrichment after the basic cluster/scoring outputs are trustworthy

That order keeps the repo useful even if access approval takes time.

[^1]: Source inspiration post: [MONTE / @fromzerotomill status 2030729593930572208](https://x.com/fromzerotomill/status/2030729593930572208) on March 8, 2026. Text was recoverable via Twitter/X oEmbed: [publish.twitter.com/oembed](https://publish.twitter.com/oembed?omit_script=true&url=https://x.com/fromzerotomill/status/2030729593930572208).
[^2]: Reddit Responsible Builder Policy, updated November 11, 2025: [support.reddithelp.com](https://support.reddithelp.com/hc/en-us/articles/42728983564564-Responsible-Builder-Policy).
[^3]: Reddit Data API Wiki, updated March 2, 2026: [support.reddithelp.com](https://support.reddithelp.com/hc/en-us/articles/16160319875092-Reddit-Data-API-Wiki).
[^4]: Reddit Data API Terms: [redditinc.com](https://redditinc.com/policies/data-api-terms).
[^5]: Reddit Public Content Policy, updated May 29, 2025: [support.reddithelp.com](https://support.reddithelp.com/hc/en-us/articles/26410290525844-Public-Content-Policy).
[^6]: Existing market validation examples: [Problem Perception](https://www.problemperception.com/) and [GummySearch product page](https://gummysearch.com/product/).
[^7]: Reddit API docs, `/subreddits/search`: [reddit.com/dev/api](https://www.reddit.com/dev/api/).
[^8]: Reddit API docs, `/r/subreddit/about`: [reddit.com/dev/api](https://www.reddit.com/dev/api/).
[^9]: Reddit API docs, listing/sort time filters for `/top`: [reddit.com/dev/api](https://www.reddit.com/dev/api/).
[^10]: Reddit API docs, `/r/subreddit/search`: [reddit.com/dev/api](https://www.reddit.com/dev/api/).
[^11]: Reddit API docs, `/comments/{article}` and `/api/morechildren`: [reddit.com/dev/api/](https://www.reddit.com/dev/api/).
