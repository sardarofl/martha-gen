#!/bin/bash
# Auto-start Martha server - run this to start the keep-alive

cd /home/ubuntu/clawd/Martha_gen

# Kill any existing
pkill -f "python3 server.py" 2>/dev/null
pkill -f "keepalive.sh" 2>/dev/null
sleep 2

# Start keep-alive in background
nohup bash -c 'while true; do
    if ! curl -s -o /dev/null http://localhost:5000/; then
        pkill -f "python3 server.py" 2>/dev/null
        sleep 2
        cd /home/ubuntu/clawd/Martha_gen && python3 server.py >> server.log 2>&1 &
        echo "$(date): Server restarted" >> keepalive.log
    fi
    sleep 30
done' > /dev/null 2>&1 &

echo "Keep-alive started. Server will auto-restart if it crashes."
echo "Check status with: curl http://localhost:5000/"
