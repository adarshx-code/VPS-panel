from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form
from pydantic import BaseModel
import os
import shutil
from typing import List
from app.api.deps import get_current_user
from app.core.config import settings

router = APIRouter()

class FileInfo(BaseModel):
    name: str
    path: str
    is_dir: bool
    size: int
    modified: float

def get_safe_path(requested_path: str) -> str:
    # Resolve against allowed root and prevent path traversal
    base = os.path.realpath(os.path.abspath(settings.ALLOWED_ROOT_DIR))
    safe_rel = requested_path.lstrip("/\\")
    full_path = os.path.realpath(os.path.abspath(os.path.join(base, safe_rel)))
    
    if not full_path.startswith(base):
        raise HTTPException(status_code=403, detail="Path traversal detected")
        
    # Prevent accessing the database and env
    if "vps.db" in full_path or ".env" in full_path:
        raise HTTPException(status_code=403, detail="Access to sensitive files is forbidden")
        
    return full_path

@router.get("/list", response_model=List[FileInfo])
def list_directory(path: str = "/", current_user = Depends(get_current_user)):
    safe_path = get_safe_path(path)
    if not os.path.exists(safe_path) or not os.path.isdir(safe_path):
        raise HTTPException(status_code=404, detail="Directory not found")
        
    items = []
    for entry in os.scandir(safe_path):
        try:
            stat = entry.stat()
            items.append(FileInfo(
                name=entry.name,
                path=os.path.relpath(entry.path, settings.ALLOWED_ROOT_DIR).replace("\\", "/"),
                is_dir=entry.is_dir(),
                size=stat.st_size,
                modified=stat.st_mtime
            ))
        except OSError:
            pass # Skip files we can't access
    
    # Sort directories first
    items.sort(key=lambda x: (not x.is_dir, x.name.lower()))
    return items

@router.post("/upload")
async def upload_file(path: str = Form(...), file: UploadFile = File(...), current_user = Depends(get_current_user)):
    safe_dir = get_safe_path(path)
    if not os.path.isdir(safe_dir):
        raise HTTPException(status_code=404, detail="Directory not found")
        
    safe_path = get_safe_path(os.path.join(path, file.filename))
    
    # Check max file size (e.g. 100MB max)
    MAX_SIZE = 100 * 1024 * 1024
    
    with open(safe_path, "wb") as buffer:
        size = 0
        while content := await file.read(1024 * 1024):
            size += len(content)
            if size > MAX_SIZE:
                os.remove(safe_path)
                raise HTTPException(status_code=413, detail="File too large. Maximum size is 100MB")
            buffer.write(content)
            
    return {"filename": file.filename, "path": os.path.relpath(safe_path, settings.ALLOWED_ROOT_DIR).replace("\\", "/")}

class DeleteRequest(BaseModel):
    path: str

@router.delete("/")
def delete_file_or_dir(req: DeleteRequest, current_user = Depends(get_current_user)):
    safe_path = get_safe_path(req.path)
    if not os.path.exists(safe_path):
        raise HTTPException(status_code=404, detail="Path not found")
        
    if os.path.isdir(safe_path):
        shutil.rmtree(safe_path)
    else:
        os.remove(safe_path)
    return {"ok": True}

class CreateDirRequest(BaseModel):
    path: str
    name: str
    
@router.post("/mkdir")
def create_directory(req: CreateDirRequest, current_user = Depends(get_current_user)):
    safe_dir = get_safe_path(req.path)
    new_dir = get_safe_path(os.path.join(req.path, req.name))
    
    if os.path.exists(new_dir):
        raise HTTPException(status_code=400, detail="Directory already exists")
    os.makedirs(new_dir, exist_ok=True)
    return {"ok": True}
