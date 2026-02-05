#!/bin/bash
# XVFB WRAPPER - Runs browser automation with virtual display

export DISPLAY=:99

# Start Xvfb
Xvfb :99 -screen 0 1024x768x16 > /dev/null 2>&1 &
XVFB_PID=$!

# Wait for Xvfb
sleep 2

# Run the Python script
cd /home/ubuntu/clawd/auto_uploader
python3 "$@"

# Kill Xvfb
kill $XVFB_PID 2>/dev/null
