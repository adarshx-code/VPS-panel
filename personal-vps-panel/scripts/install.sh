#!/bin/bash
# VPS Panel Install Script for Termux/Debian

echo "Installing Personal VPS Panel dependencies..."

# Install required packages
apt-get update
apt-get install -y python3 python3-pip python3-venv sqlite3

# Create python virtual environment in backend
cd ../backend
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt || echo "Make sure requirements.txt exists or install manually."

echo "Installation complete!"
echo "Run scripts/start-vps.sh to launch the panel."
