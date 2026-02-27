from fastapi import APIRouter, WebSocket, WebSocketDisconnect, Depends, Query
from typing import Optional
from models import User
from auth import get_current_user_optional
from services.websocket_service import connection_manager, chat_service
import json
import asyncio

router = APIRouter()

@router.websocket("/chat/{survey_id}")
async def websocket_endpoint(
    websocket: WebSocket,
    survey_id: str,
    token: Optional[str] = Query(None)
):
    """WebSocket endpoint for real-time chat"""
    
    # Authenticate user (optional for public surveys, required for private)
    user = None
    if token:
        try:
            # This would need a token validation function that doesn't require HTTP context
            # For now, we'll make it optional
            pass
        except:
            await websocket.close(code=4001, reason="Invalid token")
            return
    
    # Generate a temporary user ID for anonymous users
    user_id = f"anonymous_{survey_id}_{id(websocket)}"
    
    try:
        # Connect to WebSocket
        connection_id = await connection_manager.connect(websocket, user_id, survey_id)
        
        # Send welcome message
        await websocket.send_text(json.dumps({
            "type": "connection_established",
            "data": {
                "connection_id": connection_id,
                "survey_id": survey_id,
                "user_id": user_id,
                "message": "Connected to survey chat"
            }
        }))
        
        # Send chat history
        chat_history = await connection_manager.get_chat_history(survey_id)
        if chat_history:
            await websocket.send_text(json.dumps({
                "type": "chat_history",
                "data": {
                    "messages": chat_history,
                    "total": len(chat_history)
                }
            }))
        
        # Send participant count
        participants = connection_manager.get_survey_participants(survey_id)
        await websocket.send_text(json.dumps({
            "type": "participants_update",
            "data": {
                "count": len(participants),
                "participant_ids": participants
            }
        }))
        
        # Handle messages
        while True:
            try:
                # Receive message
                data = await websocket.receive_text()
                message_data = json.loads(data)
                
                # Handle the message
                await chat_service.handle_message(
                    connection_id, user_id, survey_id, message_data
                )
                
            except WebSocketDisconnect:
                break
            except Exception as e:
                print(f"WebSocket error: {e}")
                break
    
    except WebSocketDisconnect:
        pass
    finally:
        # Clean up connection
        connection_manager.disconnect(connection_id, user_id, survey_id)
        
        # Notify other participants
        remaining_participants = connection_manager.get_survey_participants(survey_id)
        if remaining_participants:
            await connection_manager.broadcast_to_survey(survey_id, {
                "type": "participant_left",
                "data": {
                    "user_id": user_id,
                    "remaining_count": len(remaining_participants)
                }
            })

@router.websocket("/admin/{survey_id}")
async def admin_websocket_endpoint(
    websocket: WebSocket,
    survey_id: str,
    token: str = Query(...)
):
    """WebSocket endpoint for admin monitoring"""
    
    # Authenticate admin user
    try:
        # This would validate the token and check admin permissions
        # For now, we'll simulate admin authentication
        user_id = f"admin_{survey_id}"
        
        if not token or len(token) < 10:
            await websocket.close(code=4003, reason="Invalid admin token")
            return
        
    except Exception as e:
        await websocket.close(code=4003, reason=f"Authentication failed: {str(e)}")
        return
    
    try:
        # Connect admin WebSocket
        connection_id = await connection_manager.connect(websocket, user_id, survey_id)
        
        # Send admin welcome
        await websocket.send_text(json.dumps({
            "type": "admin_connected",
            "data": {
                "connection_id": connection_id,
                "survey_id": survey_id,
                "user_id": user_id,
                "permissions": ["monitor", "send_messages", "view_analytics"]
            }
        }))
        
        # Send current participants
        participants = connection_manager.get_survey_participants(survey_id)
        await websocket.send_text(json.dumps({
            "type": "participants_update",
            "data": {
                "count": len(participants),
                "participant_ids": participants,
                "details": await _get_participant_details(participants)
            }
        }))
        
        # Handle admin messages
        while True:
            try:
                data = await websocket.receive_text()
                message_data = json.loads(data)
                
                await _handle_admin_message(
                    connection_id, user_id, survey_id, message_data
                )
                
            except WebSocketDisconnect:
                break
            except Exception as e:
                print(f"Admin WebSocket error: {e}")
                break
    
    except WebSocketDisconnect:
        pass
    finally:
        # Clean up admin connection
        connection_manager.disconnect(connection_id, user_id, survey_id)

async def _handle_admin_message(
    connection_id: str, 
    user_id: str, 
    survey_id: str, 
    message_data: dict
):
    """Handle admin-specific messages"""
    
    message_type = message_data.get("type")
    
    if message_type == "broadcast":
        # Admin broadcasting to all participants
        content = message_data.get("content", "")
        if content:
            admin_message = {
                "type": "admin_message",
                "user_id": user_id,
                "content": content,
                "timestamp": "now",
                "id": f"admin_{id(content)}"
            }
            
            await connection_manager.add_chat_message(survey_id, admin_message)
    
    elif message_type == "private_message":
        # Admin sending private message to specific user
        target_user_id = message_data.get("target_user_id")
        content = message_data.get("content", "")
        
        if target_user_id and content:
            private_message = {
                "type": "admin_private_message",
                "user_id": user_id,
                "target_user_id": target_user_id,
                "content": content,
                "timestamp": "now",
                "id": f"admin_private_{id(content)}"
            }
            
            # Send to specific user
            await connection_manager.send_user_message(target_user_id, {
                "type": "message",
                "data": private_message
            })
    
    elif message_type == "survey_update":
        # Admin updating survey in real-time
        update_data = message_data.get("update", {})
        
        await connection_manager.broadcast_to_survey(survey_id, {
            "type": "survey_updated",
            "data": {
                "updated_by": user_id,
                "update": update_data,
                "timestamp": "now"
            }
        }, exclude_connection=connection_id)
    
    elif message_type == "get_analytics":
        # Admin requesting real-time analytics
        analytics = await _get_real_time_analytics(survey_id)
        
        await connection_manager.send_personal_message(connection_id, {
            "type": "analytics_update",
            "data": analytics
        })

async def _get_participant_details(participant_ids: List[str]) -> List[dict]:
    """Get details about participants"""
    details = []
    for participant_id in participant_ids:
        connection_info = connection_manager.get_connection_info(participant_id)
        if connection_info:
            details.append({
                "connection_id": participant_id,
                "user_id": connection_info.get("user_id"),
                "connected_at": connection_info.get("connected_at"),
                "is_admin": connection_info.get("user_id", "").startswith("admin_")
            })
    return details

async def _get_real_time_analytics(survey_id: str) -> dict:
    """Get real-time analytics for the survey"""
    participants = connection_manager.get_survey_participants(survey_id)
    chat_history = await connection_manager.get_chat_history(survey_id)
    
    # Calculate basic metrics
    total_messages = len(chat_history)
    user_messages = len([m for m in chat_history if m.get("type") == "user_message"])
    ai_messages = len([m for m in chat_history if m.get("type") == "ai_message"])
    
    return {
        "participant_count": len(participants),
        "total_messages": total_messages,
        "user_messages": user_messages,
        "ai_messages": ai_messages,
        "engagement_rate": (user_messages / len(participants)) if participants else 0,
        "active_now": len(participants),  # All connected participants are considered active
        "timestamp": "now"
    }
