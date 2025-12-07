import os
import inngest

# Initialize Inngest client
inngest_client = inngest.Inngest(
    app_id="web-scraper-rag",
    is_production=False,
)
