from fastapi import APIRouter, WebSocket, WebSocketDisconnect, Query
from app.websocket.manager import manager
from app.core.security import verify_websocket_token
from datetime import datetime

router = APIRouter()


@router.websocket("/ws/notifications")
async def websocket_notifications(
    websocket: WebSocket,
    token: str = Query(..., description="JWT access token")
):
    """
    WebSocket endpoint for real-time notifications
    
    Connection URL: ws://localhost:8000/ws/notifications?token=YOUR_JWT_TOKEN
    
    Client receives:
    {
        "type": "notification" | "connected" | "pong",
        "data": {...},
        "timestamp": "2025-11-01T06:40:00Z"
    }
    """
    user_id = None
    
    try:
        user = await verify_websocket_token(token)
        user_id = user.id
    except Exception as e:
        print(f"WebSocket auth failed: {e}")
        await websocket.close(code=1008, reason="Authentication failed")
        return
    
    await manager.connect(websocket, user_id)
    
    try:
        await websocket.send_json({
            "type": "connected",
            "message": "Connected to notification service",
            "userId": user_id,
            "timestamp": datetime.utcnow().isoformat()
        })
        
        while True:
            data = await websocket.receive_text()
            
            if data == "ping":
                await websocket.send_text("pong")
            else:
                await websocket.send_json({
                    "type": "echo",
                    "message": f"Received: {data}",
                    "timestamp": datetime.utcnow().isoformat()
                })
    
    except WebSocketDisconnect:
        manager.disconnect(websocket, user_id)
    except Exception as e:
        print(f"WebSocket error for user {user_id}: {e}")
        manager.disconnect(websocket, user_id)