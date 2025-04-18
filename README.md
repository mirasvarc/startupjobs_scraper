# StartupJobs Scraper

A web application that scrapes job listings from StartupJobs and presents them in a Nuxt.js frontend. The project consists of a Python-based scraper and a Nuxt.js frontend.

## Project Structure

```
.
├── src/            # Python scraper
├── frontend/       # Nuxt.js frontend application
└── files/         # Scraped data storage
```

## Prerequisites

- Python 3.8+
- Node.js 16+
- npm or yarn

## Run Scraper

1. Create a Python virtual environment:

```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

2. Install Python dependencies:

```bash
pip install -r requirements.txt
```

3. Run the scraper:

```bash
cd src
python StartupJobsScraper.py
```

4. Result will be exported to JSON file

The backend will be available at `http://localhost:8000`

## Frontend Setup

1. Navigate to the frontend directory:

```bash
cd frontend
```

2. Install dependencies:

```bash
npm install
```

3. Start the development server:

```bash
npm run dev
```

The frontend will be available at `http://localhost:3000`

The data are loaded from latest JSON file.

## Usage

1. First run the scraper
2. Start the frontend application
3. Use the web interface to:
   - View scraped job listings
   - Filter and search through jobs
   - View statistics
