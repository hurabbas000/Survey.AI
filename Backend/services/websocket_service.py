from fastapi import WebSocket, WebSocketDisconnect
from typing import Dict, List, Any, Optional
import json
import asyncio
from datetime import datetime
import uuid
from models import User

class ConnectionManager:
    """Manages WebSocket connections for real-time chat"""
    
    def __init__(self):
        self.active_connections: Dict[str, WebSocket] = {}
        self.user_connections: Dict[str, str] = {}  # user_id -> connection_id
        self.survey_sessions: Dict[str, List[str]] = {}  # survey_id -> list of connection_ids
        self.chat_history: Dict[str, List[Dict[str, Any]]] = {}  # survey_id -> chat messages
    
    async def connect(self, websocket: WebSocket, user_id: str, survey_id: Optional[str] = None):
        """Accept and store WebSocket connection"""
        connection_id = str(uuid.uuid4())
        await websocket.accept()
        
        self.active_connections[connection_id] = websocket
        self.user_connections[user_id] = connection_id
        
        if survey_id:
            if survey_id not in self.survey_sessions:
                self.survey_sessions[survey_id] = []
            self.survey_sessions[survey_id].append(connection_id)
            
            # Initialize chat history for this survey if not exists
            if survey_id not in self.chat_history:
                self.chat_history[survey_id] = []
        
        return connection_id
    
    def disconnect(self, connection_id: str, user_id: str, survey_id: Optional[str] = None):
        """Remove WebSocket connection"""
        if connection_id in self.active_connections:
            del self.active_connections[connection_id]
        
        if user_id in self.user_connections:
            del self.user_connections[user_id]
        
        if survey_id and survey_id in self.survey_sessions:
            if connection_id in self.survey_sessions[survey_id]:
                self.survey_sessions[survey_id].remove(connection_id)
            
            # Clean up empty survey sessions
            if not self.survey_sessions[survey_id]:
                del self.survey_sessions[survey_id]
    
    async def send_personal_message(self, connection_id: str, message: Dict[str, Any]):
        """Send message to specific connection"""
        if connection_id in self.active_connections:
            websocket = self.active_connections[connection_id]
            await websocket.send_text(json.dumps(message))
    
    async def send_user_message(self, user_id: str, message: Dict[str, Any]):
        """Send message to all connections for a user"""
        connection_id = self.user_connections.get(user_id)
        if connection_id:
            await self.send_personal_message(connection_id, message)
    
    async def broadcast_to_survey(self, survey_id: str, message: Dict[str, Any], exclude_connection: Optional[str] = None):
        """Broadcast message to all connections in a survey"""
        if survey_id in self.survey_sessions:
            for connection_id in self.survey_sessions[survey_id]:
                if connection_id != exclude_connection:
                    await self.send_personal_message(connection_id, message)
    
    async def add_chat_message(self, survey_id: str, message: Dict[str, Any]):
        """Add message to chat history and broadcast"""
        if survey_id not in self.chat_history:
            self.chat_history[survey_id] = []
        
        # Add timestamp
        message["timestamp"] = datetime.utcnow().isoformat()
        message["id"] = str(uuid.uuid4())
        
        self.chat_history[survey_id].append(message)
        
        # Keep only last 100 messages
        if len(self.chat_history[survey_id]) > 100:
            self.chat_history[survey_id] = self.chat_history[survey_id][-100:]
        
        # Broadcast to all survey participants
        await self.broadcast_to_survey(survey_id, {
            "type": "chat_message",
            "data": message
        })
    
    async def get_chat_history(self, survey_id: str, limit: int = 50) -> List[Dict[str, Any]]:
        """Get chat history for a survey"""
        if survey_id in self.chat_history:
            return self.chat_history[survey_id][-limit:]
        return []
    
    def get_survey_participants(self, survey_id: str) -> List[str]:
        """Get list of participant connection IDs in a survey"""
        return self.survey_sessions.get(survey_id, [])
    
    def get_connection_info(self, connection_id: str) -> Optional[Dict[str, Any]]:
        """Get information about a connection"""
        if connection_id in self.active_connections:
            # Find user ID from connection
            user_id = None
            for uid, cid in self.user_connections.items():
                if cid == connection_id:
                    user_id = uid
                    break
            
            return {
                "connection_id": connection_id,
                "user_id": user_id,
                "connected_at": datetime.utcnow().isoformat()
            }
        return None

class ChatService:
    """Service for handling chat functionality"""
    
    def __init__(self, connection_manager: ConnectionManager):
        self.connection_manager = connection_manager
    
    async def handle_message(self, connection_id: str, user_id: str, survey_id: str, message_data: Dict[str, Any]):
        """Handle incoming chat message"""
        message_type = message_data.get("type", "text")
        
        if message_type == "text":
            # Process text message
            text_content = message_data.get("content", "").strip()
            
            if not text_content:
                return
            
            # Create message object
            chat_message = {
                "type": "user_message",
                "user_id": user_id,
                "content": text_content,
                "timestamp": datetime.utcnow().isoformat(),
                "id": str(uuid.uuid4())
            }
            
            # Add to chat history and broadcast
            await self.connection_manager.add_chat_message(survey_id, chat_message)
            
            # Trigger AI response if needed
            await self._maybe_trigger_ai_response(survey_id, chat_message)
        
        elif message_type == "typing":
            # Handle typing indicator
            await self.connection_manager.broadcast_to_survey(survey_id, {
                "type": "typing_indicator",
                "data": {
                    "user_id": user_id,
                    "is_typing": message_data.get("is_typing", False)
                }
            }, exclude_connection=connection_id)
        
        elif message_type == "survey_progress":
            # Handle survey progress updates
            progress_data = message_data.get("data", {})
            await self.connection_manager.broadcast_to_survey(survey_id, {
                "type": "progress_update",
                "data": {
                    "user_id": user_id,
                    **progress_data
                }
            }, exclude_connection=connection_id)
    
    async def _maybe_trigger_ai_response(self, survey_id: str, user_message: Dict[str, Any]):
        """Trigger AI response if appropriate"""
        content = user_message.get("content", "").lower()
        
        # Simple trigger words for AI assistance
        ai_triggers = ["help", "assist", "explain", "clarify", "what do you mean", "can you explain"]
        
        if any(trigger in content for trigger in ai_triggers):
            # Generate AI response
            ai_response = await self._generate_ai_response(survey_id, user_message)
            
            if ai_response:
                ai_message = {
                    "type": "ai_message",
                    "content": ai_response,
                    "timestamp": datetime.utcnow().isoformat(),
                    "id": str(uuid.uuid4())
                }
                
                await self.connection_manager.add_chat_message(survey_id, ai_message)
    
    async def _generate_ai_response(self, survey_id: str, user_message: Dict[str, Any]) -> Optional[str]:
        """Generate AI response to user message"""
        try:
            # This would integrate with your AI service
            # For now, return a simple helpful response
            content = user_message.get("content", "").lower()
            
            if "help" in content:
                return "I'm here to help! You can ask me about the survey questions, or I can help clarify any confusing parts. What would you like to know?"
            elif "explain" in content:
                return "I'd be happy to explain! Could you tell me which part of the survey you'd like me to clarify?"
            elif "progress" in content:
                return "You can check your progress at the top of the survey. You're doing great! Keep going!"
            else:
                return "I'm here to assist with the survey. Feel free to ask me any questions about the questions or if you need clarification!"
        
        except Exception as e:
            print(f"Error generating AI response: {e}")
            return None

# Global instances
connection_manager = ConnectionManager()
chat_service = ChatService(connection_manager)
