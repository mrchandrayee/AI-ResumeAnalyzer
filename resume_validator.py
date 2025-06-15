import re
from typing import Dict, List, Tuple

class ResumeValidator:
    def __init__(self):
        self.mern_keywords = {
            'frontend': ['react', 'reactjs', 'html', 'css', 'javascript', 'js', 'typescript', 'ts', 'bootstrap', 'tailwind'],
            'backend': ['node', 'nodejs', 'express', 'expressjs', 'api', 'rest', 'restful'],
            'database': ['mongodb', 'mongo', 'mysql', 'postgresql', 'database', 'db'],
            'tools': ['git', 'github', 'docker', 'aws', 'postman', 'npm', 'yarn']
        }
        
    def extract_skills_from_text(self, text: str) -> Dict[str, List[str]]:
        """Extract actual skills mentioned in resume text"""
        text_lower = text.lower()
        found_skills = {category: [] for category in self.mern_keywords}
        
        for category, keywords in self.mern_keywords.items():
            for keyword in keywords:
                if keyword in text_lower:
                    found_skills[category].append(keyword)
        
        return found_skills
    
    def validate_openai_assessment(self, text: str, openai_scores: Dict) -> Dict:
        """Compare OpenAI assessment with actual text analysis"""
        actual_skills = self.extract_skills_from_text(text)
        
        validation_report = {
            'text_length': len(text),
            'actual_skills_found': actual_skills,
            'openai_vs_actual': {},
            'discrepancies': [],
            'confidence_level': 'HIGH'
        }
        
        # Check frontend skills
        frontend_found = len(actual_skills['frontend'])
        if openai_scores.get('frontend_skills', 0) > 7 and frontend_found < 3:
            validation_report['discrepancies'].append(f"OpenAI rates frontend high ({openai_scores.get('frontend_skills')}/10) but only {frontend_found} frontend keywords found")
            validation_report['confidence_level'] = 'MEDIUM'
        
        # Check backend skills
        backend_found = len(actual_skills['backend'])
        if openai_scores.get('backend_skills', 0) > 7 and backend_found < 2:
            validation_report['discrepancies'].append(f"OpenAI rates backend high ({openai_scores.get('backend_skills')}/10) but only {backend_found} backend keywords found")
            validation_report['confidence_level'] = 'LOW'
        
        # Check database skills
        database_found = len(actual_skills['database'])
        if openai_scores.get('database_skills', 0) > 6 and database_found < 1:
            validation_report['discrepancies'].append(f"OpenAI rates database skills ({openai_scores.get('database_skills')}/10) but only {database_found} database keywords found")
            validation_report['confidence_level'] = 'LOW'
        
        return validation_report
    
    def generate_manual_review_prompt(self, candidate_name: str, discrepancies: List[str]) -> str:
        """Generate prompt for manual review when discrepancies are found"""
        if not discrepancies:
            return ""
        
        prompt = f"\n{'='*60}\n"
        prompt += f"⚠️  MANUAL REVIEW REQUIRED for {candidate_name}\n"
        prompt += f"{'='*60}\n"
        prompt += "Discrepancies found between OpenAI assessment and text analysis:\n\n"
        
        for i, discrepancy in enumerate(discrepancies, 1):
            prompt += f"{i}. {discrepancy}\n"
        
        prompt += f"\nPlease manually verify the resume content for {candidate_name}\n"
        prompt += "Press Enter to continue or 'r' to reject this candidate: "
        
        return prompt
