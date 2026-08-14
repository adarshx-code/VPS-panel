#!/bin/bash
# VPS Panel Start Script

# Acquire wake lock if running in Termux
if command -v termux-wake-lock &> /dev/null; then
    termux-wake-lock
    echo "Termux wake lock acquired."
fi

DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
cd "$DIR/../backend"

# Start the panel in the background
source venv/bin/activate
nohup uvicorn app.main:app --host 0.0.0.0 --port 8000 > ../logs/panel.log 2>&1 &
PID=$!

echo $PID > ../logs/panel.pid
echo "Personal VPS Panel started on port 8000 with PID $PID."
