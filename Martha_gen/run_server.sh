#!/bin/bash
# RUN THIS to start the server and keep it alive

cd /home/ubuntu/clawd/Martha_gen

# Kill any old instances
pkill -f "python3 server.py" 2>/dev/null

# Start server in background with nohup
nohup python3 server.py > server.log 2>&1 &
SERVER_PID=$!

echo "Server started with PID: $SERVER_PID"
echo $SERVER_PID > server.pid

# Wait a moment
sleep 3

# Check if running
if curl -s -o /dev/null http://localhost:5000/; then
    echo "✅ Server is running at http://localhost:5000/"
else
    echo "❌ Server failed to start. Check server.log"
fi

# Also start auto-restart monitor
(nohup bash -c "while true; do
    sleep 30
    if ! curl -s -o /dev/null http://localhost:5000/; then
        cd /home/ubuntu/clawd/Martha_gen
        pkill -f 'python3 server.py' 2>/dev/null
        sleep 2
        nohup python3 server.py >> server.log 2>&1 &
        echo \"\$(date): Server restarted\" >> keepalive.log
    fi
done" > /dev/null 2>&1 &)

echo "✅ Auto-restart monitor running"
echo ""
echo "To check status: curl http://localhost:5000/"
echo "To view logs: tail -f /home/ubuntu/clawd/Martha_gen/server.log"
