"""
Matching API endpoints
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
import uuid

from app.core.database import get_db
from app.models import User, Candidate, Job
from app.schemas import MatchScoreRequest, MatchScoreResponse, RecommendationRequest, RecommendationResponse
from app.api.auth import get_current_user

router = APIRouter()

@router.post("/score", response_model=MatchScoreResponse)
async def calculate_match_score(
    request: MatchScoreRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Calculate match score between candidate and job"""
    candidate = db.query(Candidate).filter(Candidate.id == request.candidate_id).first()
    job = db.query(Job).filter(Job.id == request.job_id).first()
    
    if not candidate:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Candidate not found"
        )
    
    if not job:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Job not found"
        )
    
    # TODO: Implement AI-powered matching algorithm using LangChain + Gemini
    # For now, return mock match score
    match_score = 0.85
    
    response = MatchScoreResponse(
        candidate_id=request.candidate_id,
        job_id=request.job_id,
        match_score=match_score,
        explanation="High match due to relevant skills and experience alignment",
        skill_matches=["Python", "FastAPI", "PostgreSQL"],
        skill_gaps=["AWS", "Docker"]
    )
    
    return response

@router.get("/recommendations", response_model=RecommendationResponse)
async def get_recommendations(
    user_id: uuid.UUID,
    user_type: str,
    limit: int = 10,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get personalized recommendations for user"""
    if current_user.id != user_id and current_user.user_type != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to get recommendations for this user"
        )
    
    if user_type == "candidate":
        # Get job recommendations for candidate
        candidate = db.query(Candidate).filter(Candidate.user_id == user_id).first()
        if not candidate:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Candidate not found"
            )
        
        # TODO: Implement AI-powered job recommendations
        # For now, return mock recommendations
        recommendations = [
            {
                "id": str(uuid.uuid4()),
                "type": "job",
                "title": "Senior Python Developer",
                "company": "Tech Corp",
                "match_score": 0.92,
                "reason": "Strong skill alignment with your Python and FastAPI experience"
            },
            {
                "id": str(uuid.uuid4()),
                "type": "job",
                "title": "Full Stack Developer",
                "company": "StartupXYZ",
                "match_score": 0.87,
                "reason": "Good match for your full-stack development skills"
            }
        ]
        
    elif user_type == "employer":
        # Get candidate recommendations for employer
        # TODO: Implement AI-powered candidate recommendations
        recommendations = [
            {
                "id": str(uuid.uuid4()),
                "type": "candidate",
                "name": "John Doe",
                "title": "Senior Python Developer",
                "match_score": 0.89,
                "reason": "Excellent Python skills and relevant experience"
            },
            {
                "id": str(uuid.uuid4()),
                "type": "candidate",
                "name": "Jane Smith",
                "title": "Full Stack Developer",
                "match_score": 0.84,
                "reason": "Strong full-stack development background"
            }
        ]
    
    else:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid user type"
        )
    
    return RecommendationResponse(
        recommendations=recommendations[:limit],
        total_count=len(recommendations)
    )

@router.post("/batch")
async def batch_matching(
    candidate_ids: List[uuid.UUID],
    job_ids: List[uuid.UUID],
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Perform batch matching between multiple candidates and jobs"""
    if current_user.user_type not in ["employer", "admin"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only employers and admins can perform batch matching"
        )
    
    # TODO: Implement batch matching algorithm
    # For now, return mock results
    results = []
    for candidate_id in candidate_ids:
        for job_id in job_ids:
            results.append({
                "candidate_id": str(candidate_id),
                "job_id": str(job_id),
                "match_score": 0.75,
                "status": "matched"
            })
    
    return {
        "results": results,
        "total_matches": len(results),
        "processing_time": "0.5s"
    }
