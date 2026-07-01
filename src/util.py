import subprocess
import os
import shutil

from src.classes import ProcessInfo #type: ignore
from src.parse import parse_reptyr_target_pid #type: ignore

def normalize_tty(tty: str) -> str:
    if not tty or tty == "?":
        return tty
    return tty.removeprefix("/dev/")

def is_python_process(process: ProcessInfo) -> bool:
    command = process.command.lower()
    first_arg = process.args.split(None, 1)[0] if process.args else process.command
    executable = os.path.basename(first_arg).lower()
    return command.startswith("python") or executable.startswith("python")

def get_process_start_time(pid: int) -> str:
    result = subprocess.run(
        ["ps", "-p", str(pid), "-o", "lstart="],
        stdout=subprocess.PIPE,
        stderr=subprocess.DEVNULL,
        text=True,
    )
    start_time = result.stdout.strip()
    return start_time or "unknown"

def get_tmux_ttys() -> set[str]:
    if shutil.which("tmux") is None:
        return set()

    result = subprocess.run(
        ["tmux", "list-panes", "-a", "-F", "#{pane_tty}"],
        stdout=subprocess.PIPE,
        stderr=subprocess.DEVNULL,
        text=True,
    )
    if result.returncode != 0:
        return set()

    return {
        normalized
        for line in result.stdout.splitlines()
        if (normalized := normalize_tty(line.strip()))
    }

def get_tmux_reptyr_target_pids(tmux_ttys: set[str]) -> set[int]:
    if not tmux_ttys:
        return set()

    result = subprocess.run(
        [
            "ps",
            "-u",
            str(os.getuid()),
            "-o",
            "tty=,comm=,args=",
        ],
        stdout=subprocess.PIPE,
        stderr=subprocess.DEVNULL,
        text=True,
    )
    if result.returncode != 0:
        return set()

    target_pids: set[int] = set()
    for line in result.stdout.splitlines():
        parts = line.strip().split(None, 2)
        if len(parts) < 3:
            continue

        tty, command, command_line = parts
        if normalize_tty(tty) not in tmux_ttys:
            continue
        if command != "reptyr":
            continue

        target_pid = parse_reptyr_target_pid(command_line)
        if target_pid is not None:
            target_pids.add(target_pid)

    return target_pids

def tmux_session_exists(name: str) -> bool:
    return (
        subprocess.run(
            ["tmux", "has-session", "-t", name],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        ).returncode
        == 0
    )
    
def unique_tmux_session_name(base_name: str) -> str:
    candidate = base_name
    suffix = 1
    while tmux_session_exists(candidate):
        candidate = f"{base_name}-{suffix}"
        suffix += 1
    return candidate
