#!/bin/bash
# AV Training Courses - Server Startup Script

echo "🎓 Starting AV Training Courses..."

# LED Course on port 9005
echo "📦 Starting LED Course on port 9005..."
cd /home/ubuntu/clawd/led-course
python3 -m http.server 9005 --bind 0.0.0.0 > /dev/null 2>&1 &
echo "   LED Course started on http://localhost:9005"

# Audio Course on port 9003
echo "🎵 Starting Audio Course on port 9003..."
cd /home/ubuntu/clawd/audio-course
python3 -m http.server 9003 --bind 0.0.0.0 > /dev/null 2>&1 &
echo "   Audio Course started on http://localhost:9003"

# Matrix Course on port 9004
echo "📺 Starting Matrix Course on port 9004..."
cd /home/ubuntu/clawd/matrix-course
python3 -m http.server 9004 --bind 0.0.0.0 > /dev/null 2>&1 &
echo "   Matrix Course started on http://localhost:9004"

# Master Course on port 9000
echo "🔗 Starting Master Course on port 9000..."
cd /home/ubuntu/clawd/courses-master
python3 -m http.server 9000 --bind 0.0.0.0 > /dev/null 2>&1 &
echo "   Master Course started on http://localhost:9000"

sleep 2

echo ""
echo "✅ All courses are now running!"
echo ""
echo "Access URLs:"
echo "   Master Library:   http://localhost:9000"
echo "   Audio Systems:    http://localhost:9003"
echo "   Matrix Video:     http://localhost:9004"
echo "   LED Displays:     http://localhost:9005"
echo ""
echo "Press Ctrl+C to stop all servers"
