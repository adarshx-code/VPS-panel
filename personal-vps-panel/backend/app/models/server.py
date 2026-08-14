from sqlmodel import SQLModel, Field
from typing import Optional
from datetime import datetime, timezone
import uuid

class Server(SQLModel, table=True):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()), primary_key=True)
    name: str
    description: Optional[str] = None
    type: str # e.g. "python", "node", "java", "generic"
    working_directory: str
    start_command: str
    stop_command: Optional[str] = None # Or "SIGTERM", "SIGINT"
    environment_variables: Optional[str] = None # JSON string
    port: Optional[int] = None
    ram_limit_mb: Optional[int] = None
    auto_start: bool = False
    auto_restart: str = "OFF" # OFF, ON_FAILURE, ALWAYS
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
