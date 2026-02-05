#!/bin/bash
cd /home/ubuntu/clawd/Martha_gen_alpha
export PORT=${PORT:-7000}
nohup python3 run.py > app.log 2>&1 &
nohup python3 scheduler_daemon.py > scheduler.log 2>&1 &
echo "Martha Gen Alpha running on port $PORT"
echo "Scheduler started"
