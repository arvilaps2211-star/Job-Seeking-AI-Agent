"""
Conversation Agent - UI Gateway ONLY
Purpose: Frontend interface handler ONLY, not decision logic
Input: User messages, UI interactions
Output: System status, action requests, notifications
Memory: Session state, UI preferences
"""
import logging
from typing import Dict, List, Optional
from datetime import datetime

logger = logging.getLogger(__name__)

class ConversationAgent:
    def __init__(self, memory_manager):
        self.memory = memory_manager
        self.sessions = {}
    
    async def process_message(self, message: str, session_id: str = "default") -> Dict:
        """Process UI messages - ONLY for status and control"""
        msg_lower = message.lower().strip()
        
        # Store message in session
        if session_id not in self.sessions:
            self.sessions[session_id] = {
                "messages": [],
                "created_at": datetime.now().isoformat()
            }
        
        self.sessions[session_id]["messages"].append({
            "user": message,
            "timestamp": datetime.now().isoformat()
        })
        
        # UI Control Commands Only
        if msg_lower.startswith("status"):
            return await self._get_system_status(session_id)
        
        elif msg_lower.startswith("plans"):
            return await self._list_action_plans(session_id)
        
        elif msg_lower.startswith("dashboard"):
            return await self._get_dashboard(session_id)
        
        elif msg_lower.startswith("help"):
            return self._get_help_response()
        
        elif msg_lower.startswith("stop monitoring"):
            return await self._stop_monitoring(session_id)
        
        elif msg_lower.startswith("start monitoring"):
            return await self._start_monitoring(session_id)
        
        # Default: Acknowledge and redirect to agent system
        return {
            "response": "✅ Message received. The AI agent system is working in the background.\n\n"
                       "Use commands like:\n"
                       "• 'status' - Check agent status\n"
                       "• 'plans' - View pending actions\n"
                       "• 'dashboard' - See your job search dashboard\n"
                       "• 'help' - Show available commands",
            "session_id": session_id,
            "timestamp": datetime.now().isoformat(),
            "agent_active": True
        }
    
    async def notify_action_available(self, user_id: str, plan_id: str, opportunity_title: str):
        """Notify user about new action plan"""
        logger.info(f"Action available for {user_id}: {plan_id} - {opportunity_title}")
        
        # Store notification
        notification = {
            "type": "action_available",
            "user_id": user_id,
            "plan_id": plan_id,
            "opportunity_title": opportunity_title,
            "timestamp": datetime.now().isoformat(),
            "message": f"🎯 New opportunity analyzed: {opportunity_title}. Review and approve the action plan."
        }
        
        await self.memory.store_notification(user_id, notification)
        
        return notification
    
    async def notify_skill_gap(self, user_id: str, opportunity_title: str, gap_count: int):
        """Notify user about skill gaps"""
        notification = {
            "type": "skill_gap",
            "user_id": user_id,
            "opportunity_title": opportunity_title,
            "gap_count": gap_count,
            "timestamp": datetime.now().isoformat(),
            "message": f"📚 Skill gaps identified for {opportunity_title}. {gap_count} skills need development."
        }
        
        await self.memory.store_notification(user_id, notification)
        return notification
    
    async def notify_execution_complete(self, user_id: str, plan_id: str, result: Dict):
        """Notify user about plan execution completion"""
        notification = {
            "type": "execution_complete",
            "user_id": user_id,
            "plan_id": plan_id,
            "result": result.get("overall_status", "unknown"),
            "timestamp": datetime.now().isoformat(),
            "message": f"✅ Action plan {plan_id} executed successfully."
        }
        
        await self.memory.store_notification(user_id, notification)
        return notification
    
    async def _get_system_status(self, session_id: str) -> Dict:
        """Get system status for UI"""
        # This would connect to the orchestrator
        # For now, return mock status
        
        return {
            "response": "🤖 **AI Agent System Status**\n\n"
                       "• Profile Agent: ✅ Active\n"
                       "• Matching Agent: ✅ Active\n"
                       "• Recommendation Agent: ✅ Active\n"
                       "• Analysis Agent: ✅ Active\n"
                       "• Monitoring: 🔄 Running\n\n"
                       "System is autonomously analyzing opportunities and creating action plans.",
            "session_id": session_id,
            "status": "operational"
        }
    
    async def _list_action_plans(self, session_id: str) -> Dict:
        """List available action plans"""
        # This would fetch from memory
        # For demonstration
        
        return {
            "response": "📋 **Pending Action Plans**\n\n"
                       "1. **Senior Software Engineer @ Tech Corp**\n"
                       "   • Match Score: 85%\n"
                       "   • Status: Ready for review\n"
                       "   • Action: Review and approve\n\n"
                       "2. **Data Scientist @ AI Solutions**\n"
                       "   • Match Score: 72%\n"
                       "   • Status: Needs skill development\n"
                       "   • Action: View learning roadmap\n\n"
                       "Use the dashboard for detailed management.",
            "session_id": session_id,
            "has_plans": True
        }
    
    async def _get_dashboard(self, session_id: str) -> Dict:
        """Get dashboard information"""
        return {
            "response": "📊 **Job Search Dashboard**\n\n"
                       "• Opportunities Analyzed: 24\n"
                       "• Action Plans Created: 3\n"
                       "• Applications Submitted: 2\n"
                       "• Skill Gaps Identified: 5\n\n"
                       "💡 **Recommendations:**\n"
                       "1. Review pending action plans\n"
                       "2. Complete Python learning module\n"
                       "3. Update portfolio with recent projects",
            "session_id": session_id,
            "dashboard_available": True
        }
    
    async def _stop_monitoring(self, session_id: str) -> Dict:
        """Stop background monitoring"""
        return {
            "response": "⏸️ Monitoring paused. Use 'start monitoring' to resume.",
            "session_id": session_id,
            "monitoring": "stopped"
        }
    
    async def _start_monitoring(self, session_id: str) -> Dict:
        """Start background monitoring"""
        return {
            "response": "▶️ Monitoring started. System will analyze new opportunities every 4 hours.",
            "session_id": session_id,
            "monitoring": "started"
        }
    
    def _get_help_response(self) -> Dict:
        """Get help information"""
        return {
            "response": "🆘 **Available Commands**\n\n"
                       "• **status** - Check agent system status\n"
                       "• **plans** - List pending action plans\n"
                       "• **dashboard** - View job search dashboard\n"
                       "• **start/stop monitoring** - Control background analysis\n"
                       "• **help** - Show this help message\n\n"
                       "💡 The AI agent works autonomously in the background. "
                       "Check dashboard for detailed insights and actions.",
            "session_id": "help",
            "command_list": ["status", "plans", "dashboard", "start monitoring", "stop monitoring", "help"]
        }