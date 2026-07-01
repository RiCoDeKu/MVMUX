import sys

def warn_ptrace_scope() -> None:
    path = "/proc/sys/kernel/yama/ptrace_scope"
    try:
        with open(path, "r", encoding="utf-8") as f:
            value = f.read().strip()
    except OSError:
        return

    if value and value != "0":
        print(
            f"Warning: {path} is {value}. reptyr may fail with 'Operation not permitted'.",
            file=sys.stderr,
        )