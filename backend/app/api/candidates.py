"""
Candidate API endpoints
"""

from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File
from sqlalchemy.orm import Session
from typing import List, Optional
import uuid

from app.core.database import get_db
from app.models import User, Candidate
from app.schemas import CandidateCreate, CandidateUpdate, CandidateResponse, ResumeUpload, ResumeAnalysis
from app.api.auth import get_current_user

router = APIRouter()

@router.post("/", response_model=CandidateResponse)
async def create_candidate(
    candidate: CandidateCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Create a new candidate profile"""
    if current_user.user_type != "candidate":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only candidates can create candidate profiles"
        )
    
    # Check if candidate profile already exists
    existing_candidate = db.query(Candidate).filter(Candidate.user_id == current_user.id).first()
    if existing_candidate:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Candidate profile already exists"
        )
    
    db_candidate = Candidate(
        user_id=current_user.id,
        **candidate.dict()
    )
    db.add(db_candidate)
    db.commit()
    db.refresh(db_candidate)
    
    return db_candidate

@router.get("/", response_model=List[CandidateResponse])
async def get_candidates(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get list of candidates"""
    candidates = db.query(Candidate).offset(skip).limit(limit).all()
    return candidates

@router.get("/{candidate_id}", response_model=CandidateResponse)
async def get_candidate(
    candidate_id: uuid.UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get a specific candidate by ID"""
    candidate = db.query(Candidate).filter(Candidate.id == candidate_id).first()
    if not candidate:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Candidate not found"
        )
    return candidate

@router.put("/{candidate_id}", response_model=CandidateResponse)
async def update_candidate(
    candidate_id: uuid.UUID,
    candidate_update: CandidateUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Update candidate profile"""
    candidate = db.query(Candidate).filter(Candidate.id == candidate_id).first()
    if not candidate:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Candidate not found"
        )
    
    # Check if user owns this candidate profile
    if candidate.user_id != current_user.id and current_user.user_type != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to update this candidate profile"
        )
    
    # Update fields
    update_data = candidate_update.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(candidate, field, value)
    
    db.commit()
    db.refresh(candidate)
    
    return candidate

@router.post("/{candidate_id}/resume", response_model=ResumeAnalysis)
async def upload_resume(
    candidate_id: uuid.UUID,
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Upload and analyze resume"""
    candidate = db.query(Candidate).filter(Candidate.id == candidate_id).first()
    if not candidate:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Candidate not found"
        )
    
    # Check authorization
    if candidate.user_id != current_user.id and current_user.user_type != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to upload resume for this candidate"
        )
    
    # TODO: Implement resume parsing and analysis
    # For now, return mock analysis
    analysis = ResumeAnalysis(
        skills=["Python", "FastAPI", "PostgreSQL", "React"],
        experience_years=3,
        education=["Bachelor's in Computer Science"],
        ats_score=0.85,
        suggestions=[
            "Add more specific technical skills",
            "Include quantifiable achievements",
            "Optimize keywords for ATS systems"
        ]
    )
    
    # Update candidate with resume URL (mock for now)
    candidate.resume_url = f"https://cloudinary.com/resumes/{candidate_id}.pdf"
    candidate.resume_text = "Mock resume text content"
    db.commit()
    
    return analysis

@router.get("/{candidate_id}/matches")
async def get_candidate_matches(
    candidate_id: uuid.UUID,
    skip: int = 0,
    limit: int = 10,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get job matches for a candidate"""
    candidate = db.query(Candidate).filter(Candidate.id == candidate_id).first()
    if not candidate:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Candidate not found"
        )
    
    # TODO: Implement matching algorithm
    # For now, return mock matches
    matches = [
        {
            "job_id": str(uuid.uuid4()),
            "title": "Senior Python Developer",
            "company": "Tech Corp",
            "match_score": 0.92,
            "location": "San Francisco, CA",
            "salary_range": {"min": 120000, "max": 150000}
        },
        {
            "job_id": str(uuid.uuid4()),
            "title": "Full Stack Developer",
            "company": "StartupXYZ",
            "match_score": 0.87,
            "location": "Remote",
            "salary_range": {"min": 100000, "max": 130000}
        }
    ]
    
    return {"matches": matches, "total_count": len(matches)}
