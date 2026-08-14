from fastapi import APIRouter, WebSocket, WebSocketDisconnect, Depends, Query
from app.websocket.manager import manager
from app.core.config import settings
import jwt
from jwt.exceptions import InvalidTokenError
from typing import Optional

router = APIRouter()

def verify_ws_token(token: str) -> bool:
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
        return payload.get("sub") is not None
    except InvalidTokenError:
        return False

@router.websocket("/stats")
async def websocket_stats(websocket: WebSocket, token: Optional[str] = Query(None)):
    if not token or not verify_ws_token(token):
        await websocket.close(code=4001)
        return
        
    await manager.connect(websocket)
    try:
        while True:
            # Stats are broadcasted by a background task, just keep connection alive
            await websocket.receive_text()
    except WebSocketDisconnect:
        manager.disconnect(websocket)

@router.websocket("/console/{server_id}")
async def websocket_console(websocket: WebSocket, server_id: str, token: Optional[str] = Query(None)):
    if not token or not verify_ws_token(token):
        await websocket.close(code=4001)
        return
        
    await manager.connect_console(websocket, server_id)
    # We should also tail the log here
    import asyncio
    import os
    logs_dir = os.path.join(os.path.dirname(__file__), "..", "..", "..", "logs")
    tail_task = asyncio.create_task(manager.tail_log(server_id, websocket, logs_dir))
    
    try:
        # Prevent unlimited connections and infinite life (disconnect after 12h)
        timeout_seconds = 12 * 3600
        start_time = asyncio.get_event_loop().time()
        
        while True:
            # Handle incoming commands from UI console
            # Wait for data with timeout
            data = await asyncio.wait_for(websocket.receive_text(), timeout=30.0)
            
            # Enforce max message size (e.g., 4096 bytes)
            if len(data) > 4096:
                await websocket.send_text("ERROR: Message too large\n")
                continue
                
            from app.services.process_manager import process_manager
            process_manager.send_command(server_id, data)
            
            # Enforce max connection lifetime
            if asyncio.get_event_loop().time() - start_time > timeout_seconds:
                break
    except asyncio.TimeoutError:
        # Just loop back around if timeout, but check connection alive
        pass
    except WebSocketDisconnect:
        pass
    finally:
        manager.disconnect_console(websocket, server_id)
        tail_task.cancel()
