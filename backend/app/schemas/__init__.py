"""
Pydantic schemas for API request/response models
"""

from pydantic import BaseModel, EmailStr, Field
from typing import Optional, List, Dict, Any
from datetime import datetime
from uuid import UUID
from app.models import UserType, JobType, ApplicationStatus, InterviewStatus, InterviewType

# User Schemas
class UserBase(BaseModel):
    email: EmailStr
    user_type: UserType

class UserCreate(UserBase):
    password: str = Field(..., min_length=8)

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class UserResponse(UserBase):
    id: UUID
    is_active: bool
    created_at: datetime
    
    class Config:
        from_attributes = True

# Candidate Schemas
class CandidateBase(BaseModel):
    first_name: str
    last_name: str
    phone: Optional[str] = None
    location: Optional[str] = None
    skills: Optional[List[str]] = None
    experience_years: int = 0
    preferences: Optional[Dict[str, Any]] = None

class CandidateCreate(CandidateBase):
    pass

class CandidateUpdate(BaseModel):
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    phone: Optional[str] = None
    location: Optional[str] = None
    skills: Optional[List[str]] = None
    experience_years: Optional[int] = None
    preferences: Optional[Dict[str, Any]] = None

class CandidateResponse(CandidateBase):
    id: UUID
    user_id: UUID
    resume_url: Optional[str] = None
    created_at: datetime
    updated_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True

# Employer Schemas
class EmployerBase(BaseModel):
    company_name: str
    company_size: Optional[str] = None
    industry: Optional[str] = None
    website: Optional[str] = None
    description: Optional[str] = None

class EmployerCreate(EmployerBase):
    pass

class EmployerUpdate(BaseModel):
    company_name: Optional[str] = None
    company_size: Optional[str] = None
    industry: Optional[str] = None
    website: Optional[str] = None
    description: Optional[str] = None

class EmployerResponse(EmployerBase):
    id: UUID
    user_id: UUID
    created_at: datetime
    updated_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True

# Job Schemas
class JobBase(BaseModel):
    title: str
    description: str
    requirements: Optional[List[str]] = None
    location: Optional[str] = None
    salary_range: Optional[Dict[str, Any]] = None
    job_type: JobType
    match_score_threshold: float = 0.7

class JobCreate(JobBase):
    pass

class JobUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    requirements: Optional[List[str]] = None
    location: Optional[str] = None
    salary_range: Optional[Dict[str, Any]] = None
    job_type: Optional[JobType] = None
    status: Optional[str] = None
    match_score_threshold: Optional[float] = None

class JobResponse(JobBase):
    id: UUID
    employer_id: UUID
    status: str
    created_at: datetime
    updated_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True

# Application Schemas
class ApplicationBase(BaseModel):
    candidate_id: UUID
    job_id: UUID
    cover_letter: Optional[str] = None

class ApplicationCreate(ApplicationBase):
    pass

class ApplicationUpdate(BaseModel):
    status: Optional[ApplicationStatus] = None
    notes: Optional[str] = None

class ApplicationResponse(ApplicationBase):
    id: UUID
    status: ApplicationStatus
    match_score: Optional[float] = None
    notes: Optional[str] = None
    applied_at: datetime
    updated_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True

# Interview Schemas
class InterviewBase(BaseModel):
    application_id: UUID
    scheduled_at: datetime
    duration: int = 60
    type: InterviewType
    meeting_link: Optional[str] = None
    notes: Optional[str] = None

class InterviewCreate(InterviewBase):
    pass

class InterviewUpdate(BaseModel):
    scheduled_at: Optional[datetime] = None
    duration: Optional[int] = None
    type: Optional[InterviewType] = None
    status: Optional[InterviewStatus] = None
    meeting_link: Optional[str] = None
    notes: Optional[str] = None
    feedback: Optional[str] = None

class InterviewResponse(InterviewBase):
    id: UUID
    status: InterviewStatus
    feedback: Optional[str] = None
    created_at: datetime
    updated_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True

# Matching Schemas
class MatchScoreRequest(BaseModel):
    candidate_id: UUID
    job_id: UUID

class MatchScoreResponse(BaseModel):
    candidate_id: UUID
    job_id: UUID
    match_score: float
    explanation: str
    skill_matches: List[str]
    skill_gaps: List[str]

class RecommendationRequest(BaseModel):
    user_id: UUID
    user_type: UserType
    limit: int = 10

class RecommendationResponse(BaseModel):
    recommendations: List[Dict[str, Any]]
    total_count: int

# Resume Schemas
class ResumeUpload(BaseModel):
    candidate_id: UUID
    resume_text: Optional[str] = None

class ResumeAnalysis(BaseModel):
    skills: List[str]
    experience_years: int
    education: List[str]
    ats_score: float
    suggestions: List[str]

# Token Schemas
class Token(BaseModel):
    access_token: str
    token_type: str

class TokenData(BaseModel):
    email: Optional[str] = None
