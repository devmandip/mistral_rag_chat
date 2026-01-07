#!/usr/bin/env python3
"""
Run the Mistral RAG Chat API server
"""
import uvicorn
from app.config import settings
from app.core.logging import logger


if __name__ == "__main__":
    logger.info("Starting Mistral RAG Chat API server...")

    uvicorn.run(
        "app.main:app",
        host=settings.api_host,
        port=settings.api_port,
        reload=True,  # Set to False in production
        log_level=settings.log_level.lower()
    )
