import argparse
import shlex
from src.classes import ProcessInfo 

def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Move one of your terminal-attached Python processes into tmux with reptyr."
    )
    parser.add_argument(
        "--all",
        action="store_true",
        help="include Python processes without a TTY",
    )
    parser.add_argument(
        "--include-tmux",
        action="store_true",
        help="include Python processes that are already attached to tmux panes",
    )
    parser.add_argument(
        "--no-confirm",
        action="store_true",
        help="run reptyr immediately after selecting a process",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="print the tmux command instead of running it",
    )
    return parser.parse_args()

def parse_ps_line(line: str) -> ProcessInfo | None:
    parts = line.strip().split(None, 5)
    if len(parts) < 5:
        return None

    if len(parts) == 5:
        pid, ppid, tty, stat, command = parts
        args = command
    else:
        pid, ppid, tty, stat, command, args = parts

    try:
        return ProcessInfo(
            pid=int(pid),
            ppid=int(ppid),
            tty=tty,
            stat=stat,
            command=command,
            args=args,
        )
    except ValueError:
        return None
    
def parse_reptyr_target_pid(command_line: str) -> int | None:
    try:
        args = shlex.split(command_line)
    except ValueError:
        args = command_line.split()

    for arg in reversed(args):
        if arg.isdigit():
            return int(arg)

    return None