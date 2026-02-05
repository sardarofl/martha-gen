#!/usr/bin/env python3
import os
import time
import subprocess
import signal
from pathlib import Path

ROOT = Path('/home/ubuntu/clawd/Martha_gen_alpha')
WATCH_EXTS = {'.py', '.html', '.css', '.js'}
IGNORE_DIRS = {'venv', '__pycache__', 'uploads', 'instance', '.git'}
POLL_INTERVAL = 2

run_proc = None
sched_proc = None


def iter_files():
    for p in ROOT.rglob('*'):
        if p.is_dir():
            if p.name in IGNORE_DIRS:
                # Skip entire directory
                dirs = [p]
                continue
        if any(part in IGNORE_DIRS for part in p.parts):
            continue
        if p.is_file() and p.suffix in WATCH_EXTS:
            yield p


def snapshot():
    return {str(p): p.stat().st_mtime for p in iter_files()}


def start_services():
    global run_proc, sched_proc
    env = os.environ.copy()
    env.setdefault('PORT', '7000')
    run_proc = subprocess.Popen(['python3', 'run.py'], cwd=str(ROOT), stdout=open(ROOT/'app.log', 'a'), stderr=subprocess.STDOUT, env=env)
    sched_proc = subprocess.Popen(['python3', 'scheduler_daemon.py'], cwd=str(ROOT), stdout=open(ROOT/'scheduler.log', 'a'), stderr=subprocess.STDOUT, env=env)
    print('Started run.py and scheduler_daemon.py')


def stop_services():
    global run_proc, sched_proc
    for proc in [run_proc, sched_proc]:
        if proc and proc.poll() is None:
            try:
                proc.send_signal(signal.SIGTERM)
                proc.wait(timeout=5)
            except Exception:
                proc.kill()
    run_proc = None
    sched_proc = None


def restart_services():
    stop_services()
    start_services()


def main():
    last = snapshot()
    start_services()
    while True:
        time.sleep(POLL_INTERVAL)
        now = snapshot()
        if now != last:
            print('Change detected. Restarting...')
            restart_services()
            last = now


if __name__ == '__main__':
    main()
