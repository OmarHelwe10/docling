"""FastAPI application entry point."""

from contextlib import asynccontextmanager
from collections.abc import AsyncGenerator

from fastapi import FastAPI

from server.routers import documents, health


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    """Application lifespan — startup and shutdown hooks."""
    # Warm up: importing docling models can be slow on first call.
    # Keeping this minimal; heavy model loading happens lazily inside the service.
    yield


app = FastAPI(
    title="Docling Server",
    description="API server for document parsing and OCR using Docling.",
    version="0.1.0",
    lifespan=lifespan,
)

app.include_router(health.router)
app.include_router(documents.router)
