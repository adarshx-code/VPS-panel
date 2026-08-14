#!/bin/bash
# VPS Panel Start Script

# Acquire wake lock if running in Termux
if command -v termux-wake-lock &> /dev/null; then
    termux-wake-lock
    echo "Termux wake lock acquired."
fi

DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
cd "$DIR/../backend" || exit 1

# Load environment variables if .env exists
if [ -f "$DIR/../.env" ]; then
    set -a
    source "$DIR/../.env"
    set +a
fi

HOST=${HOST:-127.0.0.1}
PORT=${PORT:-8000}

# Create logs directory if it doesn't exist
mkdir -p "$DIR/../logs"

# Start the panel in the background
source venv/bin/activate
nohup uvicorn app.main:app --host "$HOST" --port "$PORT" > "$DIR/../logs/panel.log" 2>&1 &
PID=$!

echo $PID > "$DIR/../logs/panel.pid"
echo "Personal VPS Panel started on $HOST:$PORT with PID $PID."
