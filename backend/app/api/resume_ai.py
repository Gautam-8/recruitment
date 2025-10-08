"""
AI-powered resume analysis and optimization endpoints
"""

from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File
from sqlalchemy.orm import Session
from typing import List, Optional
import uuid
import tempfile
import os

from app.core.database import get_db
from app.models import User, Candidate, Job
from app.schemas import ResumeAnalysis, CandidateResponse
from app.api.auth import get_current_user
from app.services.ai_resume_service import AIResumeService

router = APIRouter()

# Initialize AI service
ai_resume_service = AIResumeService()

@router.post("/analyze", response_model=ResumeAnalysis)
async def analyze_resume(
    candidate_id: uuid.UUID,
    job_id: Optional[uuid.UUID] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Analyze resume and provide AI-powered insights"""
    
    # Get candidate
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
            detail="Not authorized to analyze this resume"
        )
    
    if not candidate.resume_text:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No resume text available for analysis"
        )
    
    # Get job description if provided
    job_description = None
    if job_id:
        job = db.query(Job).filter(Job.id == job_id).first()
        if job:
            job_description = job.description
    
    # Analyze resume using AI
    try:
        analysis = ai_resume_service.analyze_resume(
            resume_text=candidate.resume_text,
            job_description=job_description
        )
        
        return ResumeAnalysis(
            skills=analysis["skills"],
            experience_years=analysis["experience_years"],
            education=analysis["education"],
            ats_score=analysis["ats_score"],
            suggestions=analysis["suggestions"]
        )
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"AI analysis failed: {str(e)}"
        )

@router.post("/upload-and-analyze", response_model=ResumeAnalysis)
async def upload_and_analyze_resume(
    candidate_id: uuid.UUID,
    file: UploadFile = File(...),
    job_id: Optional[uuid.UUID] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Upload resume file and perform AI analysis"""
    
    # Get candidate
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
    
    # Validate file type
    if not file.filename.lower().endswith(('.pdf', '.docx', '.doc', '.txt')):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Only PDF, DOCX, DOC, and TXT files are supported"
        )
    
    try:
        # Read file content
        content = await file.read()
        
        # For now, we'll use a simple text extraction
        # In production, you'd use libraries like PyPDF2, python-docx, etc.
        if file.filename.lower().endswith('.txt'):
            resume_text = content.decode('utf-8')
        else:
            # Mock text extraction for non-txt files
            resume_text = f"Resume content from {file.filename} - This would be extracted using proper libraries"
        
        # Update candidate with resume text
        candidate.resume_text = resume_text
        candidate.resume_url = f"resumes/{candidate_id}/{file.filename}"
        db.commit()
        
        # Get job description if provided
        job_description = None
        if job_id:
            job = db.query(Job).filter(Job.id == job_id).first()
            if job:
                job_description = job.description
        
        # Analyze resume using AI
        analysis = ai_resume_service.analyze_resume(
            resume_text=resume_text,
            job_description=job_description
        )
        
        return ResumeAnalysis(
            skills=analysis["skills"],
            experience_years=analysis["experience_years"],
            education=analysis["education"],
            ats_score=analysis["ats_score"],
            suggestions=analysis["suggestions"]
        )
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Resume processing failed: {str(e)}"
        )

@router.post("/generate-content")
async def generate_resume_content(
    job_title: str,
    experience_level: str,
    skills: List[str],
    current_user: User = Depends(get_current_user)
):
    """Generate resume content using AI"""
    
    if current_user.user_type != "candidate":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only candidates can generate resume content"
        )
    
    try:
        content = ai_resume_service.generate_resume_content(
            job_title=job_title,
            experience_level=experience_level,
            skills=skills
        )
        
        return {
            "summary": content["summary"],
            "skills": content["skills"],
            "experience": content["experience"],
            "education": content["education"]
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Content generation failed: {str(e)}"
        )

@router.post("/optimize")
async def optimize_resume_for_job(
    candidate_id: uuid.UUID,
    job_id: uuid.UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Optimize resume for a specific job using AI"""
    
    # Get candidate and job
    candidate = db.query(Candidate).filter(Candidate.id == candidate_id).first()
    job = db.query(Job).filter(Job.id == job_id).first()
    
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
    
    # Check authorization
    if candidate.user_id != current_user.id and current_user.user_type != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to optimize this resume"
        )
    
    if not candidate.resume_text:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No resume text available for optimization"
        )
    
    try:
        # Analyze resume for the specific job
        analysis = ai_resume_service.analyze_resume(
            resume_text=candidate.resume_text,
            job_description=job.description
        )
        
        # Generate optimized content
        optimized_content = ai_resume_service.generate_resume_content(
            job_title=job.title,
            experience_level="mid-level",  # Could be determined from job description
            skills=candidate.skills or []
        )
        
        return {
            "current_ats_score": analysis["ats_score"],
            "optimization_suggestions": analysis["suggestions"],
            "optimized_summary": optimized_content["summary"],
            "keyword_recommendations": analysis.get("industry_expertise", []),
            "skill_gaps": analysis.get("skill_gaps", []),
            "improvement_areas": [
                "Add more quantified achievements",
                "Include relevant keywords from job description",
                "Highlight transferable skills",
                "Optimize for ATS systems"
            ]
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Resume optimization failed: {str(e)}"
        )
