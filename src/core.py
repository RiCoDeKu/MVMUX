import os
import shlex
import subprocess
from src.util import unique_tmux_session_name #type: ignore

def build_tmux_command(pid: int) -> list[str]:
    reptyr_command = build_reptyr_shell_command(pid)

    if os.environ.get("TMUX"):
        return ["tmux", "new-window", "-n", f"mvmux-{pid}", reptyr_command]

    session_name = unique_tmux_session_name(f"mvmux-{pid}")
    return ["tmux", "new-session", "-s", session_name, reptyr_command]

def build_reptyr_shell_command(pid: int) -> str:
    inner = (
        f"reptyr -T {pid}; "
        "status=$?; "
        "printf '\\n[mvmux] reptyr exited with status %s\\n' \"$status\"; "
        "exec bash -l"
    )
    return "bash -lc " + shlex.quote(inner)

def move_to_tmux(pid: int, dry_run: bool = False) -> int:
    tmux_command = build_tmux_command(pid)
    if dry_run:
        print(" ".join(shlex.quote(part) for part in tmux_command))
        return 0

    return subprocess.run(tmux_command).returncode