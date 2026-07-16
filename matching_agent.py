"""
Matching Agent - Matches user profile with job opportunities
Responsibility: Use job_roles.json data to find matches
"""
import json
import os
import logging
from typing import Dict, List, Any
from datetime import datetime

logger = logging.getLogger(__name__)

class MatchingAgent:
    def __init__(self, memory_manager):
        self.memory = memory_manager
        self.job_roles = self._load_job_roles()
    
    def _load_job_roles(self) -> Dict:
        """Load job roles from data file"""
        roles_file = os.path.join("backend", "data", "job_roles.json")
        
        try:
            if os.path.exists(roles_file):
                with open(roles_file, 'r') as f:
                    return json.load(f)
            else:
                logger.warning(f"Job roles file not found: {roles_file}")
                # Return default structure
                return {
                    "Software Engineer": {
                        "description": "Design, develop, and maintain software applications",
                        "required_skills": ["Programming", "Problem Solving", "Algorithms", "Software Design"],
                        "experience_levels": {"junior": "0-3 years", "mid": "3-7 years", "senior": "7+ years"}
                    },
                    "Data Scientist": {
                        "description": "Analyze data to extract insights and build predictive models",
                        "required_skills": ["Statistics", "Machine Learning", "Python", "Data Analysis"],
                        "experience_levels": {"junior": "0-3 years", "mid": "3-6 years", "senior": "6+ years"}
                    }
                }
        except Exception as e:
            logger.error(f"Error loading job roles: {e}")
            return {}
    
    async def find_matches(self, user_profile: Dict, analysis_result: Dict) -> Dict:
        """
        Find job matches based on user profile and analysis
        
        Args:
            user_profile: User profile from profile_agent
            analysis_result: Analysis from analysis_agent
        
        Returns:
            Matching results with scores and recommendations
        """
        logger.info(f"Finding job matches for user {user_profile.get('user_id')}")
        
        user_skills = [s.get("name", "").lower() for s in user_profile.get("skills", [])]
        target_role = user_profile.get("preferences", {}).get("target_role", "")
        
        matches = []
        
        # If user has a target role, prioritize that
        if target_role and target_role in self.job_roles:
            match = await self._match_single_role(target_role, user_profile, user_skills)
            if match:
                matches.append(match)
        
        # Also find other potential matches
        for role_name, role_data in self.job_roles.items():
            if role_name == target_role:
                continue  # Already processed
            
            match = await self._match_role(role_name, role_data, user_profile, user_skills)
            if match and match["match_score"] >= 40:  # Minimum threshold
                matches.append(match)
        
        # Sort by match score
        matches.sort(key=lambda x: x["match_score"], reverse=True)
        
        result = {
            "matching_id": f"match_{user_profile.get('user_id')}_{datetime.now().timestamp()}",
            "timestamp": datetime.now().isoformat(),
            "total_matches_found": len(matches),
            "top_matches": matches[:3],  # Return top 3
            "user_preferences": user_profile.get("preferences", {}),
            "analysis_context": analysis_result.get("context", {}),
            "match_quality": self._assess_match_quality(matches)
        }
        
        logger.info(f"Found {len(matches)} matches, returning top 3")
        return result
    
    async def _match_single_role(self, role_name: str, user_profile: Dict, 
                                user_skills: List[str]) -> Dict:
        """Match user against a specific target role"""
        role_data = self.job_roles.get(role_name, {})
        
        if not role_data:
            return None
        
        match_score = self._calculate_match_score(role_data, user_skills, user_profile)
        
        return {
            "role": role_name,
            "match_score": match_score,
            "description": role_data.get("description", ""),
            "required_skills": role_data.get("required_skills", []),
            "matched_skills": self._find_matched_skills(role_data, user_skills),
            "missing_skills": self._find_missing_skills(role_data, user_skills),
            "experience_level": self._determine_experience_level(role_data, user_profile),
            "recommendation": self._generate_recommendation(match_score, role_name),
            "confidence": self._calculate_confidence(match_score, user_profile)
        }
    
    async def _match_role(self, role_name: str, role_data: Dict, 
                         user_profile: Dict, user_skills: List[str]) -> Dict:
        """Match user against a role"""
        match_score = self._calculate_match_score(role_data, user_skills, user_profile)
        
        # Only return if score is reasonable
        if match_score < 30:
            return None
        
        return {
            "role": role_name,
            "match_score": match_score,
            "description": role_data.get("description", "")[:100] + "...",
            "matched_skills": self._find_matched_skills(role_data, user_skills)[:3],
            "recommendation": "Potential alternative career path"
        }
    
    def _calculate_match_score(self, role_data: Dict, user_skills: List[str], 
                              user_profile: Dict) -> float:
        """Calculate match score between user and role"""
        required_skills = [s.lower() for s in role_data.get("required_skills", [])]
        
        if not required_skills:
            return 50.0  # Neutral score if no requirements specified
        
        # Skill matching
        matched_count = 0
        for req_skill in required_skills:
            # Check for exact or partial matches
            for user_skill in user_skills:
                if req_skill in user_skill or user_skill in req_skill:
                    matched_count += 1
                    break
        
        skill_score = (matched_count / len(required_skills)) * 100
        
        # Experience adjustment
        experience_factor = self._calculate_experience_factor(role_data, user_profile)
        
        # Final score (70% skills, 30% experience)
        final_score = (skill_score * 0.7) + (experience_factor * 0.3)
        
        return min(max(final_score, 0), 100)
    
    def _find_matched_skills(self, role_data: Dict, user_skills: List[str]) -> List[str]:
        """Find which required skills the user has"""
        matched = []
        required_skills = [s.lower() for s in role_data.get("required_skills", [])]
        
        for req_skill in required_skills:
            for user_skill in user_skills:
                if req_skill in user_skill or user_skill in req_skill:
                    matched.append(req_skill)
                    break
        
        return matched
    
    def _find_missing_skills(self, role_data: Dict, user_skills: List[str]) -> List[str]:
        """Find which required skills the user is missing"""
        missing = []
        required_skills = [s.lower() for s in role_data.get("required_skills", [])]
        
        for req_skill in required_skills:
            found = False
            for user_skill in user_skills:
                if req_skill in user_skill or user_skill in req_skill:
                    found = True
                    break
            if not found:
                missing.append(req_skill)
        
        return missing[:5]  # Return top 5 missing skills
    
    def _determine_experience_level(self, role_data: Dict, user_profile: Dict) -> str:
        """Determine appropriate experience level for user"""
        experience_years = self._estimate_experience_years(user_profile)
        experience_levels = role_data.get("experience_levels", {})
        
        if not experience_levels:
            return "not_specified"
        
        # Simple logic - can be enhanced
        if experience_years >= 7:
            return "senior"
        elif experience_years >= 3:
            return "mid"
        else:
            return "junior"
    
    def _estimate_experience_years(self, user_profile: Dict) -> int:
        """Estimate total years of experience"""
        experiences = user_profile.get("experience", [])
        
        if not experiences:
            return 0
        
        # Simple estimation - one entry = 2 years
        return min(len(experiences) * 2, 10)
    
    def _generate_recommendation(self, match_score: float, role_name: str) -> str:
        """Generate recommendation based on match score"""
        if match_score >= 80:
            return f"Excellent match for {role_name}! Strong alignment with requirements."
        elif match_score >= 60:
            return f"Good match for {role_name}. Some skill development needed."
        elif match_score >= 40:
            return f"Moderate match for {role_name}. Significant skill development needed."
        else:
            return f"Limited match for {role_name}. Consider alternative roles or major skill development."
    
    def _calculate_confidence(self, match_score: float, user_profile: Dict) -> str:
        """Calculate confidence level for match"""
        if match_score >= 70 and len(user_profile.get("skills", [])) >= 5:
            return "high"
        elif match_score >= 50:
            return "medium"
        else:
            return "low"
    
    def _calculate_experience_factor(self, role_data: Dict, user_profile: Dict) -> float:
        """Calculate experience match factor"""
        estimated_years = self._estimate_experience_years(user_profile)
        
        # Default factor if no experience levels specified
        if "experience_levels" not in role_data:
            return 50.0
        
        # Simple scoring based on estimated years
        if estimated_years >= 5:
            return 80.0
        elif estimated_years >= 2:
            return 60.0
        else:
            return 40.0
    
    def _assess_match_quality(self, matches: List[Dict]) -> Dict:
        """Assess overall match quality"""
        if not matches:
            return {"overall": "poor", "message": "No suitable matches found"}
        
        top_score = matches[0]["match_score"] if matches else 0
        
        if top_score >= 80:
            return {"overall": "excellent", "message": "Strong matches available"}
        elif top_score >= 60:
            return {"overall": "good", "message": "Good potential matches"}
        elif top_score >= 40:
            return {"overall": "fair", "message": "Some matches with development needed"}
        else:
            return {"overall": "poor", "message": "Limited matches, consider skill development"}