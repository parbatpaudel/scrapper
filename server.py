import uvicorn
from fastapi import FastAPI
from inngest.fast_api import serve

from scraper.inngest_client import inngest_client
from scraper.inngest_functions import process_scrape_workflow

app = FastAPI(title="Web Scraper RAG Backend")

# Serve Inngest functions
serve(
    app,
    client=inngest_client,
    functions=[process_scrape_workflow],
)

if __name__ == "__main__":
    uvicorn.run("server:app", host="0.0.0.0", port=8000, reload=True)
