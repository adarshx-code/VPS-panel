#!/bin/bash
# VPS Panel Install Script for Termux/Debian

echo "Installing Personal VPS Panel dependencies..."

# Detect environment
if [ -n "$TERMUX_VERSION" ]; then
    echo "Detected Termux environment. Using pkg..."
    pkg update
    pkg install -y python sqlite clang make libffi
    PYTHON_CMD="python"
else
    echo "Detected Debian/Ubuntu environment. Using apt-get..."
    apt-get update
    apt-get install -y python3 python3-pip python3-venv sqlite3
    PYTHON_CMD="python3"
fi

# Resolve script directory to allow running from anywhere
DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
cd "$DIR/../backend" || exit 1

echo "Setting up Python virtual environment..."
$PYTHON_CMD -m venv venv
source venv/bin/activate
pip install -r requirements.txt || echo "Make sure requirements.txt exists or install manually."

echo "Installation complete!"
echo "Run scripts/start-vps.sh to launch the panel."
