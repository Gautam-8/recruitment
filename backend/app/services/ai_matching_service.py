"""
AI Matching Service using LangChain + Gemini for candidate-job matching
"""

import os
from typing import List, Dict, Any, Tuple
from langchain_google_genai import ChatGoogleGenerativeAI, GoogleGenerativeAIEmbeddings
from langchain.schema import Document
from langchain.vectorstores import Chroma
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain.chains import RetrievalQA
from langchain.prompts import PromptTemplate
import json
import numpy as np
from sklearn.metrics.pairwise import cosine_similarity

from app.core.config import settings

class AIMatchingService:
    """AI-powered candidate-job matching service"""
    
    def __init__(self):
        self.llm = ChatGoogleGenerativeAI(
            model="gemini-pro",
            google_api_key=settings.gemini_api_key,
            temperature=0.2
        )
        self.embeddings = GoogleGenerativeAIEmbeddings(
            model="models/embedding-001",
            google_api_key=settings.gemini_api_key
        )
        self.vectorstore = None
        self._setup_knowledge_base()
    
    def _setup_knowledge_base(self):
        """Setup knowledge base for matching insights"""
        # Sample industry knowledge and skill mappings
        knowledge_docs = [
            Document(page_content="Software Engineer skills typically include: Python, Java, JavaScript, React, Node.js, SQL, Git, Docker, AWS, Agile methodologies."),
            Document(page_content="Data Scientist skills include: Python, R, SQL, Machine Learning, Statistics, Pandas, NumPy, Scikit-learn, TensorFlow, Jupyter."),
            Document(page_content="Product Manager skills: Product strategy, User research, Agile, Scrum, Analytics, Communication, Leadership, Market analysis."),
            Document(page_content="Marketing Manager skills: Digital marketing, SEO, SEM, Social media, Content creation, Analytics, Campaign management, Brand management."),
            Document(page_content="Sales skills: CRM, Lead generation, Negotiation, Communication, Relationship building, Pipeline management, Closing techniques."),
            Document(page_content="Transferable skills: Communication, Leadership, Problem-solving, Project management, Team collaboration, Time management, Adaptability."),
            Document(page_content="Senior level roles require 5+ years experience, leadership skills, strategic thinking, and mentoring capabilities."),
            Document(page_content="Mid-level roles require 2-5 years experience, technical proficiency, and some leadership experience."),
            Document(page_content="Entry-level roles focus on foundational skills, learning ability, and basic technical knowledge."),
        ]
        
        # Create text splitter
        text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=1000,
            chunk_overlap=200
        )
        
        # Split documents
        texts = text_splitter.split_documents(knowledge_docs)
        
        # Create vector store
        self.vectorstore = Chroma.from_documents(
            documents=texts,
            embedding=self.embeddings,
            persist_directory="./chroma_matching_db"
        )
    
    def calculate_match_score(self, candidate_profile: Dict[str, Any], job_description: Dict[str, Any]) -> Dict[str, Any]:
        """Calculate comprehensive match score between candidate and job"""
        
        # Extract text content
        candidate_text = self._extract_candidate_text(candidate_profile)
        job_text = self._extract_job_text(job_description)
        
        # Calculate semantic similarity
        semantic_score = self._calculate_semantic_similarity(candidate_text, job_text)
        
        # Calculate skill matching
        skill_match = self._calculate_skill_match(candidate_profile, job_description)
        
        # Calculate experience alignment
        experience_score = self._calculate_experience_alignment(candidate_profile, job_description)
        
        # Calculate location compatibility
        location_score = self._calculate_location_compatibility(candidate_profile, job_description)
        
        # Calculate salary compatibility
        salary_score = self._calculate_salary_compatibility(candidate_profile, job_description)
        
        # Generate AI explanation
        explanation = self._generate_match_explanation(
            candidate_profile, job_description, 
            semantic_score, skill_match, experience_score
        )
        
        # Calculate weighted overall score
        overall_score = (
            semantic_score * 0.3 +
            skill_match["match_percentage"] * 0.25 +
            experience_score * 0.2 +
            location_score * 0.15 +
            salary_score * 0.1
        )
        
        return {
            "overall_score": round(overall_score, 3),
            "semantic_similarity": round(semantic_score, 3),
            "skill_match": skill_match,
            "experience_alignment": round(experience_score, 3),
            "location_compatibility": round(location_score, 3),
            "salary_compatibility": round(salary_score, 3),
            "explanation": explanation,
            "skill_matches": skill_match["matching_skills"],
            "skill_gaps": skill_match["missing_skills"],
            "recommendations": self._generate_recommendations(candidate_profile, job_description, skill_match)
        }
    
    def _extract_candidate_text(self, candidate: Dict[str, Any]) -> str:
        """Extract text content from candidate profile"""
        text_parts = []
        
        if candidate.get("first_name") and candidate.get("last_name"):
            text_parts.append(f"Name: {candidate['first_name']} {candidate['last_name']}")
        
        if candidate.get("skills"):
            text_parts.append(f"Skills: {', '.join(candidate['skills'])}")
        
        if candidate.get("experience_years"):
            text_parts.append(f"Experience: {candidate['experience_years']} years")
        
        if candidate.get("resume_text"):
            text_parts.append(f"Resume: {candidate['resume_text'][:500]}")
        
        return " ".join(text_parts)
    
    def _extract_job_text(self, job: Dict[str, Any]) -> str:
        """Extract text content from job description"""
        text_parts = []
        
        if job.get("title"):
            text_parts.append(f"Title: {job['title']}")
        
        if job.get("description"):
            text_parts.append(f"Description: {job['description']}")
        
        if job.get("requirements"):
            text_parts.append(f"Requirements: {', '.join(job['requirements'])}")
        
        if job.get("location"):
            text_parts.append(f"Location: {job['location']}")
        
        return " ".join(text_parts)
    
    def _calculate_semantic_similarity(self, candidate_text: str, job_text: str) -> float:
        """Calculate semantic similarity using embeddings"""
        try:
            # Generate embeddings
            candidate_embedding = self.embeddings.embed_query(candidate_text)
            job_embedding = self.embeddings.embed_query(job_text)
            
            # Calculate cosine similarity
            similarity = cosine_similarity(
                [candidate_embedding], 
                [job_embedding]
            )[0][0]
            
            return float(similarity)
        except Exception as e:
            print(f"Error calculating semantic similarity: {e}")
            return 0.5  # Default moderate score
    
    def _calculate_skill_match(self, candidate: Dict[str, Any], job: Dict[str, Any]) -> Dict[str, Any]:
        """Calculate skill matching between candidate and job"""
        candidate_skills = set(candidate.get("skills", []))
        job_requirements = set(job.get("requirements", []))
        
        # Extract skills from job description using AI
        if job.get("description"):
            extracted_skills = self._extract_skills_from_text(job["description"])
            job_requirements.update(extracted_skills)
        
        # Calculate matches
        matching_skills = list(candidate_skills & job_requirements)
        missing_skills = list(job_requirements - candidate_skills)
        extra_skills = list(candidate_skills - job_requirements)
        
        # Calculate match percentage
        if len(job_requirements) > 0:
            match_percentage = len(matching_skills) / len(job_requirements)
        else:
            match_percentage = 0.0
        
        return {
            "match_percentage": round(match_percentage, 3),
            "matching_skills": matching_skills,
            "missing_skills": missing_skills[:10],  # Limit to top 10
            "extra_skills": extra_skills[:10]
        }
    
    def _extract_skills_from_text(self, text: str) -> List[str]:
        """Extract skills from job description text using AI"""
        prompt = f"""
        Extract technical skills, tools, and technologies mentioned in this job description:
        
        {text}
        
        Return only a JSON array of skill names, no explanations.
        Example: ["Python", "React", "AWS", "Docker"]
        """
        
        try:
            response = self.llm.invoke(prompt)
            skills = json.loads(response.content)
            return skills if isinstance(skills, list) else []
        except Exception as e:
            print(f"Error extracting skills: {e}")
            return []
    
    def _calculate_experience_alignment(self, candidate: Dict[str, Any], job: Dict[str, Any]) -> float:
        """Calculate experience level alignment"""
        candidate_years = candidate.get("experience_years", 0)
        
        # Determine expected experience from job title and description
        job_title = job.get("title", "").lower()
        job_desc = job.get("description", "").lower()
        
        # Simple heuristic for experience requirements
        if any(word in job_title for word in ["senior", "lead", "principal", "architect"]):
            expected_years = 5
        elif any(word in job_title for word in ["junior", "entry", "associate"]):
            expected_years = 1
        elif any(word in job_desc for word in ["5+ years", "5 years", "senior level"]):
            expected_years = 5
        elif any(word in job_desc for word in ["3+ years", "3 years", "mid-level"]):
            expected_years = 3
        elif any(word in job_desc for word in ["1+ years", "1 year", "junior"]):
            expected_years = 1
        else:
            expected_years = 2  # Default mid-level
        
        # Calculate alignment score
        if expected_years == 0:
            return 0.5
        
        ratio = min(candidate_years / expected_years, 2.0)  # Cap at 2x
        if ratio >= 1.0:
            return 1.0
        else:
            return ratio
    
    def _calculate_location_compatibility(self, candidate: Dict[str, Any], job: Dict[str, Any]) -> float:
        """Calculate location compatibility"""
        candidate_location = candidate.get("location", "").lower()
        job_location = job.get("location", "").lower()
        
        if not candidate_location or not job_location:
            return 0.5  # Neutral if location not specified
        
        # Check for remote work
        if "remote" in job_location or "anywhere" in job_location:
            return 1.0
        
        # Check for exact match
        if candidate_location == job_location:
            return 1.0
        
        # Check for city/state match
        candidate_parts = candidate_location.split(",")
        job_parts = job_location.split(",")
        
        if any(part.strip() in job_parts for part in candidate_parts):
            return 0.8
        
        return 0.3  # Low compatibility for different locations
    
    def _calculate_salary_compatibility(self, candidate: Dict[str, Any], job: Dict[str, Any]) -> float:
        """Calculate salary compatibility"""
        # This would typically use candidate salary expectations
        # For now, return neutral score
        return 0.5
    
    def _generate_match_explanation(self, candidate: Dict[str, Any], job: Dict[str, Any], 
                                  semantic_score: float, skill_match: Dict, experience_score: float) -> str:
        """Generate AI explanation for the match"""
        
        prompt = f"""
        Explain why this candidate is a good match for this job position:
        
        Candidate: {candidate.get('first_name', '')} {candidate.get('last_name', '')}
        Skills: {', '.join(candidate.get('skills', []))}
        Experience: {candidate.get('experience_years', 0)} years
        
        Job: {job.get('title', '')}
        Requirements: {', '.join(job.get('requirements', []))}
        
        Match Analysis:
        - Semantic Similarity: {semantic_score:.2f}
        - Skill Match: {skill_match['match_percentage']:.2f}
        - Experience Alignment: {experience_score:.2f}
        
        Provide a brief, professional explanation (2-3 sentences) highlighting the key strengths and fit.
        """
        
        try:
            response = self.llm.invoke(prompt)
            return response.content.strip()
        except Exception as e:
            print(f"Error generating explanation: {e}")
            return "Strong technical skills alignment and relevant experience make this a good match."
    
    def _generate_recommendations(self, candidate: Dict[str, Any], job: Dict[str, Any], 
                                 skill_match: Dict) -> List[str]:
        """Generate improvement recommendations"""
        recommendations = []
        
        if skill_match["match_percentage"] < 0.7:
            recommendations.append("Consider gaining experience with missing skills: " + 
                                 ", ".join(skill_match["missing_skills"][:3]))
        
        if len(skill_match["extra_skills"]) > 0:
            recommendations.append("Highlight additional skills that could be valuable: " + 
                                 ", ".join(skill_match["extra_skills"][:3]))
        
        recommendations.append("Tailor your resume to emphasize relevant experience and achievements")
        recommendations.append("Prepare specific examples of projects that demonstrate required skills")
        
        return recommendations
    
    def get_job_recommendations(self, candidate_profile: Dict[str, Any], 
                               available_jobs: List[Dict[str, Any]], 
                               limit: int = 10) -> List[Dict[str, Any]]:
        """Get job recommendations for a candidate"""
        recommendations = []
        
        for job in available_jobs:
            match_result = self.calculate_match_score(candidate_profile, job)
            
            if match_result["overall_score"] >= 0.6:  # Only recommend good matches
                recommendations.append({
                    "job_id": job["id"],
                    "title": job["title"],
                    "company": job.get("company_name", "Unknown"),
                    "match_score": match_result["overall_score"],
                    "reason": match_result["explanation"],
                    "location": job.get("location"),
                    "salary_range": job.get("salary_range")
                })
        
        # Sort by match score and return top recommendations
        recommendations.sort(key=lambda x: x["match_score"], reverse=True)
        return recommendations[:limit]
    
    def get_candidate_recommendations(self, job_description: Dict[str, Any], 
                                    available_candidates: List[Dict[str, Any]], 
                                    limit: int = 10) -> List[Dict[str, Any]]:
        """Get candidate recommendations for a job"""
        recommendations = []
        
        for candidate in available_candidates:
            match_result = self.calculate_match_score(candidate, job_description)
            
            if match_result["overall_score"] >= 0.6:  # Only recommend good matches
                recommendations.append({
                    "candidate_id": candidate["id"],
                    "name": f"{candidate.get('first_name', '')} {candidate.get('last_name', '')}",
                    "title": f"{candidate.get('experience_years', 0)} years experience",
                    "match_score": match_result["overall_score"],
                    "reason": match_result["explanation"],
                    "skills": candidate.get("skills", [])[:5],
                    "location": candidate.get("location")
                })
        
        # Sort by match score and return top recommendations
        recommendations.sort(key=lambda x: x["match_score"], reverse=True)
        return recommendations[:limit]
