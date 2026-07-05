# StartupJobs Scraper — Improvement Plan

This document reviews the current state of the project (Python/Selenium scraper + FastAPI stub + Nuxt 3 frontend) and lays out a phased plan to modernize it and make it work reliably.

## Current architecture

```
src/StartupJobsScraper.py   Selenium scraper + statistics analyzer + CLI entry point
src/main.py                 FastAPI app (barely used, partly broken)
files/*.json                Scraped snapshots, committed to git
frontend/                   Nuxt 3 app; its Nitro server routes read ../files/*.json directly
```

The FastAPI backend is effectively dead weight: the frontend never calls it — Nuxt's own server routes read the JSON files straight from disk. The real pipeline is `Selenium scraper → JSON file → Nuxt server routes → Pinia store → pages`.

## Biggest problem: the scraping approach

The scraper drives a headless Chrome with Selenium and locates everything through **Tailwind utility-class CSS selectors** (`a.group`, `div.text-lg`, `div.line-clamp-1`, `aside.relative.col-span-12`, `div.label-sm.mb-1.text-neutral-400`). These classes are a styling artifact, not a contract — any redesign or even a CSS refactor on startupjobs.cz silently breaks the scraper. It also visits every job's detail page sequentially with `time.sleep()` calls, so a run over ~300 jobs takes on the order of half an hour.

### Recommended replacement, in order of preference

1. **Official API.** StartupJobs publishes public API & webhook docs for developers
   (https://www.startupjobs.com/for-companies/dev, help article "StartupJobs Dev" at
   https://firmy.startupjobs.cz/en/articles/9506864-startupjobs-dev). The documented
   `GET https://api.startupjobs.cz/company/offers` endpoint returns offers as JSON with
   names, locations, seniorities, areas, salary, timestamps — i.e. everything this project
   currently reverse-engineers from the DOM, already structured. It is company-scoped, so
   step one is simply to email support@startupjobs.com and ask about read access for
   aggregate listings. If granted, the whole Selenium layer collapses into one `httpx` call.

2. **The site's internal JSON endpoints.** startupjobs.cz/nabidky is a SPA; the job list and
   the "load more" button are fed by XHR calls returning JSON. Open the page with DevTools →
   Network → XHR/Fetch, note the request the list makes (including its pagination
   parameters), and replay it with `httpx` + the same query params the current code builds
   (`lokalita=…`, `pracovni-rezim=…`). One paginated JSON endpoint replaces the whole
   "click load-more in a browser" loop. Caveat: the site fronts non-browser traffic with bot
   protection (plain HTTPS requests from this environment got 403), so browser-like headers
   or option 3 may be needed.

3. **Playwright with network capture (robust fallback).** If direct HTTP is blocked, keep a
   real browser but stop parsing the DOM: use Playwright, navigate once, and capture the
   XHR JSON responses via `page.on("response", …)`. You get the structured payload the site
   itself renders from, immune to CSS changes, and Playwright's auto-waiting removes every
   `time.sleep()` and `WebDriverWait` in the codebase. Playwright also manages its own
   browser binaries, replacing `webdriver_manager`.

Whichever path wins, the DOM-selector code should be deleted, not kept as a fallback — two scraping paths means two things to maintain and the broken one always rots.

## Concrete bugs found (fix regardless of the rewrite)

### Python

| Where | Bug |
|---|---|
| `src/main.py:37` | `/jobs` lists `os.listdir()` (CWD) but the scraper saves to `../files/` (`StartupJobsScraper.py:337`) — the endpoint can never find the data it's supposed to serve. |
| `src/main.py:27` | `/scrape` is a synchronous GET that blocks the event loop for the entire ~30-minute scrape; any HTTP client will time out long before it finishes. Should be a POST that enqueues a background task and a status endpoint — or the endpoint should be dropped entirely (see Phase 2). |
| `src/main.py:17` | CORS `allow_origins=["*"]` with `allow_credentials=True` — an invalid combination per the CORS spec, and already flagged `TODO` in the code. |
| `StartupJobsScraper.py:504-515` | `extract_salary` regex `\d+\s*\d*` on `"80 - 120 000 Kč"` yields `[80, 120000]` — the lower bound loses its thousands ("80" should be 80 000). Only `max()` is used today so the stored amount happens to be right, but the function is wrong the moment anyone wants the range or average. |
| `StartupJobsScraper.py` (missing file) | The README tells users to `pip install -r requirements.txt`, but **there is no requirements.txt in the repo**. The project cannot be installed from a fresh clone. |
| `StartupJobsScraper.py:263` | `salary_text and extract_salary` checks disagree: `salary_text` is detected by `'Kč' in detail` but `extract_salary` re-scans all details — duplicated detection, and a third, different salary parser lives in the frontend (`stores/jobs.ts:93-108`). One parser, one place. |

### Frontend (Nuxt server routes)

| Where | Bug |
|---|---|
| `frontend/server/api/jobs/file/[filename].ts:15` | **Path traversal vulnerability**: the route param is joined into a filesystem path unchecked, so `/api/jobs/file/..%2F..%2F..%2Fetc%2Fpasswd` reads arbitrary files. Must validate the filename against `^startup_jobs_\d{8}_\d{6}\.json$` (or resolve and verify the path stays inside `files/`). |
| `frontend/server/api/jobs/search.ts:18-19` | Reads from `..` instead of `../files` (finds nothing), and calls `require('fs')` inside an ES module — crashes at runtime under Nitro. This endpoint has clearly never worked; `jobs.ts` already implements `?q=` search, so delete `search.ts`. |
| `frontend/stores/jobs.ts:97` | The `salaryStats` **getter mutates state** (`job.salary.text = job.salary?.text?.replace(/ /g, '')`) — a Pinia anti-pattern that corrupts the displayed salary text for every other consumer after the getter first runs. |
| `frontend/server/api/*.ts` | Every route re-implements "find files dir, list, read, parse" with `process.cwd() + '../files'` — this breaks the moment the app is built and deployed from a different working directory. Extract one `server/utils/jobsData.ts` helper and make the data dir configurable via `runtimeConfig`. |
| `frontend/stores/jobs.ts:112-146` | Uses raw `fetch()` in actions — loses Nuxt SSR/hydration benefits; should be `$fetch`/`useFetch`. The `Job` interface is also missing fields the data actually has (`role`, `details`). |

### Code-quality issues (not bugs, but maintenance cost)

- `extract_skills_from_detail_page` is ~135 lines of nested try/except with duplicated blocks for "key skills" vs "other skills" — one parameterized helper would do.
- `print()` everywhere instead of `logging`; broad `except Exception` that swallows real failures and makes "flawless" impossible to verify.
- Classification logic (seniority / role / work-type keyword matching) is inlined in the scraping loop. These are pure functions on strings — they should live in their own module with unit tests, because they're the part most likely to be wrong (e.g. any job title containing "data" anywhere maps to the `data` role).
- `JobStatisticsAnalyzer` duplicates aggregations the frontend store also computes (skills counts, seniority distribution, salary stats). Compute statistics in **one** place — since the frontend already derives everything from the raw `jobs` array, the `analysis` block in the JSON files is dead weight.
- No tests, no linter, no CI, no type checking on the Python side.

## Target architecture

```
scraper/            Python package (pyproject.toml, uv/pip installable)
  ├─ fetch.py       httpx (or Playwright-capture) client for startupjobs data
  ├─ classify.py    pure functions: salary parsing, seniority, role, work-type
  ├─ store.py       SQLite persistence (jobs table keyed by offer URL/id)
  └─ cli.py         `python -m scraper` — argparse: --location, --radius, --db
data/jobs.sqlite    single database instead of timestamped JSON snapshots
frontend/           Nuxt app; Nitro routes query SQLite (better-sqlite3)
.github/workflows/  ci.yml (lint + tests) and scrape.yml (cron)
```

- **Drop FastAPI entirely.** It serves no traffic today; Nuxt's Nitro server is already the API. The scraper becomes a CLI invoked manually or by cron — one fewer service to run, deploy, and keep in sync.
- **SQLite instead of timestamped JSON files.** Keying jobs by their URL/offer-id gives dedup across runs, "first seen / last seen" tracking, real trend statistics over time (currently impossible), and incremental scrapes. A one-off migration script imports the existing `files/*.json`. The current "pick a JSON file" UI becomes a date-range picker over real history.
- **Scheduled scraping via GitHub Actions cron** (or systemd timer if self-hosted): scrape nightly, commit/upload the DB artifact, so data stays fresh without anyone remembering to run anything.

## Phased execution plan

**Phase 0 — Make it installable (small, do first).**
Add `pyproject.toml` (or at minimum the missing `requirements.txt`) with pinned deps; root `.gitignore`; fix the README (it currently documents the missing requirements file and a "backend at :8000" that the frontend never uses). Add `ruff` + `eslint`/`prettier` configs and a CI workflow running them.

**Phase 1 — Fix the outright bugs (small).**
Path traversal in `[filename].ts`; delete broken `search.ts`; stop mutating state in the `salaryStats` getter; extract the shared file-reading util with `runtimeConfig`-driven data dir; fix or delete the FastAPI `/jobs` CWD bug. These are independent of the rewrite and make the current app safe to run today.

**Phase 2 — Replace the scraping engine (the core work).**
Investigate options 1→3 above in order; implement the winner behind a thin `fetch.py` interface. Move salary/seniority/role/work-type classification into `classify.py` as pure, unit-tested functions (fix the salary-range parsing while at it). Use `logging`, narrow exceptions, and retries with backoff. Delete Selenium, `webdriver_manager`, and FastAPI.

**Phase 3 — Data layer (medium).**
SQLite schema (`jobs`, `job_skills`, `scrape_runs`), upsert keyed on offer URL, migration script for the four existing JSON files. Drop the precomputed `analysis` block — statistics are derived at read time.

**Phase 4 — Frontend cleanup (medium).**
Nitro routes query SQLite; store actions switch to `useFetch`/`$fetch`; complete the `Job` type; replace the file picker with a scrape-run/date picker; add a trends view (job count, median salary, top skills over time — the payoff of Phase 3). Upgrade Nuxt to the current major while dependencies are being touched.

**Phase 5 — Automation & verification (small).**
Nightly scrape workflow; CI gate (ruff, pytest for `classify.py` and `store.py`, `nuxt typecheck`, eslint); a smoke test that runs the scraper against a saved fixture of the API response so selector/endpoint drift is caught by CI instead of by a silent empty scrape.

## Suggested order of attack

Phases 0 and 1 are an afternoon and immediately make the project reproducible and safe. Phase 2 is the one that decides everything else — specifically the first hour of it: checking whether the official API or the internal JSON endpoint is usable. Everything downstream (3–5) is conventional work with no unknowns.
