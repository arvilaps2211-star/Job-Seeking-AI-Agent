"""
Roadmap Agent - Creates actionable skill development plans
Responsibility: Generate learning roadmaps for skill gaps
"""
import logging
from typing import Dict, List, Any
from datetime import datetime, timedelta

logger = logging.getLogger(__name__)

class RoadmapAgent:
    def __init__(self, memory_manager):
        self.memory = memory_manager
    
    async def create_roadmap(self, user_profile: Dict, matching_result: Dict, 
                            recommendation: Dict) -> Dict:
        """
        Create skill development roadmap based on gaps
        
        Args:
            user_profile: User profile from profile_agent
            matching_result: Job matches from matching_agent
            recommendation: Recommendations from recommendation_agent
        
        Returns:
            Detailed learning roadmap
        """
        logger.info(f"Creating roadmap for user {user_profile.get('user_id')}")
        
        # Step 1: Analyze skill gaps
        skill_gaps = await self._analyze_skill_gaps(user_profile, matching_result)
        
        if not skill_gaps:
            return {
                "roadmap_id": f"roadmap_{user_profile.get('user_id')}_{datetime.now().timestamp()}",
                "timestamp": datetime.now().isoformat(),
                "status": "no_gaps",
                "message": "No significant skill gaps identified",
                "user_profile_summary": self._create_profile_summary(user_profile)
            }
        
        # Step 2: Prioritize skill gaps
        prioritized_gaps = await self._prioritize_gaps(skill_gaps, matching_result)
        
        # Step 3: Create learning plan
        learning_plan = await self._create_learning_plan(prioritized_gaps, user_profile)
        
        # Step 4: Generate timeline
        timeline = await self._generate_timeline(learning_plan, user_profile)
        
        # Step 5: Prepare resources
        resources = await self._prepare_resources(prioritized_gaps)
        
        roadmap = {
            "roadmap_id": f"roadmap_{user_profile.get('user_id')}_{datetime.now().timestamp()}",
            "timestamp": datetime.now().isoformat(),
            "status": "active",
            "user_id": user_profile.get("user_id"),
            "skill_gaps_analysis": skill_gaps,
            "prioritized_gaps": prioritized_gaps,
            "learning_plan": learning_plan,
            "timeline": timeline,
            "resources": resources,
            "success_metrics": self._define_success_metrics(prioritized_gaps),
            "estimated_completion": self._calculate_completion_date(timeline),
            "flexibility_notes": self._create_flexibility_notes(),
            "next_steps": self._generate_next_steps()
        }
        
        logger.info(f"Roadmap created with {len(prioritized_gaps)} skill gaps to address")
        return roadmap
    
    async def _analyze_skill_gaps(self, user_profile: Dict, 
                                 matching_result: Dict) -> List[Dict]:
        """Analyze skill gaps between user profile and job requirements"""
        gaps = []
        
        # Get user skills
        user_skills = [s.get("name", "").lower() for s in user_profile.get("skills", [])]
        
        # Analyze top job matches
        top_matches = matching_result.get("top_matches", [])
        
        for match in top_matches[:2]:  # Analyze top 2 matches
            required_skills = match.get("required_skills", [])
            missing_skills = match.get("missing_skills", [])
            
            for skill in missing_skills:
                if not any(skill.lower() in us or us in skill.lower() for us in user_skills):
                    gaps.append({
                        "skill": skill,
                        "source_role": match.get("role"),
                        "match_score_impact": match.get("match_score", 0),
                        "priority": self._assess_skill_priority(skill, match),
                        "category": self._categorize_skill(skill),
                        "estimated_learning_time": self._estimate_learning_time(skill)
                    })
        
        # Remove duplicates
        unique_gaps = []
        seen_skills = set()
        
        for gap in gaps:
            skill_lower = gap["skill"].lower()
            if skill_lower not in seen_skills:
                seen_skills.add(skill_lower)
                unique_gaps.append(gap)
        
        return unique_gaps
    
    async def _prioritize_gaps(self, skill_gaps: List[Dict], 
                              matching_result: Dict) -> List[Dict]:
        """Prioritize skill gaps based on importance"""
        prioritized = []
        
        for gap in skill_gaps:
            # Calculate priority score
            score = self._calculate_gap_priority_score(gap, matching_result)
            
            prioritized.append({
                **gap,
                "priority_score": score,
                "priority_level": self._score_to_priority_level(score)
            })
        
        # Sort by priority score
        prioritized.sort(key=lambda x: x["priority_score"], reverse=True)
        
        return prioritized[:5]  # Return top 5 prioritized gaps
    
    async def _create_learning_plan(self, prioritized_gaps: List[Dict], 
                                   user_profile: Dict) -> Dict:
        """Create detailed learning plan"""
        learning_modules = []
        
        for i, gap in enumerate(prioritized_gaps, 1):
            module = {
                "module_id": f"module_{i}",
                "skill": gap["skill"],
                "priority": gap["priority_level"],
                "learning_objectives": self._create_learning_objectives(gap),
                "learning_path": self._create_learning_path(gap),
                "practice_exercises": self._create_practice_exercises(gap),
                "assessment_criteria": self._create_assessment_criteria(gap),
                "estimated_hours": gap["estimated_learning_time"],
                "prerequisites": self._identify_prerequisites(gap, user_profile)
            }
            learning_modules.append(module)
        
        return {
            "total_modules": len(learning_modules),
            "total_hours": sum(m["estimated_hours"] for m in learning_modules),
            "learning_modules": learning_modules,
            "learning_strategy": self._determine_learning_strategy(user_profile),
            "pace_recommendation": self._recommend_pace(user_profile)
        }
    
    async def _generate_timeline(self, learning_plan: Dict, 
                                user_profile: Dict) -> Dict:
        """Generate timeline for learning plan"""
        total_hours = learning_plan.get("total_hours", 0)
        pace = learning_plan.get("pace_recommendation", {}).get("weekly_hours", 5)
        
        # Calculate weeks needed
        weeks_needed = max(1, round(total_hours / pace))
        
        # Create weekly schedule
        weekly_schedule = []
        current_date = datetime.now().date()
        
        week_offset = 0
        hours_allocated = 0
        
        for module in learning_plan.get("learning_modules", []):
            module_hours = module["estimated_hours"]
            module_weeks = max(1, round(module_hours / pace))
            
            for week in range(module_weeks):
                week_start = current_date + timedelta(weeks=week_offset)
                week_end = week_start + timedelta(days=6)
                
                week_hours = min(pace, module_hours - (week * pace))
                hours_allocated += week_hours
                
                weekly_schedule.append({
                    "week_number": week_offset + 1,
                    "start_date": week_start.isoformat(),
                    "end_date": week_end.isoformat(),
                    "focus_skill": module["skill"],
                    "weekly_hours": week_hours,
                    "learning_activities": self._plan_weekly_activities(module, week + 1, module_weeks)
                })
                
                week_offset += 1
        
        return {
            "total_weeks": weeks_needed,
            "total_hours": total_hours,
            "weekly_pace_hours": pace,
            "start_date": current_date.isoformat(),
            "estimated_end_date": (current_date + timedelta(weeks=weeks_needed)).isoformat(),
            "weekly_schedule": weekly_schedule,
            "milestones": self._create_timeline_milestones(learning_plan, weeks_needed)
        }
    
    async def _prepare_resources(self, prioritized_gaps: List[Dict]) -> Dict:
        """Prepare learning resources for skill gaps"""
        resources = {
            "online_courses": [],
            "books": [],
            "tutorials": [],
            "practice_platforms": [],
            "communities": []
        }
        
        for gap in prioritized_gaps:
            skill = gap["skill"].lower()
            
            # Add resources based on skill type
            if "python" in skill:
                resources["online_courses"].append("Python for Everybody (Coursera)")
                resources["tutorials"].append("Real Python Tutorials")
                resources["practice_platforms"].append("LeetCode Python exercises")
            
            if "javascript" in skill:
                resources["online_courses"].append("JavaScript: The Complete Guide (Udemy)")
                resources["tutorials"].append("MDN JavaScript Guide")
                resources["practice_platforms"].append("CodeWars JavaScript katas")
            
            if "data" in skill or "analysis" in skill:
                resources["online_courses"].append("Data Science Specialization (Coursera)")
                resources["books"].append("Python for Data Analysis")
                resources["practice_platforms"].append("Kaggle datasets")
            
            # Add general resources
            resources["online_courses"].append("LinkedIn Learning (various courses)")
            resources["communities"].append("Stack Overflow")
            resources["communities"].append("GitHub communities")
        
        # Remove duplicates
        for key in resources:
            resources[key] = list(dict.fromkeys(resources[key]))
        
        return resources
    
    async def execute_learning_step(self, action: Dict) -> Dict:
        """Execute a learning step from the roadmap"""
        step_data = action.get("data", {})
        
        return {
            "status": "prepared",
            "action_type": "learning_execution",
            "learning_materials": "Available in roadmap",
            "next_step": "Begin with first module",
            "tracking_available": True,
            "requires_confirmation": True
        }
    
    def _assess_skill_priority(self, skill: str, match: Dict) -> str:
        """Assess priority of a skill gap"""
        match_score = match.get("match_score", 0)
        
        if match_score >= 70:
            return "high"
        elif match_score >= 50:
            return "medium"
        else:
            return "low"
    
    def _categorize_skill(self, skill: str) -> str:
        """Categorize skill for learning path"""
        skill_lower = skill.lower()
        
        if any(term in skill_lower for term in ["python", "java", "javascript", "c++", "programming"]):
            return "programming"
        elif any(term in skill_lower for term in ["data", "analysis", "statistics", "machine learning"]):
            return "data_science"
        elif any(term in skill_lower for term in ["communication", "teamwork", "leadership", "management"]):
            return "soft_skills"
        elif any(term in skill_lower for term in ["aws", "azure", "cloud", "devops", "docker"]):
            return "cloud_devops"
        else:
            return "technical"
    
    def _estimate_learning_time(self, skill: str) -> int:
        """Estimate learning time in hours"""
        skill_lower = skill.lower()
        
        if any(term in skill_lower for term in ["python", "javascript", "java"]):
            return 40  # Comprehensive language learning
        elif any(term in skill_lower for term in ["react", "angular", "vue"]):
            return 30  # Framework learning
        elif any(term in skill_lower for term in ["aws", "docker", "kubernetes"]):
            return 25  # Tool/platform learning
        elif any(term in skill_lower for term in ["communication", "leadership"]):
            return 20  # Soft skills development
        else:
            return 15  # Default
    
    def _calculate_gap_priority_score(self, gap: Dict, matching_result: Dict) -> float:
        """Calculate priority score for a skill gap"""
        base_score = 50.0
        
        # Adjust based on match impact
        match_impact = gap.get("match_score_impact", 0)
        if match_impact >= 70:
            base_score += 30
        elif match_impact >= 50:
            base_score += 15
        
        # Adjust based on priority
        priority = gap.get("priority", "low")
        if priority == "high":
            base_score += 25
        elif priority == "medium":
            base_score += 10
        
        # Adjust based on learning time (shorter = higher priority)
        learning_time = gap.get("estimated_learning_time", 20)
        if learning_time <= 15:
            base_score += 10
        elif learning_time >= 30:
            base_score -= 10
        
        return min(max(base_score, 0), 100)
    
    def _score_to_priority_level(self, score: float) -> str:
        """Convert score to priority level"""
        if score >= 80:
            return "critical"
        elif score >= 65:
            return "high"
        elif score >= 50:
            return "medium"
        else:
            return "low"
    
    def _create_learning_objectives(self, gap: Dict) -> List[str]:
        """Create learning objectives for a skill"""
        skill = gap["skill"]
        
        return [
            f"Understand basic concepts of {skill}",
            f"Apply {skill} in practical exercises",
            f"Build small project using {skill}",
            f"Troubleshoot common {skill} issues",
            f"Confidently discuss {skill} in interviews"
        ]
    
    def _create_learning_path(self, gap: Dict) -> List[Dict]:
        """Create step-by-step learning path for a skill"""
        skill = gap["skill"]
        category = gap["category"]
        
        if category == "programming":
            return [
                {"step": 1, "activity": "Watch introductory tutorials", "duration": "2 hours"},
                {"step": 2, "activity": "Complete basic exercises", "duration": "4 hours"},
                {"step": 3, "activity": "Build small practice project", "duration": "8 hours"},
                {"step": 4, "activity": "Learn best practices", "duration": "3 hours"},
                {"step": 5, "activity": "Review and refine", "duration": "3 hours"}
            ]
        elif category == "soft_skills":
            return [
                {"step": 1, "activity": "Study theory and principles", "duration": "3 hours"},
                {"step": 2, "activity": "Watch example scenarios", "duration": "2 hours"},
                {"step": 3, "activity": "Practice with exercises", "duration": "5 hours"},
                {"step": 4, "activity": "Get feedback", "duration": "4 hours"},
                {"step": 5, "activity": "Apply in real situations", "duration": "6 hours"}
            ]
        else:
            return [
                {"step": 1, "activity": "Learn fundamentals", "duration": "3 hours"},
                {"step": 2, "activity": "Hands-on practice", "duration": "6 hours"},
                {"step": 3, "activity": "Project application", "duration": "6 hours"},
                {"step": 4, "activity": "Review and improve", "duration": "5 hours"}
            ]
    
    def _create_practice_exercises(self, gap: Dict) -> List[str]:
        """Create practice exercises for a skill"""
        skill = gap["skill"]
        
        return [
            f"Create a simple {skill} project",
            f"Solve 5-10 {skill} problems",
            f"Debug a {skill} code sample",
            f"Optimize an existing {skill} implementation",
            f"Teach {skill} concept to someone else"
        ]
    
    def _create_assessment_criteria(self, gap: Dict) -> List[str]:
        """Create assessment criteria for skill mastery"""
        return [
            "Can explain concept clearly",
            "Can implement basic functionality",
            "Can troubleshoot common issues",
            "Can apply in practical scenarios",
            "Feels confident discussing topic"
        ]
    
    def _identify_prerequisites(self, gap: Dict, user_profile: Dict) -> List[str]:
        """Identify prerequisites for learning a skill"""
        skill = gap["skill"].lower()
        user_skills = [s.get("name", "").lower() for s in user_profile.get("skills", [])]
        
        prerequisites = []
        
        if "python" in skill:
            if not any("programming" in us for us in user_skills):
                prerequisites.append("Basic programming concepts")
        
        if "react" in skill or "javascript" in skill:
            if not any("html" in us for us in user_skills) and not any("css" in us for us in user_skills):
                prerequisites.append("HTML/CSS basics")
        
        return prerequisites
    
    def _determine_learning_strategy(self, user_profile: Dict) -> str:
        """Determine optimal learning strategy for user"""
        # Simplified strategy selection
        experience = len(user_profile.get("experience", []))
        
        if experience >= 3:
            return "project_based"
        elif experience >= 1:
            return "balanced"
        else:
            return "structured_course"
    
    def _recommend_pace(self, user_profile: Dict) -> Dict:
        """Recommend learning pace based on user profile"""
        # Simple pace recommendation
        return {
            "weekly_hours": 5,
            "daily_recommendation": "1 hour daily, 5 days a week",
            "intensity": "moderate",
            "schedule_suggestion": "Weekday evenings or weekend blocks"
        }
    
    def _plan_weekly_activities(self, module: Dict, week_num: int, 
                               total_weeks: int) -> List[str]:
        """Plan specific activities for a week"""
        skill = module["skill"]
        
        if week_num == 1:
            return [f"Introduction to {skill}", "Basic concepts", "Setup environment"]
        elif week_num == total_weeks:
            return ["Final project", "Review", "Assessment preparation"]
        else:
            return [f"Advanced {skill} concepts", "Practice exercises", "Project work"]
    
    def _create_timeline_milestones(self, learning_plan: Dict, 
                                   total_weeks: int) -> List[Dict]:
        """Create milestones for the learning timeline"""
        milestones = []
        
        # Weekly milestones
        for week in range(1, total_weeks + 1, 2):  # Every 2 weeks
            milestones.append({
                "week": week,
                "milestone": f"Complete week {week} learning objectives",
                "success_criteria": "All weekly activities completed"
            })
        
        # Module completion milestones
        modules = learning_plan.get("learning_modules", [])
        for i, module in enumerate(modules, 1):
            estimated_week = min(i * 2, total_weeks)
            milestones.append({
                "week": estimated_week,
                "milestone": f"Complete {module['skill']} module",
                "success_criteria": module["assessment_criteria"][:2]
            })
        
        # Final milestone
        milestones.append({
            "week": total_weeks,
            "milestone": "Complete learning roadmap",
            "success_criteria": "All modules completed and assessed"
        })
        
        return milestones
    
    def _define_success_metrics(self, prioritized_gaps: List[Dict]) -> List[str]:
        """Define success metrics for the roadmap"""
        return [
            f"Address {len(prioritized_gaps)} identified skill gaps",
            "Complete all learning modules",
            "Demonstrate practical application",
            "Feel confident in new skills",
            "Improve job match scores"
        ]
    
    def _calculate_completion_date(self, timeline: Dict) -> str:
        """Calculate estimated completion date"""
        end_date_str = timeline.get("estimated_end_date", "")
        if end_date_str:
            return end_date_str
        
        # Fallback calculation
        total_weeks = timeline.get("total_weeks", 4)
        return (datetime.now() + timedelta(weeks=total_weeks)).isoformat()
    
    def _create_flexibility_notes(self) -> List[str]:
        """Create flexibility notes for the roadmap"""
        return [
            "Adjust pace based on progress",
            "Skip modules if already proficient",
            "Add extra practice if needed",
            "Take breaks when necessary",
            "Re-evaluate priorities monthly"
        ]
    
    def _generate_next_steps(self) -> List[str]:
        """Generate next steps for roadmap execution"""
        return [
            "Review the roadmap details",
            "Schedule learning time in calendar",
            "Gather recommended resources",
            "Start with first module",
            "Track progress weekly"
        ]
    
    def _create_profile_summary(self, user_profile: Dict) -> Dict:
        """Create summary of user profile for roadmap"""
        return {
            "skills_count": len(user_profile.get("skills", [])),
            "experience_count": len(user_profile.get("experience", [])),
            "target_role": user_profile.get("preferences", {}).get("target_role", "Not specified"),
            "profile_completeness": "Complete" if user_profile.get("preferences", {}).get("target_role") else "Needs work"
        }