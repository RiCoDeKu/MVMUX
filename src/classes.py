from dataclasses import dataclass

@dataclass(frozen=True)
class ProcessInfo:
    pid: int
    ppid: int
    tty: str
    stat: str
    command: str
    args: str
    start_time: str = ""