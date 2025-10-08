"""
Interview API endpoints
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
import uuid
from datetime import datetime

from app.core.database import get_db
from app.models import User, Interview, Application, Candidate
from app.schemas import InterviewCreate, InterviewUpdate, InterviewResponse
from app.api.auth import get_current_user

router = APIRouter()

@router.post("/", response_model=InterviewResponse)
async def schedule_interview(
    interview: InterviewCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Schedule a new interview"""
    if current_user.user_type not in ["employer", "admin"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only employers and admins can schedule interviews"
        )
    
    # Check if application exists
    application = db.query(Application).filter(Application.id == interview.application_id).first()
    if not application:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Application not found"
        )
    
    # TODO: Implement calendar integration and conflict checking
    # For now, create interview directly
    
    db_interview = Interview(
        **interview.dict()
    )
    db.add(db_interview)
    db.commit()
    db.refresh(db_interview)
    
    return db_interview

@router.get("/", response_model=List[InterviewResponse])
async def get_interviews(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get interviews for current user"""
    if current_user.user_type == "candidate":
        # Get candidate's interviews
        candidate = db.query(Candidate).filter(Candidate.user_id == current_user.id).first()
        if not candidate:
            return []
        
        interviews = db.query(Interview).join(Application).filter(
            Application.candidate_id == candidate.id
        ).offset(skip).limit(limit).all()
        
    elif current_user.user_type == "employer":
        # Get interviews for employer's applications
        # TODO: Implement employer interview filtering
        interviews = db.query(Interview).offset(skip).limit(limit).all()
        
    else:
        # Admin can see all interviews
        interviews = db.query(Interview).offset(skip).limit(limit).all()
    
    return interviews

@router.get("/{interview_id}", response_model=InterviewResponse)
async def get_interview(
    interview_id: uuid.UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get a specific interview"""
    interview = db.query(Interview).filter(Interview.id == interview_id).first()
    if not interview:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Interview not found"
        )
    
    # Check authorization
    application = db.query(Application).filter(Application.id == interview.application_id).first()
    candidate = db.query(Candidate).filter(Candidate.id == application.candidate_id).first()
    
    if candidate.user_id != current_user.id and current_user.user_type not in ["employer", "admin"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to view this interview"
        )
    
    return interview

@router.put("/{interview_id}", response_model=InterviewResponse)
async def update_interview(
    interview_id: uuid.UUID,
    interview_update: InterviewUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Update interview details"""
    interview = db.query(Interview).filter(Interview.id == interview_id).first()
    if not interview:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Interview not found"
        )
    
    # Check authorization
    application = db.query(Application).filter(Application.id == interview.application_id).first()
    candidate = db.query(Candidate).filter(Candidate.id == application.candidate_id).first()
    
    if candidate.user_id != current_user.id and current_user.user_type not in ["employer", "admin"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to update this interview"
        )
    
    # Update fields
    update_data = interview_update.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(interview, field, value)
    
    db.commit()
    db.refresh(interview)
    
    return interview

@router.delete("/{interview_id}")
async def cancel_interview(
    interview_id: uuid.UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Cancel an interview"""
    interview = db.query(Interview).filter(Interview.id == interview_id).first()
    if not interview:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Interview not found"
        )
    
    # Check authorization
    application = db.query(Application).filter(Application.id == interview.application_id).first()
    candidate = db.query(Candidate).filter(Candidate.id == application.candidate_id).first()
    
    if candidate.user_id != current_user.id and current_user.user_type not in ["employer", "admin"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to cancel this interview"
        )
    
    interview.status = "cancelled"
    db.commit()
    
    return {"message": "Interview cancelled successfully"}
