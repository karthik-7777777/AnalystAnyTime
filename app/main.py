import asyncio
import logging
from contextlib import asynccontextmanager, suppress
from fastapi.middleware.cors import CORSMiddleware

from fastapi import FastAPI

from app.api.uploads import router as upload_router
from app.api.cleaning import router as cleaning_router
from app.api.clean_preview import router as preview_router
from app.api.analysis import router as analysis_router
from app.api.sessions import router as sessions_router

from app.services.session_store import cleanup_expired_sessions


logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


async def periodic_session_cleanup():
    """Check for expired sessions every five minutes."""
    while True:
        try:
            await asyncio.to_thread(cleanup_expired_sessions)
            logger.info("Expired session cleanup completed.")
        except Exception:
            logger.exception("Session cleanup failed.")

        await asyncio.sleep(300)


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Start the cleanup task when the application starts.
    cleanup_task = asyncio.create_task(periodic_session_cleanup())

    yield

    # Stop the task when the application shuts down.
    cleanup_task.cancel()

    with suppress(asyncio.CancelledError):
        await cleanup_task


app = FastAPI(
    title="AnalystAnyTime",
    description="AI-powered data analysis assistant",
    version="0.1.0",
    lifespan=lifespan,
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:8080",
        "http://127.0.0.1:8080",
        "https://analyst-any-time.vercel.app",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
def home():
    return {"message": "Welcome to AnalystAnyTime!"}


@app.get("/health")
def health_check():
    return {"status": "healthy"}


app.include_router(upload_router)
app.include_router(cleaning_router)
app.include_router(preview_router)
app.include_router(analysis_router)
app.include_router(sessions_router)