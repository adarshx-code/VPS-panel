#!/bin/bash
# VPS Panel Restart Script

DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"

echo "Restarting Personal VPS Panel..."
bash "$DIR/stop-vps.sh"
sleep 2
bash "$DIR/start-vps.sh"
