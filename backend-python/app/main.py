import os
from dotenv import load_dotenv

load_dotenv()

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from slowapi import _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded

from app.rate_limiter import limiter
from app.routes.chat_route import router as chat_router
from app.routes.monitoring_route import router as monitoring_router
from app.routes.onboarding_route import router as onboarding_router
from app.scheduler import start_background_crawl
from app.database import initialize_database

app = FastAPI(title="Dental Chatbot Backend")


@app.on_event("startup")
async def on_startup():
    initialize_database()
    start_background_crawl()

# Configure CORS for cross-origin access
# Support multiple origins for production deployment
allowed_origins_str = os.getenv("ALLOWED_ORIGIN", "*")
allowed_origins = [origin.strip() for origin in allowed_origins_str.split(",") if origin.strip()]

# If "*" is in the list, use it as the only origin (wildcard)
if "*" in allowed_origins:
    allowed_origins = ["*"]

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
    allow_headers=["*"],
    expose_headers=["*"],
)

# Basic abuse protection: limit each IP to 30 messages per 10 minutes
# (limit applied per-endpoint via @limiter.limit in chat_route.py).
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)


@app.get("/health")
async def health():
    return {"status": "ok"}


app.include_router(chat_router, prefix="/api")
app.include_router(onboarding_router, prefix="/api")
app.include_router(monitoring_router, prefix="/api")


if __name__ == "__main__":
    import uvicorn

    port = int(os.getenv("PORT", 3001))
    uvicorn.run("app.main:app", host="0.0.0.0", port=port, reload=True)
