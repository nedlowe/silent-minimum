import argparse
import curses
import locale
import time
from typing import Optional

from .life import Life


def _init_colors():
    if not curses.has_colors():
        return False
    curses.start_color()
    curses.use_default_colors()
    palette = [
        curses.COLOR_CYAN,
        curses.COLOR_GREEN,
        curses.COLOR_YELLOW,
        curses.COLOR_MAGENTA,
        curses.COLOR_BLUE,
        curses.COLOR_WHITE,
        curses.COLOR_RED,
    ]
    for i, color in enumerate(palette, start=1):
        curses.init_pair(i, color, -1)
    return True


def _color_for_age(age: int) -> int:
    if age <= 0:
        return 0
    band = 1 + min(6, (age - 1) // 3)
    return band


def _draw_status(stdscr, width: int, height: int, ms: int, generation: int, paused: bool):
    h, w = stdscr.getmaxyx()
    title = f"Game of Life  {width}x{height}  {ms}ms  gen:{generation}  {'PAUSED' if paused else 'RUNNING'}"
    pad = max(0, w - len(title) - 1)
    stdscr.addnstr(0, 0, title + (" " * pad), w - 1, curses.A_REVERSE)


def _draw_grid(stdscr, life: Life, top: int = 1, left: int = 0, cell_char: str = "█", use_color: bool = True):
    max_y, max_x = stdscr.getmaxyx()
    max_rows = max_y - top
    max_cols = max_x - left
    rows = min(life.height, max_rows)
    cols = min(life.width, max_cols)
    for y in range(rows):
        for x in range(cols):
            a = life.age(x, y)
            if a:
                color = _color_for_age(a)
                if use_color and color:
                    stdscr.addch(top + y, left + x, cell_char, curses.color_pair(color))
                else:
                    stdscr.addch(top + y, left + x, cell_char)
            else:
                stdscr.addch(top + y, left + x, ord(" "))


def _run(stdscr, width: int, height: int, ms: int, seed: int, ascii_only: bool):
    curses.curs_set(0)
    stdscr.nodelay(True)
    stdscr.timeout(0)
    stdscr.keypad(True)
    colors_ok = _init_colors()
    # Decide cell character based on locale unless ASCII forced
    enc = (locale.getpreferredencoding(False) or "").upper()
    wide_ok = enc.endswith("UTF-8") or enc.endswith("UTF8")
    cell_char = "#" if (ascii_only or not wide_ok) else "█"

    life = Life(width=width, height=height, seed=seed)
    delay = max(0, int(ms)) / 1000.0
    paused = False
    next_tick = time.monotonic()

    while True:
        ch = stdscr.getch()
        if ch != -1:
            if ch in (ord("q"), ord("Q")):
                break
            elif ch in (ord(" "), ord("p"), ord("P")):
                paused = not paused
            elif ch in (ord("n"), ord("N")):
                if paused:
                    life.step()
            elif ch in (ord("+"), ord("=")):
                delay = max(0.0, delay - 0.01)
            elif ch in (ord("-"), ord("_")):
                delay = min(5.0, delay + 0.01)
            elif ch == curses.KEY_RESIZE:
                pass

        now = time.monotonic()
        if not paused and now >= next_tick:
            life.step()
            next_tick = now + delay

        stdscr.erase()
        _draw_status(stdscr, width, height, int(delay * 1000), life.generation, paused)
        _draw_grid(stdscr, life, top=1, left=0, cell_char=cell_char, use_color=colors_ok)
        stdscr.refresh()
        curses.napms(1)


def run(argv: Optional[list[str]] = None) -> None:
    parser = argparse.ArgumentParser(add_help=True)
    parser.add_argument("--width", type=int, required=True)
    parser.add_argument("--height", type=int, required=True)
    parser.add_argument("--ms", type=int, required=True)
    parser.add_argument("--seed", type=int, required=True)
    parser.add_argument("--ascii", action="store_true", help="Force ASCII cells instead of Unicode block")
    args = parser.parse_args(argv)

    curses.wrapper(_run, args.width, args.height, args.ms, args.seed, args.ascii)
