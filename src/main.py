import json
import os

from fastapi import BackgroundTasks, FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from StartupJobsScraper import StartupJobsScraper

FILES_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "files")

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def run_scrape():
    scraper = StartupJobsScraper()
    scraper.scrape_jobs()


@app.get("/")
def read_root():
    return {"Hello": "World"}


@app.post("/scrape")
def scrape(background_tasks: BackgroundTasks):
    background_tasks.add_task(run_scrape)
    return {"message": "Scraping started in the background"}


@app.get("/jobs")
def get_jobs():
    try:
        json_files = [
            f for f in os.listdir(FILES_DIR)
            if f.startswith("startup_jobs_") and f.endswith(".json")
        ]
    except FileNotFoundError:
        json_files = []

    if not json_files:
        raise HTTPException(status_code=404, detail="You need to scrape new jobs first")

    latest_file = max(json_files)

    try:
        with open(os.path.join(FILES_DIR, latest_file), encoding="utf-8") as f:
            return json.load(f)
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"An error occurred while fetching jobs data: {e}",
        ) from e
