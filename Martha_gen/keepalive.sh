#!/bin/bash
# Martha Gen Server Keep-Alive Script
# This script ensures the server stays running

SERVER_DIR="/home/ubuntu/clawd/Martha_gen"
LOG_FILE="$SERVER_DIR/server_keepalive.log"
PID_FILE="$SERVER_DIR/server.pid"

echo "$(date): Keep-alive script started" >> $LOG_FILE

while true; do
    # Check if server is running
    if ! pgrep -f "python3 server.py" > /dev/null; then
        echo "$(date): Server not running. Starting..." >> $LOG_FILE
        cd $SERVER_DIR
        nohup python3 server.py >> server.log 2>&1 &
        echo $! > $PID_FILE
        echo "$(date): Server started with PID $(cat $PID_FILE)" >> $LOG_FILE
    fi
    
    # Check if port 5000 is responding
    if ! curl -s -o /dev/null -w "%{http_code}" http://localhost:5000/ | grep -q "200"; then
        echo "$(date): Server not responding on port 5000. Restarting..." >> $LOG_FILE
        pkill -f "python3 server.py" 2>/dev/null
        sleep 2
        cd $SERVER_DIR
        nohup python3 server.py >> server.log 2>&1 &
        echo $! > $PID_FILE
        echo "$(date): Server restarted with PID $(cat $PID_FILE)" >> $LOG_FILE
    fi
    
    # Check every 30 seconds
    sleep 30
done
