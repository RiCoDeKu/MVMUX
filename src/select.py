import curses
from src.classes import ProcessInfo #type: ignore

def safe_addstr(stdscr, y: int, x: int, text: str, attr: int = curses.A_NORMAL) -> None:
    height, width = stdscr.getmaxyx()
    if y < 0 or y >= height or x < 0 or x >= width:
        return

    max_length = width - x - 1
    if max_length <= 0:
        return

    try:
        stdscr.addnstr(y, x, text, max_length, attr)
    except curses.error:
        pass

def format_process_line(marker: str, process: ProcessInfo) -> str:
    return (
        f"{marker}"
        f"{process.pid:<8} "
        f"{process.tty:<10} "
        f"{process.stat:<6} "
        f"{process.start_time:<24} "
        f"{process.args}"
    )
    
def choose_process(title: str, processes: list[ProcessInfo]) -> int | None:
    def _menu(stdscr):
        try:
            curses.curs_set(0)
        except curses.error:
            pass

        stdscr.keypad(True)
        curses.start_color()
        curses.use_default_colors()
        curses.init_pair(1, curses.COLOR_GREEN, -1)
        curses.init_pair(2, curses.COLOR_YELLOW, -1)

        selected = 0
        top = 0

        while True:
            height, width = stdscr.getmaxyx()
            visible_rows = max(1, height - 5)

            if selected < top:
                top = selected
            elif selected >= top + visible_rows:
                top = selected - visible_rows + 1

            stdscr.clear()

            if height < 6 or width < 60:
                safe_addstr(stdscr, 0, 0, "Terminal is too small.")
                safe_addstr(stdscr, 1, 0, "Press q or Esc to cancel.")
                stdscr.refresh()
                key = stdscr.getch()
                if key in (27, ord("q")):
                    return None
                continue

            safe_addstr(stdscr, 0, 0, f"[{title}]", curses.color_pair(1) | curses.A_BOLD)
            safe_addstr(stdscr, 1, 0, "Use Up/Down and Enter. Press q or Esc to cancel.")
            safe_addstr(stdscr, 3, 0, "PID      TTY        STAT   STARTED                   COMMAND", curses.color_pair(2))

            visible_processes = processes[top : top + visible_rows]
            for offset, process in enumerate(visible_processes):
                index = top + offset
                marker = "> " if index == selected else "  "
                attr = curses.A_REVERSE if index == selected else curses.A_NORMAL
                line = format_process_line(marker, process)
                safe_addstr(stdscr, offset + 4, 0, line, attr)

            stdscr.refresh()
            key = stdscr.getch()

            if key == curses.KEY_UP:
                selected = (selected - 1) % len(processes)
            elif key == curses.KEY_DOWN:
                selected = (selected + 1) % len(processes)
            elif key == curses.KEY_PPAGE:
                selected = max(0, selected - visible_rows)
            elif key == curses.KEY_NPAGE:
                selected = min(len(processes) - 1, selected + visible_rows)
            elif key == curses.KEY_HOME:
                selected = 0
            elif key == curses.KEY_END:
                selected = len(processes) - 1
            elif key in (curses.KEY_ENTER, 10, 13):
                return processes[selected].pid
            elif key in (27, ord("q")):
                return None

    return curses.wrapper(_menu)

def confirm_process(process: ProcessInfo) -> bool:
    print("Selected process:")
    print(f"  PID:  {process.pid}")
    print(f"  TTY:  {process.tty}")
    print(f"  STAT: {process.stat}")
    print(f"  STARTED: {process.start_time}")
    print(f"  CMD:  {process.args}")
    print()
    print("Tip: interactive processes are usually safer to move after Ctrl-Z/bg.")
    answer = input("Move this process into tmux? [y/N]: ").strip().lower()
    return answer in {"y", "yes"}