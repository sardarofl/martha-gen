#!/bin/bash
# Martha_gen Server Monitor - Restarts if dead or unresponsive
# Run this via cron every 2 minutes: */2 * * * * /home/ubuntu/clawd/Martha_gen/monitor.sh

SERVER_DIR="/home/ubuntu/clawd/Martha_gen"
LOG_FILE="$SERVER_DIR/monitor.log"
PID_FILE="$SERVER_DIR/server.pid"

cd "$SERVER_DIR"

# Check if server process exists and is responding
if ! curl -s -o /dev/null --max-time 5 http://localhost:5000/ 2>/dev/null; then
    echo "$(date): Server not responding. Killing old processes..." >> "$LOG_FILE"
    
    # Kill any existing python server processes
    pkill -f "python3 server.py" 2>/dev/null
    sleep 2
    
    # Start fresh
    nohup python3 server.py > server.log 2>&1 &
    NEW_PID=$!
    echo "$NEW_PID" > "$PID_FILE"
    
    # Wait and verify
    sleep 5
    if curl -s -o /dev/null --max-time 5 http://localhost:5000/ 2>/dev/null; then
        echo "$(date): Server restarted successfully (PID: $NEW_PID)" >> "$LOG_FILE"
    else
        echo "$(date): FAILED to restart server!" >> "$LOG_FILE"
    fi
else
    # Server is healthy - log occasionally (every 10 checks)
    if [ $(( $(date +%s) % 600 )) -lt 120 ]; then
        echo "$(date): Server healthy (PID: $(cat $PID_FILE 2>/dev/null || echo 'unknown'))" >> "$LOG_FILE"
    fi
fi
