"""
InterviewAI FastAPI Main Application
Main entry point for the AI interview preparation system backend.
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import uvicorn
import logging

from config.settings import settings
from utils.logger import setup_logger

# Import API routes
from api.interview import router as interview_router

# Setup logging
logger = setup_logger("main")

# Create FastAPI application
app = FastAPI(
    title="InterviewAI API",
    description="AI-powered interview preparation system backend",
    version="1.0.0",
    debug=settings.debug
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins.split(","),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include API routes
app.include_router(interview_router)

@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "InterviewAI API",
        "version": "1.0.0",
        "status": "running",
        "docs": "/docs",
        "endpoints": {
            "interview": "/api/interview",
            "health": "/health"
        }
    }

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "service": "InterviewAI Backend",
        "version": "1.0.0"
    }

@app.get("/config")
async def get_config():
    """Get current configuration (for debugging)"""
    return {
        "debug": settings.debug,
        "log_level": settings.log_level,
        "model_type": settings.metagpt_model_type,
        "model_name": settings.metagpt_model_name
    }

if __name__ == "__main__":
    logger.info(f"Starting InterviewAI Backend on {settings.api_host}:{settings.api_port}")
    uvicorn.run(
        "main:app",
        host=settings.api_host,
        port=settings.api_port,
        reload=settings.debug,
        log_level=settings.log_level.lower()
    )