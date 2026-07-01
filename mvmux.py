#!/usr/bin/env python3
from __future__ import annotations
import sys

from src.constants import COLORS #type: ignore
from src.parse import parse_args #type: ignore
from src.dependent import check_dependencies #type: ignore
from src.warning import warn_ptrace_scope #type: ignore
from src.fetch import list_python_processes #type: ignore
from src.select import choose_process, confirm_process #type: ignore
from src.core import move_to_tmux #type: ignore

def main() -> int:
    args = parse_args()

    if not check_dependencies():
        return 1

    warn_ptrace_scope()

    processes = list_python_processes(
        include_detached=args.all,
        include_tmux=args.include_tmux,
    )
    if not processes:
        print(f"{COLORS['RED']}{COLORS['BOLD']}No python processes found.{COLORS['RESET']}", file=sys.stderr)
        return 1

    selected_pid = choose_process("Select Python process", processes)
    if selected_pid is None:
        print("Canceled.")
        return 1

    selected_process = next(process for process in processes if process.pid == selected_pid)
    if not args.no_confirm and not confirm_process(selected_process):
        print("Canceled.")
        return 1

    return move_to_tmux(selected_process.pid, dry_run=args.dry_run)

if __name__ == "__main__":
    raise SystemExit(main())
