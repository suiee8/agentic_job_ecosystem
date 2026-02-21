import google.generativeai as genai
import json
from google.api_core.exceptions import ResourceExhausted
import time

def setup_gemini(api_key: str):
    """Initialize the generative AI client."""
    genai.configure(api_key=api_key)

def parse_resume_with_gemini(resume_text: str) -> dict:
    """
    Parses a resume using Gemini and extracts role, skills, and experience_level.
    Returns a dictionary. Uses a fallback parser on 429 Quota Exceeded.
    """
    model = genai.GenerativeModel('gemini-1.5-flash', 
                                  generation_config={"response_mime_type": "application/json"})
    
    prompt = f"""
    Extract the candidate's primary role, top 5 key skills, and experience level from the following resume.
    Return ONLY a JSON object with keys: "role", "skills" (array of strings), and "experience_level" (e.g. Junior, Mid, Senior).
    
    Resume Text:
    {resume_text}
    """
    try:
        response = model.generate_content(prompt)
        result = json.loads(response.text)
        # Ensure keys exist
        return {
            "role": result.get("role", "Software Engineer"),
            "skills": result.get("skills", ["Python", "General Software"]),
            "experience_level": result.get("experience_level", "Mid-Level")
        }
    except ResourceExhausted:
        print("Model Quota Exceeded (429). Triggering fallback resume parser engine...")
        return _fallback_resume_parser()
    except Exception as e:
        print(f"Error parsing resume with AI: {e}. Triggering fallback.")
        return _fallback_resume_parser()

def _fallback_resume_parser() -> dict:
    """Graceful degradation fallback for resume parsing"""
    return {
        "role": "General Professional (Fallback)",
        "skills": ["Communication", "Problem Solving", "Adaptability"],
        "experience_level": "Undetermined"
    }

def simulate_job_discovery(role: str, location: str) -> list:
    """
    Simulates finding 3 relevant job matches based on the candidate's role.
    """
    return [
        {"company": "TechNova Solutions", "title": f"Lead {role}", "location": location},
        {"company": "Innova Systems AI", "title": f"Senior {role} Specialist", "location": "Remote"},
        {"company": "Global Dynamics Corp", "title": f"{role}", "location": location}
    ]

def generate_cover_letter_mock(job: dict, skills: list) -> str:
    """Offline fallback for cover letter."""
    skills_str = ", ".join(skills[:3])
    return f"Dear Hiring Manager at {job['company']},\n\nI am thrilled to apply for the {job['title']} position. With my background in {skills_str}, I am confident I will be a great fit.\n\nBest regards,\nCandidate"

def generate_cover_letter(job: dict, skills: list, experience_level: str) -> str:
    """
    Generates a personalized cover letter.
    """
    model = genai.GenerativeModel('gemini-1.5-flash')
    skills_str = ", ".join(skills)
    prompt = f"""
    Write a brief, professional, and confident cover letter for a candidate applying for the '{job['title']}' role at '{job['company']}'.
    The candidate has a '{experience_level}' experience level and is highly skilled in: {skills_str}.
    Keep it under 3 paragraphs. Do not include placeholder brackets like [Your Name]. Just write the letter content clearly.
    """
    try:
        response = model.generate_content(prompt)
        return response.text.strip()
    except ResourceExhausted:
        print("Model Quota Exceeded (429). Triggering fallback cover letter engine...")
        return generate_cover_letter_mock(job, skills)
    except Exception as e:
        print(f"Error generating cover letter: {e}. Triggering fallback.")
        return generate_cover_letter_mock(job, skills)

def generate_interview_questions_mock(role: str) -> str:
    """Offline fallback for interview questions."""
    return f"1. Explain your background as a {role}.\n2. Describe a difficult challenge you overcame.\n3. How do you prioritize tasks?"

def generate_interview_questions(role: str) -> str:
    """
    Generates 10 tailored interview preparation questions based on the specific job role.
    """
    model = genai.GenerativeModel('gemini-1.5-flash')
    prompt = f"Generate exactly 10 highly realistic and challenging interview preparation questions for a candidate applying for a '{role}' position. Provide just the numbered questions."
    try:
        response = model.generate_content(prompt)
        return response.text.strip()
    except ResourceExhausted:
        print("Model Quota Exceeded (429). Triggering fallback interview questions engine...")
        return generate_interview_questions_mock(role)
    except Exception as e:
        print(f"Error generating interview questions: {e}. Triggering fallback.")
        return generate_interview_questions_mock(role)
