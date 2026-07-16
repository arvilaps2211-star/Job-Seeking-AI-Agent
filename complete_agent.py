import json
import os
from typing import Dict, Any

class AIJobAgent:
    def __init__(self):
        self.initialized = False
        self.user_data = None
        self.job_roles = self.load_job_roles()
        
    def load_job_roles(self):
        """Load job roles from JSON file"""
        try:
            file_path = os.path.join(os.path.dirname(__file__), "..", "data", "job_roles.json")
            with open(file_path, 'r') as f:
                return json.load(f)
        except FileNotFoundError:
            print("⚠️ job_roles.json not found, using default roles")
            return {"roles": []}
    
    def initialize(self, user_data: Dict[str, Any]):
        """Initialize agent with user data"""
        self.user_data = user_data
        self.initialized = True
        
        # Generate personalized plan
        plan = self.create_plan(user_data)
        
        return {
            "status": "initialized",
            "user": user_data,
            "plan": plan,
            "message": f"Welcome {user_data['name']}! Your {user_data['role']} career plan is ready."
        }
    
    def create_plan(self, user_data):
        """Create personalized career plan"""
        role = user_data.get('role', 'Software Engineer')
        experience = user_data.get('experience', 'fresher')
        
        # Basic plan structure
        plan = {
            "daily_tasks": [
                "Check job matches",
                "Learn 1 new skill concept",
                "Update portfolio/projects"
            ],
            "weekly_goals": [
                "Apply to 5 relevant jobs",
                "Complete 1 online course module",
                "Network with 3 professionals"
            ],
            "skill_roadmap": self.generate_skill_roadmap(role, experience)
        }
        
        return plan
    
    def generate_skill_roadmap(self, role, experience):
        """Generate skill roadmap based on role"""
        roadmaps = {
            "Software Engineer": {
                "fresher": ["Python basics", "Git & GitHub", "Basic algorithms", "HTML/CSS"],
                "junior": ["Web frameworks", "Databases", "APIs", "Testing"],
                "mid": ["System design", "Cloud basics", "CI/CD", "Team leadership"]
            },
            "Data Scientist": {
                "fresher": ["Python", "Pandas/Numpy", "Basic statistics", "SQL"],
                "junior": ["Machine Learning", "Data visualization", "Feature engineering"],
                "mid": ["Deep Learning", "Big Data tools", "Model deployment"]
            }
        }
        
        return roadmaps.get(role, {}).get(experience, ["Custom skill development plan"])
    
    def chat(self, message: str):
        """Process chat message"""
        if not self.initialized:
            return "Please initialize the agent first."
        
        # Simple response logic
        message_lower = message.lower()
        
        if "job" in message_lower:
            return "I'll search for jobs matching your profile. What location are you targeting?"
        elif "skill" in message_lower:
            return "Here are skills to learn: Python, SQL, Cloud Computing. Which interests you?"
        elif "resume" in message_lower:
            return "I can review your resume. Upload it or share key details."
        elif "interview" in message_lower:
            return "Let's practice interviews! What type of questions - technical or behavioral?"
        else:
            return f"I understand you're asking about '{message}'. As your AI Job Agent, I can help with: 1) Job search 2) Skill building 3) Resume tips 4) Interview prep. What would you like?"