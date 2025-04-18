from typing import Union
import json
import os
import glob
from datetime import datetime

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from StartupJobsScraper import StartupJobsScraper

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # TODO: replace with real domain
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
def read_root():
    return {"Hello": "World"}

@app.get("/scrape")
def scrape():
    print("Scraping jobs...")
    scraper = StartupJobsScraper()
    scraper.scrape_jobs()
    return {"message": "Scraping completed"}

@app.get("/jobs")
async def get_jobs():
    try:
        json_files = [f for f in os.listdir() if f.startswith('startup_jobs_') and f.endswith('.json')]
        
        if not json_files:
            raise HTTPException(
                status_code=404,
                detail="You need to scrape new jobs first"
            )
            
        latest_file = max(json_files)
        
        with open(latest_file, 'r', encoding='utf-8') as f:
            data = json.load(f)
            return data
            
    except HTTPException as he:
        raise he
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"An error occurred while fetching jobs data: {str(e)}"
        )
