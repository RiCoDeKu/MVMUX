import shutil
import sys

def check_dependencies() -> bool:
    missing = [command for command in ("tmux", "reptyr") if shutil.which(command) is None]
    if not missing:
        return True

    print("Missing required command(s): " + ", ".join(missing), file=sys.stderr)
    return False