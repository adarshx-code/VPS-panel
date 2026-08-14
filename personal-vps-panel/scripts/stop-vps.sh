#!/bin/bash
# VPS Panel Stop Script

DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
PID_FILE="$DIR/../logs/panel.pid"

if [ -f "$PID_FILE" ]; then
    PID=$(cat "$PID_FILE")
    kill $PID
    rm "$PID_FILE"
    echo "Personal VPS Panel (PID $PID) stopped."
else
    echo "VPS Panel is not running (PID file not found)."
fi

# Release wake lock if running in Termux
if command -v termux-wake-unlock &> /dev/null; then
    termux-wake-unlock
    echo "Termux wake lock released."
fi
