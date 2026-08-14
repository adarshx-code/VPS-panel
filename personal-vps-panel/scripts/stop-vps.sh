#!/bin/bash
# VPS Panel Stop Script

DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
PID_FILE="$DIR/../logs/panel.pid"

if [ -f "$PID_FILE" ]; then
    PID=$(cat "$PID_FILE")
    if ps -p $PID > /dev/null; then
        echo "Stopping Personal VPS Panel (PID $PID)..."
        kill -15 $PID
        
        # Wait for graceful shutdown
        for i in {1..5}; do
            if ! ps -p $PID > /dev/null; then
                break
            fi
            sleep 1
        done
        
        # Force kill if still running
        if ps -p $PID > /dev/null; then
            echo "Process did not stop gracefully, force killing..."
            kill -9 $PID
        fi
        
        rm -f "$PID_FILE"
        echo "Personal VPS Panel stopped."
    else
        echo "Process $PID not found. Cleaning up stale PID file."
        rm -f "$PID_FILE"
    fi
else
    echo "VPS Panel is not running (PID file not found)."
fi

# Release wake lock if running in Termux
if command -v termux-wake-unlock &> /dev/null; then
    termux-wake-unlock
    echo "Termux wake lock released."
fi
