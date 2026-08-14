import subprocess
import psutil
import os
import threading
import time
import uuid
import shlex
from typing import Dict, Optional, Any
from pydantic import BaseModel

class ProcessInfo(BaseModel):
    id: str
    name: str
    pid: Optional[int] = None
    status: str # "STOPPED", "RUNNING", "FAILED"
    cpu_percent: float = 0.0
    memory_mb: float = 0.0
    uptime_seconds: int = 0
    exit_code: Optional[int] = None

class ProcessManager:
    def __init__(self, logs_dir: str):
        self.processes: Dict[str, subprocess.Popen] = {}
        self.info: Dict[str, ProcessInfo] = {}
        self.logs_dir = logs_dir
        
        if not os.path.exists(logs_dir):
            os.makedirs(logs_dir, exist_ok=True)
            
        # Start monitoring thread
        self.monitor_thread = threading.Thread(target=self._monitor_loop, daemon=True)
        self.monitor_thread.start()

    def start_process(self, server_id: str, name: str, command: str, cwd: str, env: Optional[Dict[str, str]] = None) -> bool:
        if server_id in self.processes and self.processes[server_id].poll() is None:
            return False # Already running
            
        log_file_path = os.path.join(self.logs_dir, f"{server_id}.log")
        log_file = open(log_file_path, "a")
        
        try:
            # Validate CWD
            cwd = os.path.realpath(os.path.abspath(cwd))
            if not os.path.exists(cwd) or not os.path.isdir(cwd):
                raise ValueError(f"Working directory does not exist: {cwd}")

            # Use shlex to safely parse command into arguments list
            args = shlex.split(command)
            
            # Prepare environment securely, strip dangerous vars
            process_env = os.environ.copy()
            dangerous_vars = ["LD_PRELOAD", "LD_LIBRARY_PATH"]
            for var in dangerous_vars:
                if var in process_env:
                    del process_env[var]
                    
            if env:
                for k, v in env.items():
                    if k not in dangerous_vars:
                        process_env[k] = str(v)
                
            process = subprocess.Popen(
                args,
                cwd=cwd,
                env=process_env,
                stdout=log_file,
                stderr=subprocess.STDOUT,
                stdin=subprocess.PIPE,
                text=True,
                bufsize=1 # Line buffered
            )
            
            self.processes[server_id] = process
            self.info[server_id] = ProcessInfo(
                id=server_id,
                name=name,
                pid=process.pid,
                status="RUNNING"
            )
            return True
        except Exception as e:
            self.info[server_id] = ProcessInfo(
                id=server_id,
                name=name,
                status="FAILED"
            )
            return False

    def stop_process(self, server_id: str) -> bool:
        if server_id not in self.processes:
            return False
            
        process = self.processes[server_id]
        if process.poll() is None:
            process.terminate()
            try:
                process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                process.kill()
                process.wait()
                
        self.info[server_id].status = "STOPPED"
        self.info[server_id].pid = None
        self.info[server_id].exit_code = process.returncode
        return True

    def send_command(self, server_id: str, command: str) -> bool:
        if server_id not in self.processes:
            return False
        process = self.processes[server_id]
        if process.poll() is None and process.stdin:
            try:
                process.stdin.write(command + "\n")
                process.stdin.flush()
                return True
            except Exception:
                return False
        return False

    def get_info(self, server_id: str) -> Optional[ProcessInfo]:
        return self.info.get(server_id)
        
    def get_all_info(self) -> Dict[str, ProcessInfo]:
        return self.info

    def _monitor_loop(self):
        while True:
            for server_id, process in list(self.processes.items()):
                if server_id not in self.info:
                    continue
                    
                info = self.info[server_id]
                
                # Check if process exited
                exit_code = process.poll()
                if exit_code is not None:
                    if info.status == "RUNNING":
                        info.status = "STOPPED" if exit_code == 0 else "FAILED"
                        info.exit_code = exit_code
                        info.pid = None
                        info.cpu_percent = 0.0
                        info.memory_mb = 0.0
                    continue

                # Process is running, gather stats
                try:
                    ps_proc = psutil.Process(process.pid)
                    info.cpu_percent = ps_proc.cpu_percent()
                    info.memory_mb = ps_proc.memory_info().rss / (1024 * 1024)
                except psutil.NoSuchProcess:
                    pass
                    
            time.sleep(2)

process_manager = ProcessManager(logs_dir=os.path.join(os.path.dirname(__file__), "..", "..", "..", "logs"))
