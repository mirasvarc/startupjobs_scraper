# StartupJobs Scraper

A web application that scrapes job listings from [startupjobs.cz](https://www.startupjobs.cz) and presents them in a Nuxt.js frontend. The project consists of a Python-based scraper and a Nuxt.js frontend that reads the scraped JSON files directly.

See [PLAN.md](PLAN.md) for the modernization roadmap.

## Project Structure

```
.
├── src/            # Python scraper (+ optional FastAPI wrapper)
├── frontend/       # Nuxt.js frontend application
└── files/          # Scraped data storage (startup_jobs_<timestamp>.json)
```

## Prerequisites

- Python 3.8+
- Node.js 18+
- Chrome/Chromium (the scraper drives a headless browser)

## Run the scraper

1. Create a Python virtual environment and install dependencies:

```bash
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

2. Run the scraper:

```bash
cd src
python StartupJobsScraper.py
```

The results are written to `files/startup_jobs_<timestamp>.json`.

### Optional: FastAPI wrapper

The scraper can also be triggered over HTTP (the frontend does **not** use this — it reads the JSON files directly):

```bash
cd src
uvicorn main:app --reload
```

- `POST /scrape` — starts a scrape in the background
- `GET /jobs` — returns the latest scraped data

## Frontend

```bash
cd frontend
npm install
npm run dev
```

The frontend is available at `http://localhost:3000` and loads data from the newest JSON file in `files/`. The data directory can be overridden with the `NUXT_DATA_DIR` environment variable.

## Usage

1. Run the scraper at least once
2. Start the frontend application
3. Use the web interface to:
   - View scraped job listings
   - Filter and search through jobs
   - View statistics, skills, and salary breakdowns

## Development

- Python linting: `ruff check src/` (configured in `pyproject.toml`)
- CI runs ruff and a frontend build on every push/PR (`.github/workflows/ci.yml`)
