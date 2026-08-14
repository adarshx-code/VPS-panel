from fastapi import APIRouter, Depends, HTTPException, status
from sqlmodel import Session, select
from typing import List
from app.api.deps import get_session, get_current_user
from app.models.server import Server
from app.services.process_manager import process_manager
from pydantic import BaseModel

router = APIRouter()

class ServerCreate(BaseModel):
    name: str
    description: str = None
    type: str
    working_directory: str
    start_command: str
    port: int = None
    ram_limit_mb: int = None
    auto_start: bool = False

@router.get("/", response_model=List[Server])
def get_servers(session: Session = Depends(get_session), current_user = Depends(get_current_user)):
    return session.exec(select(Server)).all()

@router.post("/", response_model=Server)
def create_server(server: ServerCreate, session: Session = Depends(get_session), current_user = Depends(get_current_user)):
    db_server = Server(**server.dict())
    session.add(db_server)
    session.commit()
    session.refresh(db_server)
    return db_server

@router.delete("/{server_id}")
def delete_server(server_id: str, session: Session = Depends(get_session), current_user = Depends(get_current_user)):
    db_server = session.exec(select(Server).where(Server.id == server_id)).first()
    if not db_server:
        raise HTTPException(status_code=404, detail="Server not found")
    # ensure process is stopped
    process_manager.stop_process(server_id)
    session.delete(db_server)
    session.commit()
    return {"ok": True}

@router.post("/{server_id}/start")
def start_server(server_id: str, session: Session = Depends(get_session), current_user = Depends(get_current_user)):
    db_server = session.exec(select(Server).where(Server.id == server_id)).first()
    if not db_server:
        raise HTTPException(status_code=404, detail="Server not found")
    
    success = process_manager.start_process(
        server_id=db_server.id,
        name=db_server.name,
        command=db_server.start_command,
        cwd=db_server.working_directory
    )
    return {"success": success}

@router.post("/{server_id}/stop")
def stop_server(server_id: str, session: Session = Depends(get_session), current_user = Depends(get_current_user)):
    success = process_manager.stop_process(server_id)
    return {"success": success}

@router.get("/{server_id}/status")
def get_server_status(server_id: str, current_user = Depends(get_current_user)):
    info = process_manager.get_info(server_id)
    if not info:
        return {"status": "STOPPED"}
    return info.dict()
