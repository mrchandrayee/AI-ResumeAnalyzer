#!/usr/bin/env python3
"""
Resume Analyzer Script
Analyzes candidate resumes against job requirements using OpenAI API
"""

import os
import sys
from pathlib import Path
import PyPDF2
from openai import OpenAI
import json
from datetime import datetime
from dotenv import load_dotenv
from resume_validator import ResumeValidator

# Load environment variables from .env file
load_dotenv()

class ResumeAnalyzer:
    def __init__(self, api_key):
        """Initialize the Resume Analyzer with OpenAI API key"""
        self.client = OpenAI(api_key=api_key)
        self.validator = ResumeValidator()
        # Sample candidate profile to match against
        self.ideal_candidate_profile = {
            "name": "Muhammed Faris",
            "position": "MERN Stack Developer",
            "location": "Calicut, Kerala",
            "experience": "Full Stack Developer at Bridgeon Solutions (Aug 2024 – Present)",
            "key_strengths": [
                "Full-stack Web Developer with expertise in accessible, scalable web applications",
                "User Interface Development with React.js, improving user engagement by 40%",
                "Full-Stack Integration with Node.js and Express.js, enhancing user experience by 35%",
                "Performance Optimization using MongoDB and responsive design",
                "Technical Leadership: Led cross-functional teams, improving project outcomes by 30%",
                "Agile Development experience"
            ],
            "technical_skills": {
                "languages": ["JavaScript (ES6+)", "TypeScript"],
                "frontend": ["HTML5", "CSS3", "React.js", "Next.js", "Tailwind CSS", "ShadCN", "Framer Motion", "Styled components"],
                "state_management": ["Redux", "Redux Toolkit", "Zustand", "Context API", "React Query (TanStack Query)"],
                "backend": ["Node.js", "Express.js", "RESTful APIs", "Mongoose", "JWT Authentication", "MongoDB", "PostgreSQL"],
                "api_integration": ["REST APIs", "Axios", "WebSockets", "JSON"],
                "cloud_devops": ["Git", "GitHub", "AWS", "Vercel", "Render", "Cloudinary"],
                "tools": ["Figma (UI/UX Design)", "Postman", "Razorpay (Payment Gateway Integration)"]
            }
        }
        
        self.job_requirements = {
            "position": "React Frontend Developer",
            "location": "Remote/Hybrid",
            "ideal_match_criteria": {
                "required_skills": ["React.js", "API Integration", "Frontend Enhancement", "JavaScript"],
                "preferred_skills": ["TypeScript", "Modern CSS", "State Management", "Git"]
            }
        }

    def extract_text_from_pdf(self, pdf_path):
        """Extract text from PDF with detailed logging"""
        print("📄 Extracting text from PDF...")
        try:
            with open(pdf_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                text = ""
                for page in pdf_reader.pages:
                    text += page.extract_text() + "\n"
                text = text.strip()
                
                print(f"✅ Successfully extracted {len(text)} characters")
                return text
        except Exception as e:
            print(f"Error reading PDF: {e}")
            return None

    def analyze_resume_with_openai(self, resume_text, candidate_name):
        """Analyze resume using OpenAI GPT model against ideal candidate profile"""
        prompt = f"""
        You are an HR professional reviewing a resume for a React Frontend Developer position.
        
        CRITICAL MANDATORY SKILLS - ABSOLUTELY REQUIRED FOR ANY PASSING SCORE:
        
        CORE FRONTEND TECHNOLOGIES (ALL MANDATORY - NO EXCEPTIONS):
        - HTML5 (MUST be explicitly mentioned)
        - CSS3 (MUST be explicitly mentioned) 
        - React.js (MUST be explicitly mentioned)
        - Next.js (MUST be explicitly mentioned - CRITICAL REQUIREMENT)
        - JavaScript/ES6+ (MUST be mentioned)
        
        API & DATA HANDLING (ALL MANDATORY - NO EXCEPTIONS):
        - REST APIs (MUST be explicitly mentioned)
        - Axios (MUST be explicitly mentioned - CRITICAL REQUIREMENT)
        - JSON (MUST be explicitly mentioned - CRITICAL REQUIREMENT)
        
        STATE MANAGEMENT (AT LEAST 1 REQUIRED):
        - Redux (preferred)
        - Redux Toolkit (preferred)
        - Context API (acceptable)
        - Zustand (preferred)
        
        STYLING FRAMEWORKS (AT LEAST 1 REQUIRED):
        - Tailwind CSS (preferred)
        - CSS Modules (acceptable)
        - Styled Components (acceptable)
        - Bootstrap (acceptable)
        
        CRITICAL SCORING RULES - STRICTLY ENFORCE:
        
        AUTOMATIC DISQUALIFICATION (Score 0-30):
        - Missing Next.js OR Axios OR JSON = AUTOMATIC REJECTION
        - Missing React.js = AUTOMATIC REJECTION
        - Missing basic HTML5/CSS3 = AUTOMATIC REJECTION
        
        SCORING BREAKDOWN:
        - Score 95-100: Has ALL 8 mandatory skills (HTML5, CSS3, React.js, Next.js, JavaScript, REST APIs, Axios, JSON) + state management + styling
        - Score 85-94: Has ALL 8 mandatory skills but missing some preferred skills
        - Score 70-84: Has 6-7 mandatory skills (but MUST include Next.js, Axios, JSON)
        - Score 50-69: Has 4-5 mandatory skills (but MUST include Next.js, Axios, JSON)
        - Score 0-49: Missing Next.js OR Axios OR JSON OR React.js = REJECT
        
        MANDATORY SKILL VERIFICATION:
        Search the resume text for EXACT mentions of:
        1. "Next.js" or "Next" or "NextJS"
        2. "Axios" (case-sensitive)
        3. "JSON" (case-sensitive)
        4. "React" or "React.js" or "ReactJS"
        5. "HTML" or "HTML5"
        6. "CSS" or "CSS3"
        7. "REST" or "RESTful" or "REST API"
        8. "JavaScript" or "JS" or "ES6"
        
        CANDIDATE: {candidate_name}
        RESUME: {resume_text}
        
        IMPORTANT: If Next.js, Axios, or JSON are missing, the candidate MUST be scored below 50 and marked as REJECT.
        
        Return ONLY valid JSON in this exact format:
        {{
            "overall_assessment": {{
                "total_score": number,
                "match_percentage": "number%",
                "eligibility": "EXCELLENT_MATCH/GOOD_MATCH/AVERAGE_MATCH/POOR_MATCH",
                "recommendation": "STRONG_HIRE/INTERVIEW/CONSIDER/REJECT",
                "key_strengths": ["list only skills that are actually found in resume"],
                "missing_mandatory": ["list mandatory skills NOT found in resume"],
                "critical_missing": ["Next.js/Axios/JSON if any are missing"],
                "skill_verification": {{
                    "nextjs_found": true/false,
                    "axios_found": true/false,
                    "json_found": true/false,
                    "react_found": true/false
                }}
            }}
        }}
        
        BE EXTREMELY STRICT - Next.js, Axios, and JSON are NON-NEGOTIABLE requirements.
        Return ONLY the JSON, no other text.
        """

        try:
            response = self.client.chat.completions.create(
                model="gpt-4",
                messages=[
                    {"role": "system", "content": "You are an expert HR professional. Always return valid JSON only."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.3,
                max_tokens=1000
            )
            return response.choices[0].message.content.strip()
        except Exception as e:
            print(f"Error with OpenAI API: {e}")
            return None

    def generate_interview_invitation(self, candidate_name, analysis_data, resume_text):
        """Generate a personalized interview invitation message for qualified candidates"""
        try:
            data = json.loads(analysis_data)
            overall = data['overall_assessment']
            
            match_percentage = overall.get('match_percentage', 0)
            total_score = overall.get('total_score', 0)
            
            # Handle both string and numeric percentage formats
            if isinstance(match_percentage, str):
                match_percentage = int(match_percentage.replace('%', ''))
            
            # Check critical skills verification
            skill_verification = overall.get('skill_verification', {})
            critical_skills_met = (
                skill_verification.get('nextjs_found', False) and
                skill_verification.get('axios_found', False) and
                skill_verification.get('json_found', False) and
                skill_verification.get('react_found', False)
            )
            
            # Updated criteria: Must have critical skills AND 85%+ match for interview
            is_qualified_match = (
                critical_skills_met and
                match_percentage >= 85 and 
                total_score >= 85 and 
                overall['eligibility'] in ['EXCELLENT_MATCH', 'GOOD_MATCH'] and
                overall['recommendation'] in ['STRONG_HIRE', 'INTERVIEW']
            )
            
            if not is_qualified_match:
                return None

            # Generate dynamic, personalized interview invitation
            key_strengths = overall.get('key_strengths', [])
            
            # Create prompt for dynamic invitation generation
            invitation_prompt = f"""
            Write a short, natural, and human-sounding interview invitation email for {candidate_name} applying for React Frontend Developer position at Faskum Technologies.

            Candidate's Key Strengths from Resume:
            {', '.join(key_strengths)}

            Critical Skills Verified: Next.js, Axios, JSON, React.js
            Overall Score: {total_score}/100

            Resume Content Context:
            {resume_text[:800]}...

            Requirements:
            1. Keep it short and conversational (150-200 words max)
            2. Sound human, not AI-generated 
            3. Mention their strong Next.js and API integration skills specifically
            4. Reference their Axios and JSON experience
            5. Focus on technical capabilities and project potential
            6. Professional but not overly formal
            7. Be direct and collaborative in tone
            8. Reference specific projects or experience if notable

            Start with: "Hi {candidate_name}," 
            End with: "Looking forward to connecting!
            Best regards,
            HR Team at
            Faskum Technologies"

            Write a genuine, human invitation that shows you actually read their resume and are impressed by their Next.js/API skills.
            """

            try:
                response = self.client.chat.completions.create(
                    model="gpt-4",
                    messages=[
                        {"role": "system", "content": "You are a hiring manager writing personalized, natural interview invitations. Avoid corporate jargon and AI-like language. Be conversational and genuine."},
                        {"role": "user", "content": invitation_prompt}
                    ],
                    temperature=0.7,
                    max_tokens=400
                )
                return response.choices[0].message.content.strip()
            except Exception as e:
                print(f"⚠️ Error generating personalized invitation: {e}")
                # Fallback to a simple but personalized message
                return f"""Hi {candidate_name},

Your Next.js and API integration skills really caught our attention for the Frontend Developer role at Faskum Technologies.

We're particularly impressed by your experience with Axios for API calls and JSON data handling - exactly what we need for our current projects. Your React.js foundation combined with Next.js expertise is a perfect fit.

We'd love to discuss your experience and see how it aligns with our technical requirements. The role involves building modern web applications with Next.js, integrating APIs, and handling complex data flows.

Quick 30-minute call to discuss? We'll reach out soon to schedule.

Looking forward to connecting!

HR Team at
Faskum Technologies"""
                
        except (json.JSONDecodeError, KeyError) as e:
            return None

    def analyze_candidate(self, pdf_path):
        """Main method to analyze a candidate's resume"""
        candidate_name = Path(pdf_path).stem.replace("Resume", "").replace("CV", "")
        
        print(f"\n{'='*60}")
        print(f"ANALYZING CANDIDATE: {candidate_name}")
        print(f"{'='*60}")
        
        resume_text = self.extract_text_from_pdf(pdf_path)
        if not resume_text:
            print("❌ Failed to extract text from PDF")
            return None
        
        analysis = self.analyze_resume_with_openai(resume_text, candidate_name)
        if not analysis:
            print("❌ Failed to analyze resume")
            return None
        
        self.display_summary(analysis)
        invitation = self.generate_interview_invitation(candidate_name, analysis, resume_text)
        if invitation:
            print(f"\n{'='*60}")
            print("🎉 CANDIDATE SELECTED FOR INTERVIEW!")
            print(f"{'='*60}")
            print(invitation)
        else:
            print(f"\n{'='*60}")
            print("❌ CANDIDATE REJECTED - Does not meet requirements")
            print(f"{'='*60}")
            try:
                data = json.loads(analysis)
                overall = data['overall_assessment']
                score = overall.get('total_score', 0)
                match_pct = overall.get('match_percentage', '0%')
                skill_verification = overall.get('skill_verification', {})
                critical_missing = overall.get('critical_missing', [])
                
                print(f"📊 Final Score: {score}/100 (Required: 85+/100)")
                print(f"🎯 Match Percentage: {match_pct} (Required: 85%+)")
                
                # Show critical skill verification
                print(f"\n🔍 CRITICAL SKILLS VERIFICATION:")
                print(f"   Next.js: {'✅' if skill_verification.get('nextjs_found', False) else '❌'}")
                print(f"   Axios: {'✅' if skill_verification.get('axios_found', False) else '❌'}")
                print(f"   JSON: {'✅' if skill_verification.get('json_found', False) else '❌'}")
                print(f"   React.js: {'✅' if skill_verification.get('react_found', False) else '❌'}")
                
                if critical_missing:
                    print(f"\n🚨 CRITICAL MISSING SKILLS: {', '.join(critical_missing)}")
                    print("💡 These skills are NON-NEGOTIABLE for this position")
                else:
                    print(f"💡 Status: Score below 85% threshold")
            except:
                print("📝 Candidate does not meet our requirements.")
        
        return analysis
        
    def display_summary(self, analysis):
        """Display a summary of the analysis"""
        try:
            if not analysis:
                print("❌ No analysis data available")
                return
                
            data = json.loads(analysis)
            print(f"\n{'='*60}")
            print("📋 PROFILE MATCH ANALYSIS")
            print(f"{'='*60}")
            
            overall = data['overall_assessment']
            print(f"📊 Overall Score: {overall['total_score']}/100")
            print(f"🎯 Match Percentage: {overall.get('match_percentage', 'N/A')}")
            print(f"🎯 Profile Match: {overall['eligibility']}")
            print(f"💡 Recommendation: {overall['recommendation']}")
            
            # Show critical skills verification
            skill_verification = overall.get('skill_verification', {})
            if skill_verification:
                print(f"\n🔍 CRITICAL SKILLS VERIFICATION:")
                print(f"   Next.js: {'✅ FOUND' if skill_verification.get('nextjs_found', False) else '❌ MISSING'}")
                print(f"   Axios: {'✅ FOUND' if skill_verification.get('axios_found', False) else '❌ MISSING'}")
                print(f"   JSON: {'✅ FOUND' if skill_verification.get('json_found', False) else '❌ MISSING'}")
                print(f"   React.js: {'✅ FOUND' if skill_verification.get('react_found', False) else '❌ MISSING'}")
            
            # Show critical missing skills prominently
            critical_missing = overall.get('critical_missing', [])
            if critical_missing:
                print(f"\n🚨 CRITICAL MISSING SKILLS:")
                for missing in critical_missing:
                    print(f"   🚫 {missing}")
                print(f"   ⚠️  These are NON-NEGOTIABLE requirements!")
            
            if overall.get('key_strengths'):
                print(f"\n💪 Key Strengths Found:")
                for strength in overall['key_strengths']:
                    print(f"   ✅ {strength}")
            
            if overall.get('missing_mandatory'):
                print(f"\n❌ Missing Mandatory Skills:")
                for missing in overall['missing_mandatory']:
                    print(f"   ❌ {missing}")
                    
        except json.JSONDecodeError as e:
            print(f"❌ Error parsing analysis data: {e}")
            print(f"Raw response: {analysis}")
        except Exception as e:
            print(f"❌ Error displaying summary: {e}")

def main():
    """Main function to run the resume analyzer"""
    API_KEY = os.getenv('OPENAI_API_KEY')
    if not API_KEY:
        print("❌ OpenAI API key not found!")
        print("Please set your OPENAI_API_KEY in the .env file")
        return
    analyzer = ResumeAnalyzer(API_KEY)
    resume_path = "ResumeMohammedRabeeh.pdf"
    
    if not os.path.exists(resume_path):
        print(f"❌ Resume file not found: {resume_path}")
        return
    
    print("\n🚀 RESUME ANALYZER")
    result = analyzer.analyze_candidate(resume_path)
    if result:
        print(f"\n✅ Analysis completed successfully!")
    else:
        print(f"\n❌ Analysis failed!")

if __name__ == "__main__":
    main()
