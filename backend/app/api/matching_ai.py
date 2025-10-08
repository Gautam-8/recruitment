"""
Enhanced matching API endpoints with AI integration
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
import uuid

from app.core.database import get_db
from app.models import User, Candidate, Job, Application
from app.schemas import MatchScoreRequest, MatchScoreResponse, RecommendationRequest, RecommendationResponse
from app.api.auth import get_current_user
from app.services.ai_matching_service import AIMatchingService

router = APIRouter()

# Initialize AI matching service
ai_matching_service = AIMatchingService()

@router.post("/score", response_model=MatchScoreResponse)
async def calculate_match_score(
    request: MatchScoreRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Calculate AI-powered match score between candidate and job"""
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
    
    try:
        # Convert to dictionaries for AI service
        candidate_profile = {
            "id": str(candidate.id),
            "first_name": candidate.first_name,
            "last_name": candidate.last_name,
            "skills": candidate.skills or [],
            "experience_years": candidate.experience_years,
            "location": candidate.location,
            "resume_text": candidate.resume_text or ""
        }
        
        job_description = {
            "id": str(job.id),
            "title": job.title,
            "description": job.description,
            "requirements": job.requirements or [],
            "location": job.location,
            "salary_range": job.salary_range
        }
        
        # Calculate match using AI
        match_result = ai_matching_service.calculate_match_score(
            candidate_profile, job_description
        )
        
        return MatchScoreResponse(
            candidate_id=request.candidate_id,
            job_id=request.job_id,
            match_score=match_result["overall_score"],
            explanation=match_result["explanation"],
            skill_matches=match_result["skill_matches"],
            skill_gaps=match_result["skill_gaps"]
        )
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Match calculation failed: {str(e)}"
        )

@router.get("/recommendations", response_model=RecommendationResponse)
async def get_recommendations(
    user_id: uuid.UUID,
    user_type: str,
    limit: int = 10,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get AI-powered personalized recommendations"""
    if current_user.id != user_id and current_user.user_type != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to get recommendations for this user"
        )
    
    try:
        if user_type == "candidate":
            # Get candidate profile
            candidate = db.query(Candidate).filter(Candidate.user_id == user_id).first()
            if not candidate:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Candidate not found"
                )
            
            # Get available jobs
            jobs = db.query(Job).filter(Job.status == "active").limit(50).all()
            
            candidate_profile = {
                "id": str(candidate.id),
                "first_name": candidate.first_name,
                "last_name": candidate.last_name,
                "skills": candidate.skills or [],
                "experience_years": candidate.experience_years,
                "location": candidate.location,
                "resume_text": candidate.resume_text or ""
            }
            
            job_descriptions = []
            for job in jobs:
                job_descriptions.append({
                    "id": str(job.id),
                    "title": job.title,
                    "description": job.description,
                    "requirements": job.requirements or [],
                    "location": job.location,
                    "salary_range": job.salary_range,
                    "company_name": "Company"  # Would come from employer relationship
                })
            
            # Get AI recommendations
            recommendations = ai_matching_service.get_job_recommendations(
                candidate_profile, job_descriptions, limit
            )
            
        elif user_type == "employer":
            # Get job description (would need to specify which job)
            # For now, get the first active job for the employer
            jobs = db.query(Job).filter(Job.status == "active").limit(1).all()
            if not jobs:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="No active jobs found"
                )
            
            job = jobs[0]
            
            # Get available candidates
            candidates = db.query(Candidate).limit(50).all()
            
            job_description = {
                "id": str(job.id),
                "title": job.title,
                "description": job.description,
                "requirements": job.requirements or [],
                "location": job.location,
                "salary_range": job.salary_range
            }
            
            candidate_profiles = []
            for candidate in candidates:
                candidate_profiles.append({
                    "id": str(candidate.id),
                    "first_name": candidate.first_name,
                    "last_name": candidate.last_name,
                    "skills": candidate.skills or [],
                    "experience_years": candidate.experience_years,
                    "location": candidate.location,
                    "resume_text": candidate.resume_text or ""
                })
            
            # Get AI recommendations
            recommendations = ai_matching_service.get_candidate_recommendations(
                job_description, candidate_profiles, limit
            )
        
        else:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid user type"
            )
        
        return RecommendationResponse(
            recommendations=recommendations,
            total_count=len(recommendations)
        )
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Recommendation generation failed: {str(e)}"
        )

@router.post("/batch")
async def batch_matching(
    candidate_ids: List[uuid.UUID],
    job_ids: List[uuid.UUID],
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Perform AI-powered batch matching between multiple candidates and jobs"""
    if current_user.user_type not in ["employer", "admin"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only employers and admins can perform batch matching"
        )
    
    try:
        # Get candidates and jobs
        candidates = db.query(Candidate).filter(Candidate.id.in_(candidate_ids)).all()
        jobs = db.query(Job).filter(Job.id.in_(job_ids)).all()
        
        if len(candidates) != len(candidate_ids):
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Some candidates not found"
            )
        
        if len(jobs) != len(job_ids):
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Some jobs not found"
            )
        
        results = []
        
        # Perform batch matching
        for candidate in candidates:
            candidate_profile = {
                "id": str(candidate.id),
                "first_name": candidate.first_name,
                "last_name": candidate.last_name,
                "skills": candidate.skills or [],
                "experience_years": candidate.experience_years,
                "location": candidate.location,
                "resume_text": candidate.resume_text or ""
            }
            
            for job in jobs:
                job_description = {
                    "id": str(job.id),
                    "title": job.title,
                    "description": job.description,
                    "requirements": job.requirements or [],
                    "location": job.location,
                    "salary_range": job.salary_range
                }
                
                # Calculate match score
                match_result = ai_matching_service.calculate_match_score(
                    candidate_profile, job_description
                )
                
                results.append({
                    "candidate_id": str(candidate.id),
                    "candidate_name": f"{candidate.first_name} {candidate.last_name}",
                    "job_id": str(job.id),
                    "job_title": job.title,
                    "match_score": match_result["overall_score"],
                    "semantic_similarity": match_result["semantic_similarity"],
                    "skill_match_percentage": match_result["skill_match"]["match_percentage"],
                    "explanation": match_result["explanation"],
                    "recommendation": "Strong match" if match_result["overall_score"] > 0.8 else 
                                    "Good match" if match_result["overall_score"] > 0.6 else 
                                    "Moderate match"
                })
        
        # Sort by match score
        results.sort(key=lambda x: x["match_score"], reverse=True)
        
        return {
            "results": results,
            "total_matches": len(results),
            "high_matches": len([r for r in results if r["match_score"] > 0.8]),
            "good_matches": len([r for r in results if r["match_score"] > 0.6]),
            "processing_time": "AI-powered analysis completed"
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Batch matching failed: {str(e)}"
        )

@router.get("/insights/{job_id}")
async def get_job_insights(
    job_id: uuid.UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get AI-powered insights about a job posting"""
    
    job = db.query(Job).filter(Job.id == job_id).first()
    if not job:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Job not found"
        )
    
    # Check authorization
    if current_user.user_type not in ["employer", "admin"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only employers and admins can view job insights"
        )
    
    try:
        # Get applications for this job
        applications = db.query(Application).filter(Application.job_id == job_id).all()
        
        insights = {
            "job_id": str(job_id),
            "job_title": job.title,
            "total_applications": len(applications),
            "average_match_score": 0.0,
            "top_skills_demanded": [],
            "candidate_pool_analysis": {},
            "market_competitiveness": "Moderate",
            "recommendations": []
        }
        
        if applications:
            # Calculate average match score
            total_score = sum(app.match_score or 0 for app in applications)
            insights["average_match_score"] = round(total_score / len(applications), 3)
            
            # Analyze candidate pool
            high_matches = len([app for app in applications if (app.match_score or 0) > 0.8])
            insights["candidate_pool_analysis"] = {
                "high_match_candidates": high_matches,
                "moderate_match_candidates": len(applications) - high_matches,
                "match_distribution": f"{high_matches}/{len(applications)} high matches"
            }
            
            # Determine market competitiveness
            if insights["average_match_score"] > 0.8:
                insights["market_competitiveness"] = "High competition"
            elif insights["average_match_score"] > 0.6:
                insights["market_competitiveness"] = "Moderate competition"
            else:
                insights["market_competitiveness"] = "Low competition"
        
        # Generate recommendations
        insights["recommendations"] = [
            "Consider expanding skill requirements to attract more candidates",
            "Review job description for clarity and completeness",
            "Adjust salary range based on market analysis",
            "Focus on transferable skills for broader candidate appeal"
        ]
        
        return insights
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Insights generation failed: {str(e)}"
        )
