from fastapi import WebSocket
from typing import Dict, Set
from datetime import datetime
import json


class ConnectionManager:
    """
    WebSocket Connection Manager
    Manages real-time notification delivery to connected users
    """
    
    def __init__(self):
        self.active_connections: Dict[int, Set[WebSocket]] = {}
    
    async def connect(self, websocket: WebSocket, user_id: int):
        """Accept and register new WebSocket connection"""
        await websocket.accept()
        
        if user_id not in self.active_connections:
            self.active_connections[user_id] = set()
        
        self.active_connections[user_id].add(websocket)
        
        total_connections = sum(len(conns) for conns in self.active_connections.values())
        print(f"User {user_id} connected | Active users: {len(self.active_connections)} | Total connections: {total_connections}")
    
    def disconnect(self, websocket: WebSocket, user_id: int):
        """Remove WebSocket connection"""
        if user_id in self.active_connections:
            self.active_connections[user_id].discard(websocket)
            
            if not self.active_connections[user_id]:
                del self.active_connections[user_id]
        
        total_connections = sum(len(conns) for conns in self.active_connections.values())
        print(f"User {user_id} disconnected | Active users: {len(self.active_connections)} | Total connections: {total_connections}")
    
    def _serialize_notification(self, notification: dict) -> dict:
        """
        Convert notification dict to JSON-serializable format
        Handles datetime objects
        """
        serialized = {}
        for key, value in notification.items():
            if isinstance(value, datetime):
                serialized[key] = value.isoformat()
            elif value is None:
                serialized[key] = None
            else:
                serialized[key] = value
        return serialized
    
    async def send_personal_notification(self, user_id: int, notification: dict):
        """Send notification to specific user (all their devices)"""
        if user_id not in self.active_connections:
            print(f"User {user_id} not connected, skipping WebSocket notification")
            return
        
        disconnected = set()
        
        # Serialize notification (convert datetime to string)
        safe_notification = self._serialize_notification(notification)
        
        for websocket in list(self.active_connections[user_id]):
            try:
                await websocket.send_json({
                    "type": "notification",
                    "data": safe_notification,
                    "timestamp": datetime.utcnow().isoformat()
                })
                print(f"Notification sent to user {user_id}")
            except Exception as e:
                print(f"Error sending to user {user_id}: {e}")
                disconnected.add(websocket)
        
        for ws in disconnected:
            self.disconnect(ws, user_id)
    
    async def broadcast_notification(self, notification: dict):
        """Broadcast notification to all connected users"""
        print(f"Broadcasting to {len(self.active_connections)} users")
        
        # Serialize notification once for all users
        safe_notification = self._serialize_notification(notification)
        
        for user_id in list(self.active_connections.keys()):
            if user_id in self.active_connections:
                disconnected = set()
                
                for websocket in list(self.active_connections[user_id]):
                    try:
                        await websocket.send_json({
                            "type": "broadcast",
                            "data": safe_notification,
                            "timestamp": datetime.utcnow().isoformat()
                        })
                        print(f"Broadcast sent to user {user_id}")
                    except Exception as e:
                        print(f"Error broadcasting to user {user_id}: {e}")
                        disconnected.add(websocket)
                
                for ws in disconnected:
                    self.disconnect(ws, user_id)
    
    def get_active_user_ids(self):
        """Get list of currently connected user IDs"""
        return list(self.active_connections.keys())
    
    def get_connection_count(self, user_id: int = None):
        """Get connection count"""
        if user_id:
            return len(self.active_connections.get(user_id, set()))
        return sum(len(conns) for conns in self.active_connections.values())


manager = ConnectionManager()