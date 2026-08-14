from fastapi import WebSocket
from typing import List, Dict
import asyncio
import os
import aiofiles

class WebSocketManager:
    def __init__(self):
        self.active_connections: List[WebSocket] = []
        self.server_consoles: Dict[str, List[WebSocket]] = {}

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)

    def disconnect(self, websocket: WebSocket):
        if websocket in self.active_connections:
            self.active_connections.remove(websocket)
            
    async def connect_console(self, websocket: WebSocket, server_id: str):
        await websocket.accept()
        if server_id not in self.server_consoles:
            self.server_consoles[server_id] = []
        self.server_consoles[server_id].append(websocket)

    def disconnect_console(self, websocket: WebSocket, server_id: str):
        if server_id in self.server_consoles and websocket in self.server_consoles[server_id]:
            self.server_consoles[server_id].remove(websocket)

    async def broadcast_system_stats(self, message: dict):
        for connection in self.active_connections:
            try:
                await connection.send_json(message)
            except Exception:
                pass

    async def tail_log(self, server_id: str, websocket: WebSocket, logs_dir: str):
        log_path = os.path.join(logs_dir, f"{server_id}.log")
        if not os.path.exists(log_path):
            open(log_path, 'a').close()
            
        try:
            async with aiofiles.open(log_path, mode='r') as f:
                # Seek to end or read last N lines (simplified to read from current end)
                await f.seek(0, os.SEEK_END)
                while True:
                    line = await f.readline()
                    if line:
                        await websocket.send_text(line)
                    else:
                        await asyncio.sleep(0.1)
        except Exception as e:
            pass

manager = WebSocketManager()
