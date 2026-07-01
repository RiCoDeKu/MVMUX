import os
import subprocess
from dataclasses import replace

from src.classes import ProcessInfo 
from src.parse import parse_ps_line
from src.util import get_tmux_ttys, get_tmux_reptyr_target_pids, normalize_tty, is_python_process, get_process_start_time

def list_python_processes(
    include_detached: bool = False,
    include_tmux: bool = False,
) -> list[ProcessInfo]:
    current_pid = os.getpid()
    tmux_ttys = set() if include_tmux else get_tmux_ttys()
    tmux_reptyr_targets = set() if include_tmux else get_tmux_reptyr_target_pids(tmux_ttys)
    result = subprocess.run(
        [
            "ps",
            "-u",
            str(os.getuid()),
            "-o",
            "pid=,ppid=,tty=,stat=,comm=,args=",
        ],
        check=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
    )

    processes: list[ProcessInfo] = []
    for line in result.stdout.splitlines():
        process = parse_ps_line(line)
        if process is None:
            continue
        if process.pid == current_pid:
            continue
        if "mvmux.py" in process.args:
            continue
        if not include_detached and process.tty == "?":
            continue
        if normalize_tty(process.tty) in tmux_ttys:
            continue
        if process.pid in tmux_reptyr_targets:
            continue
        if not is_python_process(process):
            continue
        processes.append(replace(process, start_time=get_process_start_time(process.pid)))

    return sorted(processes, key=lambda process: process.pid)