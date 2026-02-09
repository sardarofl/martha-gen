#!/bin/bash
while true; do
  if ! pgrep -f "python3 run.py" >/dev/null; then
    cd /home/ubuntu/clawd/Martha_gen_alpha || exit 1
    nohup python3 run.py >> app.log 2>&1 &
  fi
  sleep 5
done
