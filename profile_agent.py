"""
Profile Agent - Manages user profiles and preferences
Responsibility: Single source of truth for user data
"""
import json
import logging
from datetime import datetime
from typing import Dict, Any, Optional

logger = logging.getLogger(__name__)

class ProfileAgent:
    def __init__(self, memory_manager):
        self.memory = memory_manager
        self.profiles = {}
    
    async def process(self, user_id: str, message: str, intent_data: Dict) -> Dict:
        """
        Process profile-related information from user message
        
        Args:
            user_id: Unique user identifier
            message: User's message
            intent_data: Parsed intent from intent_engine
        
        Returns:
            Updated user profile
        """
        # Load existing profile or create new
        profile = await self.get_profile(user_id)
        
        # Extract profile information from message
        profile_updates = self._extract_profile_info(message, intent_data)
        
        if profile_updates:
            profile = await self.update_profile(user_id, profile_updates)
        
        return profile
    
    async def get_profile(self, user_id: str) -> Dict:
        """Get user profile from memory"""
        profile = await self.memory.get_user_profile(user_id)
        
        if not profile:
            # Create default profile
            profile = {
                "user_id": user_id,
                "basic_info": {},
                "skills": [],
                "experience": [],
                "education": [],
                "preferences": {
                    "target_role": "",
                    "target_industry": "",
                    "location": "",
                    "job_type": "full_time",
                    "remote_preference": "flexible",
                    "salary_expectations": {}
                },
                "goals": {},
                "stats": {
                    "created_at": datetime.now().isoformat(),
                    "updated_at": datetime.now().isoformat(),
                    "interaction_count": 0
                }
            }
            await self.memory.save_user_profile(user_id, profile)
        
        self.profiles[user_id] = profile
        return profile
    
    async def update_profile(self, user_id: str, updates: Dict) -> Dict:
        """Update user profile with new information"""
        profile = await self.get_profile(user_id)
        
        # Merge updates intelligently
        for key, value in updates.items():
            if key in ["skills", "experience", "education"]:
                # Merge lists, avoid duplicates
                existing = profile.get(key, [])
                if isinstance(value, list):
                    for item in value:
                        if item not in existing:
                            existing.append(item)
                    profile[key] = existing
            elif key in ["preferences", "goals"]:
                # Merge dictionaries
                if key not in profile:
                    profile[key] = {}
                profile[key].update(value)
            else:
                profile[key] = value
        
        # Update metadata
        profile["stats"]["updated_at"] = datetime.now().isoformat()
        profile["stats"]["interaction_count"] = profile["stats"].get("interaction_count", 0) + 1
        
        # Save to memory
        await self.memory.save_user_profile(user_id, profile)
        self.profiles[user_id] = profile
        
        logger.info(f"Profile updated for user {user_id}")
        return profile
    
    def _extract_profile_info(self, message: str, intent_data: Dict) -> Dict:
        """Extract profile information from user message"""
        updates = {}
        message_lower = message.lower()
        
        # Extract skills mentioned
        entities = intent_data.get("entities", {})
        if "skills" in entities:
            updates["skills"] = [
                {"name": skill, "level": "intermediate", "verified": False}
                for skill in entities["skills"]
            ]
        
        # Extract role preferences
        if "roles" in entities:
            if entities["roles"]:
                updates["preferences"] = {
                    "target_role": entities["roles"][0]
                }
        
        # Extract location preferences
        if "locations" in entities:
            if entities["locations"]:
                updates["preferences"] = updates.get("preferences", {})
                updates["preferences"]["location"] = entities["locations"][0]
        
        # Check for experience mentions
        experience_keywords = ["experience", "worked", "worked as", "years"]
        if any(keyword in message_lower for keyword in experience_keywords):
            # This would be expanded with NLP in production
            updates["experience"] = [{"role": "Extracted from conversation", "company": "User mentioned"}]
        
        return updates
    
    async def execute_update(self, action: Dict) -> Dict:
        """Execute profile update action"""
        user_id = action.get("user_id")
        updates = action.get("data", {})
        
        if not user_id or not updates:
            return {"status": "error", "message": "Invalid action data"}
        
        profile = await self.update_profile(user_id, updates)
        
        return {
            "status": "success",
            "message": "Profile updated successfully",
            "updated_fields": list(updates.keys()),
            "profile_summary": {
                "skills_count": len(profile.get("skills", [])),
                "experience_count": len(profile.get("experience", [])),
                "preferences": profile.get("preferences", {})
            }
        }