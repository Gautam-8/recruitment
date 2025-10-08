"""
Autonomous Interview Scheduling API endpoints
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List, Optional
import uuid
from datetime import datetime, timedelta
from pydantic import BaseModel

from app.core.database import get_db
from app.models import User, Interview, Application, Candidate, Job
from app.api.auth import get_current_user
from app.services.autonomous_scheduling_service import (
    AutonomousSchedulingService, 
    SchedulingRequest, 
    MeetingType
)

router = APIRouter()

# Initialize scheduling service
scheduling_service = AutonomousSchedulingService()

# Pydantic models for request/response
class SchedulingRequestModel(BaseModel):
    candidate_id: str
    employer_id: str
    job_id: str
    application_id: str
    preferred_dates: List[str]  # ISO format dates
    duration_minutes: int = 60
    meeting_type: str = "video"
    timezone: str = "UTC"
    constraints: Optional[dict] = None

class RescheduleRequestModel(BaseModel):
    interview_id: str
    new_time: str  # ISO format datetime
    reason: Optional[str] = None

class CancelRequestModel(BaseModel):
    interview_id: str
    reason: str

@router.post("/schedule")
async def schedule_interview(
    request: SchedulingRequestModel,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Autonomously schedule an interview using AI"""
    
    # Check authorization
    if current_user.user_type not in ["employer", "admin"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only employers and admins can schedule interviews"
        )
    
    try:
        # Validate application exists
        application = db.query(Application).filter(
            Application.id == request.application_id
        ).first()
        if not application:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Application not found"
            )
        
        # Parse preferred dates
        preferred_dates = []
        for date_str in request.preferred_dates:
            try:
                preferred_dates.append(datetime.fromisoformat(date_str))
            except ValueError:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"Invalid date format: {date_str}"
                )
        
        # Create scheduling request
        scheduling_request = SchedulingRequest(
            candidate_id=request.candidate_id,
            employer_id=request.employer_id,
            job_id=request.job_id,
            application_id=request.application_id,
            preferred_dates=preferred_dates,
            duration_minutes=request.duration_minutes,
            meeting_type=MeetingType(request.meeting_type),
            timezone=request.timezone,
            constraints=request.constraints or {}
        )
        
        # Schedule the interview
        result = await scheduling_service.schedule_interview(scheduling_request)
        
        if result["success"]:
            # Create interview record in database
            interview = Interview(
                application_id=request.application_id,
                scheduled_at=datetime.fromisoformat(result["scheduled_time"]),
                duration=request.duration_minutes,
                type=request.meeting_type,
                status="scheduled",
                meeting_link=result.get("meeting_link"),
                notes=f"Automatically scheduled by AI"
            )
            db.add(interview)
            db.commit()
            db.refresh(interview)
            
            result["interview_id"] = str(interview.id)
        
        return result
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Scheduling failed: {str(e)}"
        )

@router.post("/reschedule")
async def reschedule_interview(
    request: RescheduleRequestModel,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Reschedule an existing interview"""
    
    # Get interview
    interview = db.query(Interview).filter(
        Interview.id == request.interview_id
    ).first()
    if not interview:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Interview not found"
        )
    
    # Check authorization
    application = db.query(Application).filter(
        Application.id == interview.application_id
    ).first()
    candidate = db.query(Candidate).filter(
        Candidate.id == application.candidate_id
    ).first()
    
    if (candidate.user_id != current_user.id and 
        current_user.user_type not in ["employer", "admin"]):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to reschedule this interview"
        )
    
    try:
        # Parse new time
        new_time = datetime.fromisoformat(request.new_time)
        
        # Reschedule using AI service
        result = await scheduling_service.reschedule_interview(
            request.interview_id, new_time
        )
        
        if result["success"]:
            # Update interview record
            interview.scheduled_at = new_time
            interview.status = "scheduled"
            if request.reason:
                interview.notes = f"Rescheduled: {request.reason}"
            db.commit()
        
        return result
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Rescheduling failed: {str(e)}"
        )

@router.post("/cancel")
async def cancel_interview(
    request: CancelRequestModel,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Cancel an interview with AI-powered conflict resolution"""
    
    # Get interview
    interview = db.query(Interview).filter(
        Interview.id == request.interview_id
    ).first()
    if not interview:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Interview not found"
        )
    
    # Check authorization
    application = db.query(Application).filter(
        Application.id == interview.application_id
    ).first()
    candidate = db.query(Candidate).filter(
        Candidate.id == application.candidate_id
    ).first()
    
    if (candidate.user_id != current_user.id and 
        current_user.user_type not in ["employer", "admin"]):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to cancel this interview"
        )
    
    try:
        # Cancel using AI service
        result = await scheduling_service.cancel_interview(
            request.interview_id, request.reason
        )
        
        if result["success"]:
            # Update interview record
            interview.status = "cancelled"
            interview.notes = f"Cancelled: {request.reason}"
            db.commit()
        
        return result
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Cancellation failed: {str(e)}"
        )

@router.get("/availability/{user_id}")
async def get_user_availability(
    user_id: str,
    start_date: str,
    end_date: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get user's calendar availability"""
    
    # Check authorization
    if current_user.id != user_id and current_user.user_type not in ["admin"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to view this user's availability"
        )
    
    try:
        start_dt = datetime.fromisoformat(start_date)
        end_dt = datetime.fromisoformat(end_date)
        
        # Get availability using scheduling service
        availability = await scheduling_service._get_user_availability(
            user_id, [start_dt, end_dt]
        )
        
        return {
            "user_id": user_id,
            "start_date": start_date,
            "end_date": end_date,
            "availability": [
                {
                    "start_time": slot.start_time.isoformat(),
                    "end_time": slot.end_time.isoformat(),
                    "available": slot.available,
                    "meeting_type": slot.meeting_type.value if slot.meeting_type else None
                }
                for slot in availability
            ]
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get availability: {str(e)}"
        )

@router.get("/suggestions")
async def get_scheduling_suggestions(
    candidate_id: str,
    employer_id: str,
    duration_minutes: int = 60,
    meeting_type: str = "video",
    days_ahead: int = 7,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get AI-powered scheduling suggestions"""
    
    # Check authorization
    if current_user.user_type not in ["candidate", "employer", "admin"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to view scheduling suggestions"
        )
    
    try:
        # Generate preferred dates (next 7 days)
        start_date = datetime.now()
        end_date = start_date + timedelta(days=days_ahead)
        preferred_dates = [start_date + timedelta(days=i) for i in range(days_ahead)]
        
        # Create mock scheduling request for suggestions
        request = SchedulingRequest(
            candidate_id=candidate_id,
            employer_id=employer_id,
            job_id="mock-job",
            application_id="mock-application",
            preferred_dates=preferred_dates,
            duration_minutes=duration_minutes,
            meeting_type=MeetingType(meeting_type),
            timezone="UTC"
        )
        
        # Get suggestions
        suggestions = await scheduling_service._generate_scheduling_suggestions(request)
        
        return {
            "suggestions": suggestions,
            "parameters": {
                "candidate_id": candidate_id,
                "employer_id": employer_id,
                "duration_minutes": duration_minutes,
                "meeting_type": meeting_type,
                "days_ahead": days_ahead
            }
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to generate suggestions: {str(e)}"
        )

@router.get("/conflicts/{interview_id}")
async def check_scheduling_conflicts(
    interview_id: str,
    new_time: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Check for scheduling conflicts when rescheduling"""
    
    # Get interview
    interview = db.query(Interview).filter(
        Interview.id == interview_id
    ).first()
    if not interview:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Interview not found"
        )
    
    try:
        new_dt = datetime.fromisoformat(new_time)
        
        # Check for conflicts (simplified logic)
        conflicts = []
        
        # Check if new time is in the past
        if new_dt < datetime.now():
            conflicts.append("Selected time is in the past")
        
        # Check if new time is outside business hours
        if new_dt.hour < 9 or new_dt.hour > 17:
            conflicts.append("Selected time is outside business hours")
        
        # Check if new time is on weekend
        if new_dt.weekday() >= 5:
            conflicts.append("Selected time is on weekend")
        
        return {
            "interview_id": interview_id,
            "new_time": new_time,
            "has_conflicts": len(conflicts) > 0,
            "conflicts": conflicts,
            "recommendation": "Time slot is suitable" if not conflicts else "Consider selecting a different time"
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to check conflicts: {str(e)}"
        )
