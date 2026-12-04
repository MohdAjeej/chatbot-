import os
from dotenv import load_dotenv

load_dotenv()

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from slowapi import _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded

from app.rate_limiter import limiter
from app.routes.chat_route import router as chat_router
from app.routes.monitoring_route import router as monitoring_router  # ⭐ NEW
from app.scheduler import start_background_crawl

app = FastAPI(title="Dental Chatbot Backend")


@app.on_event("startup")
async def on_startup():
    start_background_crawl()
    # Initialize database
    from app.database import init_db
    init_db()

# Only allow requests from your WordPress site's domain.
allowed_origin = os.getenv("ALLOWED_ORIGIN", "*")
app.add_middleware(
    CORSMiddleware,
    allow_origins=[allowed_origin],
    allow_methods=["POST", "GET"],
    allow_headers=["*"],
)

# Basic abuse protection: limit each IP to 30 messages per 10 minutes
# (limit applied per-endpoint via @limiter.limit in chat_route.py).
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)


@app.get("/health")
async def health():
    return {"status": "ok"}


app.include_router(chat_router, prefix="/api")
app.include_router(monitoring_router, prefix="/api")  # ⭐ NEW: Monitoring routes


if __name__ == "__main__":
    import uvicorn

    port = int(os.getenv("PORT", 3001))
    uvicorn.run("app.main:app", host="0.0.0.0", port=port, reload=True)
