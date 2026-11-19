#!/usr/bin/env python3
"""Ferme le launch et ses descendants, y compris les processus Gazebo détachés."""
import os
import signal
import subprocess
import sys
import time

root = int(sys.argv[1])
rows = subprocess.check_output(['ps', '-eo', 'pid=,ppid='], text=True).splitlines()
pairs = [tuple(map(int, row.split())) for row in rows]
pids = {root}
while True:
    children = {pid for pid, parent in pairs if parent in pids}
    expanded = pids | children
    if expanded == pids:
        break
    pids = expanded

def send(pid, sig):
    try:
        os.kill(pid, sig)
    except ProcessLookupError:
        pass

send(root, signal.SIGINT)
time.sleep(2)
for pid in pids:
    send(pid, signal.SIGTERM)
time.sleep(1)
for pid in pids:
    send(pid, signal.SIGKILL)
