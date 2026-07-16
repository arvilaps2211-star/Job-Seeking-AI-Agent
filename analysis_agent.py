"""
Analysis Agent - Dynamic reasoning and context analysis
Responsibility: Think, analyze, plan next steps
"""
import logging
from typing import Dict, Any, List
from datetime import datetime

logger = logging.getLogger(__name__)

class AnalysisAgent:
    def __init__(self, memory_manager):
        self.memory = memory_manager
    
    async def analyze(self, user_id: str, message: str, 
                     user_profile: Dict, intent_data: Dict) -> Dict:
        """
        Analyze user request and generate insights
        
        Args:
            user_id: User identifier
            message: Original message
            user_profile: User profile from profile_agent
            intent_data: Intent analysis
        
        Returns:
            Analysis result with insights and reasoning
        """
        logger.info(f"Analysis agent analyzing request for user {user_id}")
        
        # Step 1: Context understanding
        context = await self._understand_context(message, user_profile, intent_data)
        
        # Step 2: Generate insights
        insights = await self._generate_insights(context, user_profile)
        
        # Step 3: Plan next steps
        next_steps = await self._plan_next_steps(context, insights)
        
        # Step 4: Assess urgency and priority
        assessment = await self._assess_situation(context, insights)
        
        result = {
            "analysis_id": f"analysis_{user_id}_{datetime.now().timestamp()}",
            "timestamp": datetime.now().isoformat(),
            "context": context,
            "insights": insights,
            "next_steps": next_steps,
            "assessment": assessment,
            "reasoning": self._generate_reasoning(context, insights),
            "confidence_score": self._calculate_confidence(context, user_profile)
        }
        
        logger.info(f"Analysis complete: {len(insights)} insights generated")
        return result
    
    async def _understand_context(self, message: str, profile: Dict, 
                                 intent_data: Dict) -> Dict:
        """Understand the context of the user's request"""
        context = {
            "original_message": message,
            "intent": intent_data.get("primary_intent", "general_query"),
            "detected_entities": intent_data.get("entities", {}),
            "user_state": self._assess_user_state(profile),
            "conversation_history": await self.memory.get_conversation_history(
                profile.get("user_id"), limit=5
            ),
            "time_context": {
                "time_of_day": datetime.now().hour,
                "day_of_week": datetime.now().weekday(),
                "seasonal_factors": self._get_seasonal_factors()
            }
        }
        
        # Add profile context
        if profile:
            context["profile_summary"] = {
                "has_skills": len(profile.get("skills", [])) > 0,
                "has_experience": len(profile.get("experience", [])) > 0,
                "has_preferences": bool(profile.get("preferences", {})),
                "target_role": profile.get("preferences", {}).get("target_role", "")
            }
        
        return context
    
    async def _generate_insights(self, context: Dict, profile: Dict) -> List[Dict]:
        """Generate intelligent insights based on context"""
        insights = []
        
        # Insight 1: User needs assessment
        needs = self._assess_user_needs(context, profile)
        insights.append({
            "type": "needs_assessment",
            "content": needs,
            "priority": "high" if "urgent" in needs else "medium"
        })
        
        # Insight 2: Skill gap analysis
        if profile.get("skills") and context.get("intent") in ["job_search", "skill_development"]:
            skill_gaps = self._analyze_skill_gaps(profile, context)
            if skill_gaps:
                insights.append({
                    "type": "skill_gaps",
                    "content": skill_gaps,
                    "priority": "medium"
                })
        
        # Insight 3: Opportunity timing
        timing_insight = self._analyze_timing(context, profile)
        insights.append({
            "type": "timing",
            "content": timing_insight,
            "priority": "low"
        })
        
        # Insight 4: Resource recommendations
        resources = self._recommend_resources(context, profile)
        insights.append({
            "type": "resources",
            "content": resources,
            "priority": "medium"
        })
        
        return insights
    
    async def _plan_next_steps(self, context: Dict, insights: List[Dict]) -> List[Dict]:
        """Plan logical next steps"""
        steps = []
        
        # Always start with understanding confirmation
        steps.append({
            "step": 1,
            "action": "confirm_understanding",
            "description": "Confirm understanding of user's request",
            "estimated_time": "1 minute",
            "required": True
        })
        
        # Add steps based on insights
        for insight in insights:
            if insight["type"] == "skill_gaps":
                steps.append({
                    "step": len(steps) + 1,
                    "action": "address_skill_gaps",
                    "description": "Create skill development plan",
                    "estimated_time": "5 minutes",
                    "required": insight.get("priority") in ["high", "medium"]
                })
        
        # Add job search steps if relevant
        if context.get("intent") in ["job_search", "career_advice"]:
            steps.append({
                "step": len(steps) + 1,
                "action": "job_matching",
                "description": "Find matching job opportunities",
                "estimated_time": "3 minutes",
                "required": True
            })
        
        return steps
    
    async def _assess_situation(self, context: Dict, insights: List[Dict]) -> Dict:
        """Assess overall situation and urgency"""
        urgency_score = 0
        factors = []
        
        # Time-based urgency
        if context.get("time_context", {}).get("time_of_day", 12) in [9, 10, 14, 15]:
            urgency_score += 1
            factors.append("Business hours - higher responsiveness expected")
        
        # Intent-based urgency
        intent = context.get("intent", "")
        if intent in ["job_search", "interview_prep"]:
            urgency_score += 2
            factors.append(f"User intent '{intent}' indicates higher urgency")
        
        # Profile completeness
        if not context.get("profile_summary", {}).get("has_preferences", False):
            urgency_score += 1
            factors.append("Incomplete profile - need to gather preferences")
        
        return {
            "urgency_score": min(urgency_score, 5),  # Scale 0-5
            "urgency_level": self._score_to_level(urgency_score),
            "factors": factors,
            "recommended_response_time": self._get_response_time(urgency_score)
        }
    
    def _assess_user_state(self, profile: Dict) -> str:
        """Assess user's current state"""
        if not profile.get("preferences", {}).get("target_role"):
            return "exploratory"
        elif len(profile.get("skills", [])) < 3:
            return "skill_development"
        elif len(profile.get("experience", [])) == 0:
            return "entry_level"
        else:
            return "ready_for_opportunities"
    
    def _assess_user_needs(self, context: Dict, profile: Dict) -> str:
        """Assess user's primary needs"""
        intent = context.get("intent", "")
        
        if intent == "job_search":
            if not profile.get("preferences", {}).get("target_role"):
                return "Need to define target role before job search"
            elif len(profile.get("skills", [])) < 5:
                return "Consider skill development before applying"
            else:
                return "Ready for job matching and application preparation"
        elif intent == "skill_development":
            return "Skill gap analysis and learning plan needed"
        elif intent == "resume_help":
            return "Resume optimization and tailoring required"
        else:
            return "General career guidance and planning"
    
    def _analyze_skill_gaps(self, profile: Dict, context: Dict) -> List[str]:
        """Analyze potential skill gaps"""
        gaps = []
        
        # Basic skills everyone should have
        basic_skills = ["communication", "problem solving", "teamwork"]
        user_skills = [s.get("name", "").lower() for s in profile.get("skills", [])]
        
        for skill in basic_skills:
            if skill not in user_skills:
                gaps.append(f"Basic skill: {skill}")
        
        # Role-specific gaps
        target_role = profile.get("preferences", {}).get("target_role", "").lower()
        
        if "software" in target_role or "developer" in target_role:
            required = ["programming", "git", "testing"]
            for skill in required:
                if skill not in user_skills:
                    gaps.append(f"Tech role skill: {skill}")
        
        return gaps[:5]  # Return top 5 gaps
    
    def _analyze_timing(self, context: Dict, profile: Dict) -> str:
        """Analyze timing factors"""
        month = datetime.now().month
        
        # Hiring season analysis
        if month in [1, 2, 9, 10]:  # Jan-Feb, Sep-Oct are peak hiring
            return "Good timing - peak hiring season"
        elif month in [11, 12]:  # Nov-Dec slower
            return "Prepare now for January opportunities"
        else:
            return "Steady hiring period - good time to apply"
    
    def _recommend_resources(self, context: Dict, profile: Dict) -> List[str]:
        """Recommend resources based on context"""
        resources = []
        intent = context.get("intent", "")
        
        if intent == "job_search":
            resources.extend(["LinkedIn Jobs", "Indeed", "Company career pages"])
        if intent == "skill_development":
            resources.extend(["Coursera", "Udemy", "freeCodeCamp"])
        if intent == "resume_help":
            resources.extend(["Resume templates", "ATS optimization guides"])
        
        return resources
    
    def _generate_reasoning(self, context: Dict, insights: List[Dict]) -> str:
        """Generate human-readable reasoning"""
        reasoning_parts = []
        
        for insight in insights:
            if insight["type"] == "needs_assessment":
                reasoning_parts.append(f"Primary need identified: {insight['content']}")
            elif insight["type"] == "skill_gaps":
                if insight["content"]:
                    reasoning_parts.append(f"Skill gaps detected: {len(insight['content'])} areas to improve")
        
        if not reasoning_parts:
            reasoning_parts.append("Analyzing request to provide personalized guidance")
        
        return " • ".join(reasoning_parts)
    
    def _calculate_confidence(self, context: Dict, profile: Dict) -> float:
        """Calculate confidence score for analysis"""
        score = 0.7  # Base confidence
        
        # Increase based on profile completeness
        if profile.get("preferences", {}).get("target_role"):
            score += 0.1
        if len(profile.get("skills", [])) >= 3:
            score += 0.1
        if len(profile.get("experience", [])) >= 1:
            score += 0.1
        
        return min(score, 0.95)  # Cap at 95%
    
    def _get_seasonal_factors(self) -> List[str]:
        """Get seasonal factors for analysis"""
        month = datetime.now().month
        factors = []
        
        if month in [12, 1]:
            factors.append("Year-end hiring slowdown")
        if month in [5, 6]:
            factors.append("Graduation season - increased competition")
        
        return factors
    
    def _score_to_level(self, score: int) -> str:
        """Convert urgency score to level"""
        if score >= 4:
            return "high"
        elif score >= 2:
            return "medium"
        else:
            return "low"
    
    def _get_response_time(self, score: int) -> str:
        """Get recommended response time based on urgency"""
        if score >= 4:
            return "immediate"
        elif score >= 2:
            return "within 1 hour"
        else:
            return "within 24 hours"