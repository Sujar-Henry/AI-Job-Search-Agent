"""OpenAI-powered helper functions for job search."""
import os
from typing import Dict, Optional


class AIHelper:
    """OpenAI integration for job search enhancements."""
    
    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key or os.getenv("OPENAI_API_KEY")
        
        if not self.api_key:
            raise ValueError("OPENAI_API_KEY not set")
        
        try:
            from openai import OpenAI
            self.client = OpenAI(api_key=self.api_key)
        except ImportError:
            raise ImportError("openai package required. Install with: pip install openai")
    
    def generate_cover_letter(self, job: Dict, user_background: str = "") -> str:
        """Generate a personalized cover letter for a job."""
        prompt = f"""Write a professional cover letter for this job posting.

Job Title: {job.get('title', 'Unknown')}
Company: {job.get('company', 'Unknown')}
Location: {job.get('location', 'Unknown')}
Job Description: {job.get('description', 'No description')[:500]}

{f"Candidate Background: {user_background}" if user_background else ""}

Write a concise, professional cover letter (2-3 paragraphs) that highlights relevant experience and enthusiasm for the role."""

        try:
            response = self.client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[
                    {"role": "system", "content": "You are a professional career advisor helping write cover letters."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=500,
                temperature=0.7
            )
            return response.choices[0].message.content.strip()
        except Exception as e:
            return f"Error generating cover letter: {str(e)}"
    
    def summarize_job(self, job: Dict) -> str:
        """Create a concise summary of a job posting."""
        description = job.get('description', 'No description')
        if len(description) < 200:
            return description
        
        prompt = f"""Summarize this job posting in 2-3 sentences, focusing on key responsibilities and requirements.

Job Title: {job.get('title')}
Company: {job.get('company')}
Description: {description[:1000]}"""

        try:
            response = self.client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[
                    {"role": "system", "content": "You are a helpful assistant that summarizes job postings clearly and concisely."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=150,
                temperature=0.5
            )
            return response.choices[0].message.content.strip()
        except Exception as e:
            return description[:200] + "..."
    
    def match_score_explanation(self, job: Dict, user_skills: str) -> str:
        """Explain how well a job matches user's skills."""
        prompt = f"""Analyze how well this job matches the candidate's skills. Provide a brief assessment (2-3 sentences).

Job Title: {job.get('title')}
Job Description: {job.get('description', '')[:500]}

Candidate Skills: {user_skills}

Provide a match assessment and highlight any gaps or strong matches."""

        try:
            response = self.client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[
                    {"role": "system", "content": "You are a career advisor analyzing job-skill matches."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=200,
                temperature=0.6
            )
            return response.choices[0].message.content.strip()
        except Exception as e:
            return f"Error analyzing match: {str(e)}"
    
    def extract_key_requirements(self, job: Dict) -> str:
        """Extract and list key requirements from job description."""
        description = job.get('description', '')
        
        prompt = f"""Extract the key requirements and qualifications from this job posting. List them as bullet points.

Job Description: {description[:1000]}

Focus on: required skills, years of experience, education, certifications, and must-have qualifications."""

        try:
            response = self.client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[
                    {"role": "system", "content": "You are a helpful assistant that extracts key job requirements."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=250,
                temperature=0.4
            )
            return response.choices[0].message.content.strip()
        except Exception as e:
            return f"Error extracting requirements: {str(e)}"
