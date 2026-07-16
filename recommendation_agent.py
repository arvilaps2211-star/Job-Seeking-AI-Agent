"""
Recommendation Agent - Decides next actions and strategies
Responsibility: Make decisions about what to do next
"""
import logging
from typing import Dict, List, Any
from datetime import datetime
from enum import Enum

logger = logging.getLogger(__name__)

class ActionType(Enum):
    JOB_APPLICATION = "job_application"
    SKILL_DEVELOPMENT = "skill_development"
    PROFILE_IMPROVEMENT = "profile_improvement"
    NETWORKING = "networking"
    RESEARCH = "research"
    WAIT = "wait"

class RecommendationAgent:
    def __init__(self, memory_manager):
        self.memory = memory_manager
    
    async def decide(self, user_profile: Dict, matching_result: Dict, 
                    analysis_result: Dict) -> Dict:
        """
        Decide on next actions based on all available data
        
        Args:
            user_profile: User profile from profile_agent
            matching_result: Job matches from matching_agent
            analysis_result: Analysis from analysis_agent
        
        Returns:
            Recommendation with actions and priorities
        """
        logger.info(f"Making recommendations for user {user_profile.get('user_id')}")
        
        # Step 1: Assess current situation
        situation = await self._assess_situation(user_profile, matching_result, analysis_result)
        
        # Step 2: Generate possible actions
        possible_actions = await self._generate_possible_actions(situation)
        
        # Step 3: Evaluate and prioritize actions
        prioritized_actions = await self._prioritize_actions(possible_actions, situation)
        
        # Step 4: Create detailed recommendations
        recommendations = await self._create_recommendations(prioritized_actions, situation)
        
        # Step 5: Prepare execution plan
        execution_plan = await self._prepare_execution_plan(recommendations, user_profile)
        
        result = {
            "recommendation_id": f"rec_{user_profile.get('user_id')}_{datetime.now().timestamp()}",
            "timestamp": datetime.now().isoformat(),
            "situation_assessment": situation,
            "recommended_actions": recommendations,
            "execution_plan": execution_plan,
            "success_probability": self._calculate_success_probability(situation, recommendations),
            "reasoning": self._generate_decision_reasoning(situation, recommendations),
            "requires_user_approval": True  # Core principle: assisted automation
        }
        
        logger.info(f"Recommendations ready: {len(recommendations)} actions")
        return result
    
    async def _assess_situation(self, user_profile: Dict, 
                               matching_result: Dict, 
                               analysis_result: Dict) -> Dict:
        """Assess the current situation comprehensively"""
        situation = {
            "user_readiness": self._assess_user_readiness(user_profile),
            "market_opportunity": self._assess_market_opportunity(matching_result),
            "urgency_level": analysis_result.get("assessment", {}).get("urgency_level", "low"),
            "skill_gaps": analysis_result.get("insights", []),
            "timing_factors": analysis_result.get("context", {}).get("time_context", {}),
            "constraints": self._identify_constraints(user_profile)
        }
        
        # Overall situation score
        situation["score"] = self._calculate_situation_score(situation)
        situation["phase"] = self._determine_phase(situation)
        
        return situation
    
    async def _generate_possible_actions(self, situation: Dict) -> List[Dict]:
        """Generate all possible actions for the situation"""
        actions = []
        phase = situation.get("phase", "preparation")
        
        # Phase-based actions
        if phase == "preparation":
            actions.extend([
                {
                    "type": ActionType.PROFILE_IMPROVEMENT.value,
                    "description": "Complete profile with skills and experience",
                    "estimated_effort": "low",
                    "impact": "high",
                    "prerequisites": []
                },
                {
                    "type": ActionType.SKILL_DEVELOPMENT.value,
                    "description": "Learn key skills for target roles",
                    "estimated_effort": "high",
                    "impact": "high",
                    "prerequisites": ["target_role_defined"]
                }
            ])
        
        if phase in ["preparation", "ready"]:
            actions.extend([
                {
                    "type": ActionType.RESEARCH.value,
                    "description": "Research companies and roles",
                    "estimated_effort": "medium",
                    "impact": "medium",
                    "prerequisites": []
                },
                {
                    "type": ActionType.NETWORKING.value,
                    "description": "Connect with professionals in target industry",
                    "estimated_effort": "medium",
                    "impact": "medium",
                    "prerequisites": ["basic_profile"]
                }
            ])
        
        if phase == "ready":
            actions.append({
                "type": ActionType.JOB_APPLICATION.value,
                "description": "Apply to matched job opportunities",
                "estimated_effort": "medium",
                "impact": "high",
                "prerequisites": ["complete_profile", "adequate_skills", "resume_ready"]
            })
        
        # Always include waiting as an option
        actions.append({
            "type": ActionType.WAIT.value,
            "description": "Wait and prepare more before taking action",
            "estimated_effort": "low",
            "impact": "low",
            "prerequisites": []
        })
        
        return actions
    
    async def _prioritize_actions(self, actions: List[Dict], situation: Dict) -> List[Dict]:
        """Prioritize actions based on situation"""
        prioritized = []
        
        for action in actions:
            # Calculate priority score
            score = self._calculate_action_score(action, situation)
            
            # Check prerequisites
            prerequisites_met = self._check_prerequisites(action, situation)
            
            prioritized.append({
                **action,
                "priority_score": score,
                "prerequisites_met": prerequisites_met,
                "feasibility": self._assess_feasibility(action, situation)
            })
        
        # Sort by priority score and feasibility
        prioritized.sort(
            key=lambda x: (
                x["priority_score"] * (1 if x["prerequisites_met"] else 0.3),
                x.get("feasibility", 0)
            ),
            reverse=True
        )
        
        return prioritized
    
    async def _create_recommendations(self, prioritized_actions: List[Dict], 
                                     situation: Dict) -> List[Dict]:
        """Create detailed recommendations from prioritized actions"""
        recommendations = []
        
        for i, action in enumerate(prioritized_actions[:3]):  # Top 3 actions
            if not action["prerequisites_met"]:
                # Create prerequisite action instead
                prereq_rec = self._create_prerequisite_recommendation(action, situation)
                if prereq_rec:
                    recommendations.append(prereq_rec)
                continue
            
            recommendation = {
                "id": f"action_{i+1}",
                "type": action["type"],
                "title": self._generate_action_title(action["type"]),
                "description": action["description"],
                "detailed_steps": self._generate_detailed_steps(action, situation),
                "expected_outcome": self._generate_expected_outcome(action),
                "estimated_time": self._estimate_time(action, situation),
                "resources_needed": self._identify_resources(action),
                "success_metrics": self._define_success_metrics(action),
                "priority": self._score_to_priority(action["priority_score"]),
                "confidence": self._calculate_confidence(action, situation),
                "requires_approval": action["type"] != ActionType.WAIT.value
            }
            
            recommendations.append(recommendation)
        
        return recommendations
    
    async def _prepare_execution_plan(self, recommendations: List[Dict], 
                                     user_profile: Dict) -> Dict:
        """Prepare execution plan for recommendations"""
        if not recommendations:
            return {"status": "no_actions", "message": "No actionable recommendations"}
        
        # Create timeline
        timeline = []
        current_date = datetime.now()
        
        for i, rec in enumerate(recommendations):
            start_offset = i * 7  # Start each action a week apart
            timeline.append({
                "action_id": rec["id"],
                "action_type": rec["type"],
                "start_date": (current_date + timedelta(days=start_offset)).isoformat(),
                "duration": rec["estimated_time"],
                "milestones": self._create_milestones(rec)
            })
        
        return {
            "plan_id": f"plan_{user_profile.get('user_id')}_{datetime.now().timestamp()}",
            "user_id": user_profile.get("user_id"),
            "total_actions": len(recommendations),
            "timeline": timeline,
            "estimated_completion": (current_date + timedelta(days=len(recommendations) * 7)).isoformat(),
            "success_criteria": self._define_plan_success_criteria(recommendations),
            "flexibility_rules": self._create_flexibility_rules()
        }
    
    def _assess_user_readiness(self, user_profile: Dict) -> Dict:
        """Assess user's readiness for job search"""
        readiness = {
            "profile_completeness": self._calculate_profile_completeness(user_profile),
            "skill_level": self._assess_skill_level(user_profile),
            "experience_level": self._assess_experience_level(user_profile),
            "clarity_of_goals": self._assess_goal_clarity(user_profile)
        }
        
        readiness["overall_score"] = sum([
            readiness["profile_completeness"] * 0.3,
            readiness["skill_level"] * 0.3,
            readiness["experience_level"] * 0.2,
            readiness["clarity_of_goals"] * 0.2
        ])
        
        readiness["readiness_level"] = self._score_to_readiness_level(readiness["overall_score"])
        
        return readiness
    
    def _assess_market_opportunity(self, matching_result: Dict) -> Dict:
        """Assess current market opportunities"""
        top_matches = matching_result.get("top_matches", [])
        
        if not top_matches:
            return {"availability": "low", "competition": "unknown", "trend": "stable"}
        
        avg_score = sum(m.get("match_score", 0) for m in top_matches) / len(top_matches)
        
        return {
            "availability": "high" if avg_score >= 60 else "medium" if avg_score >= 40 else "low",
            "competition": self._estimate_competition_level(top_matches),
            "trend": self._assess_market_trend(),
            "best_match_score": max(m.get("match_score", 0) for m in top_matches),
            "suitable_roles": [m.get("role") for m in top_matches[:3]]
        }
    
    def _identify_constraints(self, user_profile: Dict) -> List[str]:
        """Identify user constraints"""
        constraints = []
        
        preferences = user_profile.get("preferences", {})
        
        if preferences.get("location"):
            constraints.append(f"Location preference: {preferences['location']}")
        
        if preferences.get("remote_preference") == "remote_only":
            constraints.append("Remote work required")
        
        if len(user_profile.get("skills", [])) < 3:
            constraints.append("Limited skills listed")
        
        return constraints
    
    def _calculate_situation_score(self, situation: Dict) -> float:
        """Calculate overall situation score"""
        readiness = situation.get("user_readiness", {}).get("overall_score", 0)
        market = situation.get("market_opportunity", {}).get("availability", "low")
        urgency = situation.get("urgency_level", "low")
        
        market_score = {"high": 80, "medium": 60, "low": 40}.get(market, 50)
        urgency_score = {"high": 80, "medium": 60, "low": 40}.get(urgency, 50)
        
        return (readiness * 0.4) + (market_score * 0.3) + (urgency_score * 0.3)
    
    def _determine_phase(self, situation: Dict) -> str:
        """Determine current phase of job search"""
        score = situation.get("score", 0)
        readiness = situation.get("user_readiness", {}).get("readiness_level", "low")
        
        if score >= 70 and readiness == "high":
            return "ready"
        elif score >= 50:
            return "preparation"
        else:
            return "foundation"
    
    def _calculate_action_score(self, action: Dict, situation: Dict) -> float:
        """Calculate priority score for an action"""
        # Base score from action properties
        effort_scores = {"low": 80, "medium": 60, "high": 40}
        impact_scores = {"high": 100, "medium": 60, "low": 20}
        
        base_score = (
            effort_scores.get(action.get("estimated_effort", "medium"), 50) * 0.4 +
            impact_scores.get(action.get("impact", "medium"), 50) * 0.6
        )
        
        # Adjust based on situation
        situation_score = situation.get("score", 50)
        phase = situation.get("phase", "foundation")
        
        # Phase-based adjustment
        phase_adjustment = {
            "foundation": {"profile_improvement": 30, "skill_development": 20},
            "preparation": {"research": 20, "networking": 15},
            "ready": {"job_application": 30}
        }.get(phase, {}).get(action["type"], 0)
        
        return min(base_score + phase_adjustment, 100)
    
    def _check_prerequisites(self, action: Dict, situation: Dict) -> bool:
        """Check if action prerequisites are met"""
        prereqs = action.get("prerequisites", [])
        
        if not prereqs:
            return True
        
        # Check each prerequisite
        for prereq in prereqs:
            if prereq == "target_role_defined":
                # This would check if user has target role defined
                continue
            elif prereq == "basic_profile":
                # Check profile completeness
                readiness = situation.get("user_readiness", {})
                if readiness.get("profile_completeness", 0) < 50:
                    return False
            elif prereq == "complete_profile":
                if readiness.get("profile_completeness", 0) < 80:
                    return False
            elif prereq == "adequate_skills":
                if readiness.get("skill_level", 0) < 60:
                    return False
        
        return True
    
    def _assess_feasibility(self, action: Dict, situation: Dict) -> float:
        """Assess feasibility of action (0-100)"""
        # Simplified feasibility assessment
        constraints = len(situation.get("constraints", []))
        
        feasibility = 100 - (constraints * 10)
        
        # Adjust based on action type
        if action["type"] == ActionType.JOB_APPLICATION.value:
            market = situation.get("market_opportunity", {}).get("availability", "low")
            if market == "low":
                feasibility -= 30
        
        return max(feasibility, 0)
    
    def _create_prerequisite_recommendation(self, action: Dict, situation: Dict) -> Dict:
        """Create recommendation for missing prerequisites"""
        if not action.get("prerequisites"):
            return None
        
        prereq = action["prerequisites"][0]  # First missing prerequisite
        
        if prereq == "target_role_defined":
            return {
                "id": "prereq_1",
                "type": "profile_improvement",
                "title": "Define Target Role",
                "description": "Choose a specific job role to focus your search",
                "detailed_steps": [
                    "1. Research different roles in your field",
                    "2. Consider your skills and interests",
                    "3. Select 1-2 target roles to focus on"
                ],
                "expected_outcome": "Clear target role defined in profile",
                "estimated_time": "2-3 hours",
                "priority": "high",
                "confidence": "high"
            }
        
        return None
    
    def _generate_action_title(self, action_type: str) -> str:
        """Generate human-readable action title"""
        titles = {
            ActionType.JOB_APPLICATION.value: "Prepare Job Application",
            ActionType.SKILL_DEVELOPMENT.value: "Develop Key Skills",
            ActionType.PROFILE_IMPROVEMENT.value: "Improve Your Profile",
            ActionType.NETWORKING.value: "Expand Professional Network",
            ActionType.RESEARCH.value: "Research Opportunities",
            ActionType.WAIT.value: "Strategic Waiting Period"
        }
        return titles.get(action_type, "Take Action")
    
    def _generate_detailed_steps(self, action: Dict, situation: Dict) -> List[str]:
        """Generate detailed steps for action"""
        if action["type"] == ActionType.JOB_APPLICATION.value:
            return [
                "1. Review matched job opportunities",
                "2. Tailor resume for each application",
                "3. Write personalized cover letters",
                "4. Prepare for potential interviews",
                "5. Submit applications with tracking"
            ]
        elif action["type"] == ActionType.SKILL_DEVELOPMENT.value:
            return [
                "1. Identify 2-3 key skills to develop",
                "2. Find learning resources (courses, tutorials)",
                "3. Set weekly learning schedule",
                "4. Practice with projects",
                "5. Track progress and adjust"
            ]
        else:
            return [
                "1. Review the recommendation details",
                "2. Gather necessary information",
                "3. Execute step by step",
                "4. Track progress",
                "5. Adjust as needed"
            ]
    
    def _generate_expected_outcome(self, action: Dict) -> str:
        """Generate expected outcome description"""
        if action["type"] == ActionType.JOB_APPLICATION.value:
            return "Submit 3-5 quality job applications with tailored materials"
        elif action["type"] == ActionType.SKILL_DEVELOPMENT.value:
            return "Develop proficiency in key skills within 4-6 weeks"
        elif action["type"] == ActionType.PROFILE_IMPROVEMENT.value:
            return "Complete and optimized professional profile"
        else:
            return "Progress toward career goals"
    
    def _estimate_time(self, action: Dict, situation: Dict) -> str:
        """Estimate time required for action"""
        if action["type"] == ActionType.JOB_APPLICATION.value:
            return "2-3 weeks"
        elif action["type"] == ActionType.SKILL_DEVELOPMENT.value:
            return "4-6 weeks"
        elif action["type"] in [ActionType.PROFILE_IMPROVEMENT.value, ActionType.RESEARCH.value]:
            return "1-2 weeks"
        else:
            return "1 week"
    
    def _identify_resources(self, action: Dict) -> List[str]:
        """Identify resources needed for action"""
        if action["type"] == ActionType.JOB_APPLICATION.value:
            return ["Resume template", "Cover letter guide", "Company research tools"]
        elif action["type"] == ActionType.SKILL_DEVELOPMENT.value:
            return ["Online courses", "Practice platforms", "Community forums"]
        elif action["type"] == ActionType.RESEARCH.value:
            return ["Industry reports", "Company websites", "Salary data"]
        else:
            return ["Time", "Focus", "Note-taking tool"]
    
    def _define_success_metrics(self, action: Dict) -> List[str]:
        """Define success metrics for action"""
        if action["type"] == ActionType.JOB_APPLICATION.value:
            return ["Applications submitted", "Interview invitations", "Response rate"]
        elif action["type"] == ActionType.SKILL_DEVELOPMENT.value:
            return ["Skills learned", "Projects completed", "Confidence level"]
        else:
            return ["Completion status", "Quality of output", "Learning achieved"]
    
    def _score_to_priority(self, score: float) -> str:
        """Convert score to priority level"""
        if score >= 80:
            return "high"
        elif score >= 60:
            return "medium"
        else:
            return "low"
    
    def _calculate_confidence(self, action: Dict, situation: Dict) -> str:
        """Calculate confidence level for recommendation"""
        feasibility = action.get("feasibility", 0)
        
        if feasibility >= 80:
            return "high"
        elif feasibility >= 60:
            return "medium"
        else:
            return "low"
    
    def _create_milestones(self, recommendation: Dict) -> List[Dict]:
        """Create milestones for the recommendation"""
        if recommendation["type"] == ActionType.JOB_APPLICATION.value:
            return [
                {"week": 1, "task": "Research and select target companies"},
                {"week": 1, "task": "Update resume and cover letter templates"},
                {"week": 2, "task": "Tailor materials for each application"},
                {"week": 2, "task": "Submit first round of applications"},
                {"week": 3, "task": "Follow up and prepare for responses"}
            ]
        else:
            return [
                {"week": 1, "task": "Setup and planning"},
                {"week": 2, "task": "Active execution"},
                {"week": 3, "task": "Review and adjust"},
                {"week": 4, "task": "Complete and evaluate"}
            ]
    
    def _define_plan_success_criteria(self, recommendations: List[Dict]) -> List[str]:
        """Define success criteria for the execution plan"""
        criteria = []
        
        for rec in recommendations:
            if rec["type"] == ActionType.JOB_APPLICATION.value:
                criteria.append("Submit quality applications to target companies")
            elif rec["type"] == ActionType.SKILL_DEVELOPMENT.value:
                criteria.append("Demonstrate improved skill proficiency")
        
        if not criteria:
            criteria = ["Make measurable progress toward career goals"]
        
        return criteria
    
    def _create_flexibility_rules(self) -> List[str]:
        """Create flexibility rules for the plan"""
        return [
            "Adjust timeline based on progress",
            "Modify approach if not seeing results",
            "Re-prioritize if new opportunities arise",
            "Take breaks to avoid burnout"
        ]
    
    def _calculate_success_probability(self, situation: Dict, 
                                      recommendations: List[Dict]) -> float:
        """Calculate overall success probability"""
        if not recommendations:
            return 0.0
        
        # Base on situation score
        situation_score = situation.get("score", 50)
        
        # Adjust based on recommendation quality
        rec_quality = sum(
            1 for r in recommendations 
            if r.get("priority") in ["high", "medium"] and r.get("confidence") in ["high", "medium"]
        ) / len(recommendations)
        
        return (situation_score * 0.6 + rec_quality * 100 * 0.4) / 100
    
    def _generate_decision_reasoning(self, situation: Dict, 
                                    recommendations: List[Dict]) -> str:
        """Generate human-readable reasoning for decisions"""
        phase = situation.get("phase", "foundation")
        top_rec = recommendations[0] if recommendations else None
        
        reasoning = []
        
        if phase == "foundation":
            reasoning.append("You're in the foundation phase - focus on building basics")
        elif phase == "preparation":
            reasoning.append("Preparation phase - getting ready for job search")
        elif phase == "ready":
            reasoning.append("Ready for action - time to apply for opportunities")
        
        if top_rec:
            reasoning.append(f"Top recommendation: {top_rec['title']}")
            reasoning.append(f"Reason: {top_rec['description']}")
        
        return " • ".join(reasoning)
    
    # Helper methods for readiness assessment
    def _calculate_profile_completeness(self, user_profile: Dict) -> float:
        """Calculate how complete the user profile is"""
        sections = ["skills", "experience", "education", "preferences"]
        completed = 0
        
        for section in sections:
            if user_profile.get(section):
                completed += 1
        
        return (completed / len(sections)) * 100
    
    def _assess_skill_level(self, user_profile: Dict) -> float:
        """Assess user's skill level"""
        skills = user_profile.get("skills", [])
        
        if not skills:
            return 30.0
        
        # Simple assessment based on number of skills
        skill_count = len(skills)
        
        if skill_count >= 10:
            return 90.0
        elif skill_count >= 7:
            return 70.0
        elif skill_count >= 5:
            return 60.0
        elif skill_count >= 3:
            return 50.0
        else:
            return 40.0
    
    def _assess_experience_level(self, user_profile: Dict) -> float:
        """Assess user's experience level"""
        experience = user_profile.get("experience", [])
        
        if not experience:
            return 30.0
        
        exp_count = len(experience)
        
        if exp_count >= 3:
            return 80.0
        elif exp_count >= 2:
            return 65.0
        elif exp_count >= 1:
            return 50.0
        else:
            return 40.0
    
    def _assess_goal_clarity(self, user_profile: Dict) -> float:
        """Assess clarity of user's goals"""
        preferences = user_profile.get("preferences", {})
        
        clarity_score = 0
        
        if preferences.get("target_role"):
            clarity_score += 30
        if preferences.get("location"):
            clarity_score += 20
        if preferences.get("job_type"):
            clarity_score += 15
        if user_profile.get("goals"):
            clarity_score += 35
        
        return min(clarity_score, 100)
    
    def _score_to_readiness_level(self, score: float) -> str:
        """Convert readiness score to level"""
        if score >= 80:
            return "high"
        elif score >= 60:
            return "medium"
        elif score >= 40:
            return "low"
        else:
            return "very_low"
    
    def _estimate_competition_level(self, matches: List[Dict]) -> str:
        """Estimate competition level for matched roles"""
        if not matches:
            return "unknown"
        
        avg_score = sum(m.get("match_score", 0) for m in matches) / len(matches)
        
        # Higher match scores might indicate more competition
        if avg_score >= 70:
            return "high"
        elif avg_score >= 50:
            return "medium"
        else:
            return "low"
    
    def _assess_market_trend(self) -> str:
        """Assess current market trend (simplified)"""
        # In production, this would use real market data
        month = datetime.now().month
        
        if month in [1, 2, 9, 10]:
            return "growing"
        elif month in [11, 12]:
            return "slowing"
        else:
            return "stable"