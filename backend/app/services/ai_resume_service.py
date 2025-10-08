"""
AI Services using LangChain + Gemini for TalentFlow Platform
"""

import os
from typing import List, Dict, Any, Optional
from langchain_google_genai import ChatGoogleGenerativeAI, GoogleGenerativeAIEmbeddings
from langchain.schema import Document
from langchain.vectorstores import Chroma
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain.chains import RetrievalQA
from langchain.prompts import PromptTemplate
from langchain.memory import ConversationBufferMemory
from langchain.chains import ConversationalRetrievalChain
import json
import re

from app.core.config import settings

class AIResumeService:
    """AI-powered resume analysis and optimization service"""
    
    def __init__(self):
        self.llm = ChatGoogleGenerativeAI(
            model="gemini-pro",
            google_api_key=settings.gemini_api_key,
            temperature=0.3
        )
        self.embeddings = GoogleGenerativeAIEmbeddings(
            model="models/embedding-001",
            google_api_key=settings.gemini_api_key
        )
        self.vectorstore = None
        self._setup_knowledge_base()
    
    def _setup_knowledge_base(self):
        """Setup knowledge base for resume optimization"""
        # Sample job market data and best practices
        knowledge_docs = [
            Document(page_content="ATS systems prefer simple, clean resume formats with standard fonts like Arial or Calibri. Avoid graphics, tables, and complex layouts."),
            Document(page_content="Keywords from job descriptions should be naturally integrated into resume content. Use exact phrases when possible."),
            Document(page_content="Quantify achievements with specific numbers, percentages, and metrics. Example: 'Increased sales by 25%' instead of 'Improved sales'."),
            Document(page_content="Technical skills should be listed prominently and include specific technologies, frameworks, and tools relevant to the target role."),
            Document(page_content="Professional summary should be 2-3 sentences highlighting key qualifications and career objectives."),
            Document(page_content="Work experience should be listed in reverse chronological order with company name, job title, dates, and 3-5 bullet points per role."),
            Document(page_content="Education section should include degree, institution, graduation year, and relevant coursework or honors."),
            Document(page_content="Skills section should be categorized (Technical Skills, Soft Skills, Languages) and include proficiency levels where appropriate."),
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
            persist_directory="./chroma_db"
        )
    
    def analyze_resume(self, resume_text: str, job_description: str = None) -> Dict[str, Any]:
        """Analyze resume and provide optimization suggestions"""
        
        # Extract skills using AI
        skills_prompt = """
        Analyze the following resume text and extract:
        1. Technical skills (programming languages, frameworks, tools)
        2. Soft skills (leadership, communication, etc.)
        3. Years of experience
        4. Education level
        5. Industry/domain expertise
        
        Resume text: {resume_text}
        
        Return the analysis in JSON format with keys: technical_skills, soft_skills, experience_years, education_level, industry_expertise
        """
        
        skills_response = self.llm.invoke(
            skills_prompt.format(resume_text=resume_text)
        )
        
        try:
            skills_analysis = json.loads(skills_response.content)
        except json.JSONDecodeError:
            # Fallback parsing if JSON is malformed
            skills_analysis = self._parse_skills_fallback(skills_response.content)
        
        # Calculate ATS score
        ats_score = self._calculate_ats_score(resume_text, job_description)
        
        # Generate optimization suggestions
        suggestions = self._generate_suggestions(resume_text, job_description, skills_analysis)
        
        return {
            "skills": skills_analysis.get("technical_skills", []),
            "soft_skills": skills_analysis.get("soft_skills", []),
            "experience_years": skills_analysis.get("experience_years", 0),
            "education": skills_analysis.get("education_level", []),
            "ats_score": ats_score,
            "suggestions": suggestions,
            "industry_expertise": skills_analysis.get("industry_expertise", [])
        }
    
    def _calculate_ats_score(self, resume_text: str, job_description: str = None) -> float:
        """Calculate ATS optimization score"""
        score = 0.0
        
        # Check for common ATS-friendly elements
        if len(resume_text) > 200:  # Minimum length
            score += 0.1
        
        if re.search(r'\d+%|\$\d+|\d+\+', resume_text):  # Quantified achievements
            score += 0.2
        
        if 'skills' in resume_text.lower():  # Skills section
            score += 0.1
        
        if 'experience' in resume_text.lower():  # Experience section
            score += 0.1
        
        if 'education' in resume_text.lower():  # Education section
            score += 0.1
        
        # Check for keyword matching if job description provided
        if job_description:
            job_keywords = self._extract_keywords(job_description)
            resume_keywords = self._extract_keywords(resume_text)
            keyword_match = len(set(job_keywords) & set(resume_keywords)) / len(job_keywords)
            score += keyword_match * 0.3
        
        return min(score, 1.0)  # Cap at 1.0
    
    def _extract_keywords(self, text: str) -> List[str]:
        """Extract important keywords from text"""
        # Simple keyword extraction - can be enhanced with NLP libraries
        words = re.findall(r'\b[A-Za-z]{3,}\b', text.lower())
        # Filter common words and return unique keywords
        stop_words = {'the', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for', 'of', 'with', 'by', 'is', 'are', 'was', 'were', 'be', 'been', 'have', 'has', 'had', 'do', 'does', 'did', 'will', 'would', 'could', 'should'}
        keywords = [word for word in words if word not in stop_words]
        return list(set(keywords))[:20]  # Return top 20 unique keywords
    
    def _generate_suggestions(self, resume_text: str, job_description: str, skills_analysis: Dict) -> List[str]:
        """Generate optimization suggestions using RAG"""
        
        # Create retrieval chain
        qa_chain = RetrievalQA.from_chain_type(
            llm=self.llm,
            chain_type="stuff",
            retriever=self.vectorstore.as_retriever(search_kwargs={"k": 3}),
            return_source_documents=True
        )
        
        # Query for suggestions
        query = f"""
        Based on this resume text and the following analysis, provide 3-5 specific suggestions for improvement:
        
        Resume: {resume_text[:500]}...
        Skills Analysis: {skills_analysis}
        Job Description: {job_description[:300] if job_description else 'Not provided'}
        
        Focus on ATS optimization, keyword integration, and formatting improvements.
        """
        
        response = qa_chain({"query": query})
        suggestions = response["result"]
        
        # Parse suggestions into list
        suggestion_list = suggestions.split('\n')
        suggestion_list = [s.strip() for s in suggestion_list if s.strip() and not s.strip().startswith('Based on')]
        
        return suggestion_list[:5]  # Return top 5 suggestions
    
    def _parse_skills_fallback(self, text: str) -> Dict[str, Any]:
        """Fallback parsing when JSON parsing fails"""
        return {
            "technical_skills": [],
            "soft_skills": [],
            "experience_years": 0,
            "education_level": [],
            "industry_expertise": []
        }
    
    def generate_resume_content(self, job_title: str, experience_level: str, skills: List[str]) -> Dict[str, str]:
        """Generate resume content using AI"""
        
        prompt = f"""
        Generate professional resume content for a {experience_level} {job_title} position.
        
        Skills to include: {', '.join(skills)}
        
        Generate the following sections:
        1. Professional Summary (2-3 sentences)
        2. Key Skills section
        3. Sample work experience bullet points (3-4 points)
        4. Education section
        
        Format the response as JSON with keys: summary, skills, experience, education
        """
        
        response = self.llm.invoke(prompt)
        
        try:
            return json.loads(response.content)
        except json.JSONDecodeError:
            # Fallback if JSON parsing fails
            return {
                "summary": "Experienced professional with strong technical skills and proven track record.",
                "skills": skills,
                "experience": ["Led cross-functional teams", "Delivered high-quality solutions", "Improved processes"],
                "education": "Bachelor's Degree in relevant field"
            }
