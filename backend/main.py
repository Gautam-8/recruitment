"""
TalentFlow AI Platform - FastAPI Backend
Main application entry point
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.trustedhost import TrustedHostMiddleware
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Import routers
from app.api import auth, candidates, jobs, applications, matching, interviews, resume_ai, matching_ai, scheduling_ai

# Create FastAPI app
app = FastAPI(
    title="TalentFlow AI Platform",
    description="AI-Native Autonomous Recruitment & Talent Matching Platform",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=os.getenv("CORS_ORIGINS", "http://localhost:3000").split(","),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Trusted host middleware
app.add_middleware(
    TrustedHostMiddleware,
    allowed_hosts=["localhost", "127.0.0.1", "*.localhost"]
)

# Include routers
app.include_router(auth.router, prefix="/api/auth", tags=["Authentication"])
app.include_router(candidates.router, prefix="/api/candidates", tags=["Candidates"])
app.include_router(jobs.router, prefix="/api/jobs", tags=["Jobs"])
app.include_router(applications.router, prefix="/api/applications", tags=["Applications"])
app.include_router(matching.router, prefix="/api/matching", tags=["Matching"])
app.include_router(interviews.router, prefix="/api/interviews", tags=["Interviews"])

# AI-powered endpoints
app.include_router(resume_ai.router, prefix="/api/ai/resume", tags=["AI Resume Analysis"])
app.include_router(matching_ai.router, prefix="/api/ai/matching", tags=["AI Matching Engine"])
app.include_router(scheduling_ai.router, prefix="/api/ai/scheduling", tags=["AI Autonomous Scheduling"])

@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "TalentFlow AI Platform API",
        "version": "1.0.0",
        "docs": "/docs"
    }

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "service": "TalentFlow API"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
