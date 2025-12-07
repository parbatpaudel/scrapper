import inngest
from .inngest_client import inngest_client
from .web_scraper import SmartWebScraper
from .ai_parser import SemanticRAG

# Define the workflow steps
@inngest_client.create_function(
    fn_id="scrape-and-embed",
    trigger=inngest.TriggerEvent(event="app/scrape_url"),
)
async def process_scrape_workflow(ctx: inngest.Context, step: inngest.Step):
    """
    Full workflow: Scrape URL -> Process Content -> Embed into Vector DB
    """
    url = ctx.event.data.get("url")
    
    # Step 1: Scrape
    @step.run("scrape-content")
    async def scrape_url():
        scraper = SmartWebScraper()
        # Note: In a real async worker, we'd want this to be non-blocking or use async scraper
        # For now we wrap the sync call
        result = scraper.scrape_single_page(url)
        return {
            "url": url,
            "content_length": len(result.content) if result else 0,
            "content": result.content if result else "",
            "title": result.metadata.get("title", "") if result else ""
        }

    scrape_data = await scrape_url()
    
    if not scrape_data["content"]:
        return {"status": "failed", "reason": "No content scraped"}

    # Step 2: Embed / RAG Indexing
    @step.run("embed-content")
    async def embed_to_rag():
        rag = SemanticRAG()
        if not rag.available:
            return {"status": "skipped", "reason": "Semantic RAG not available"}
            
        rag.add(scrape_data["content"])
        return {
            "status": "indexed", 
            "chunks_processed": "dynamic", 
            "rag_type": "Semantic/Qdrant"
        }

    rag_info = await embed_to_rag()
    
    return {
        "status": "completed",
        "url": url,
        "metrics": {
            "scraped_chars": scrape_data["content_length"],
            "rag_status": rag_info
        }
    }
