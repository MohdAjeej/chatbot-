import os
import asyncio
import logging
from app.ingestion.site_crawl import main as run_auto_crawl
from app.retrieval.search import reload as reload_knowledge_base

logger = logging.getLogger("scheduler")

CRAWL_INTERVAL_HOURS = float(os.getenv("AUTO_CRAWL_INTERVAL_HOURS", "24"))


async def _crawl_loop():
    while True:
        try:
            logger.info("Running scheduled auto-crawl...")
            run_auto_crawl()
            reload_knowledge_base()
            logger.info("Auto-crawl complete, knowledge base reloaded.")
        except Exception as exc:
            # Never let a crawl failure crash the server — just log and retry next cycle.
            logger.error(f"Auto-crawl failed: {exc}")

        await asyncio.sleep(CRAWL_INTERVAL_HOURS * 3600)


def start_background_crawl():
    """Kicks off the recurring auto-crawl as a background asyncio task.
    Call this once at server startup (see app/main.py)."""
    if not (os.getenv("SITE_URLS") or os.getenv("WP_SITE_URLS")):
        logger.info("SITE_URLS not set — skipping auto-crawl scheduler.")
        return
    asyncio.create_task(_crawl_loop())
