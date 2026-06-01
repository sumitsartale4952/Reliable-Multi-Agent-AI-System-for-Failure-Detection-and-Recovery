"""
Live terminal dashboard — shows experiments as they run.

Open a SECOND terminal and run:
    cd graphheal
    python dashboard/live_view.py

It watches results/failure_log.json and refreshes every 2 seconds.
"""

import json
import os
import sys
import time

try:
    from rich.console import Console
    from rich.table import Table
    from rich.live import Live
    from rich.panel import Panel
    from rich.text import Text
    from rich import box
except ImportError:
    print("Install rich first:  pip install rich")
    sys.exit(1)

LOG_PATH = os.path.join("results", "failure_log.json")
console  = Console()

COLORS = {"none": "green", "crash": "red", "loop": "yellow", "garbage": "magenta"}
ICONS  = {True: "[green]✓[/green]", False: "[red]✗[/red]"}


def load() -> list:
    if not os.path.exists(LOG_PATH):
        return []
    with open(LOG_PATH) as f:
        try:
            return json.load(f)
        except Exception:
            return []


def make_table(logs: list) -> Table:
    t = Table(
        title="GraphHeal — Failure Detection Live View",
        box=box.ROUNDED,
        show_header=True,
        header_style="bold white",
        border_style="blue",
    )
    t.add_column("#",            width=4,  justify="right")
    t.add_column("Failure type", width=11)
    t.add_column("Stopped?",     width=9,  justify="center")
    t.add_column("Writer ran?",  width=10, justify="center")
    t.add_column("Completed?",   width=11, justify="center")
    t.add_column("Time",         width=7,  justify="right")
    t.add_column("Quality / Error", width=34)

    for e in logs[-25:]:
        ft  = e["failure_type"]
        col = COLORS.get(ft, "white")
        err = (e.get("error_message") or e.get("output_quality") or "")[:32]

        t.add_row(
            str(e["run_number"]),
            f"[{col}]{ft}[/{col}]",
            ICONS[not e["pipeline_stopped"]],
            ICONS[e["writer_reached"]],
            ICONS[e["pipeline_completed"]],
            f"{e['duration_seconds']}s",
            f"[dim]{err}[/dim]",
        )
    return t


def make_panel(logs: list) -> Panel:
    if not logs:
        return Panel("Waiting for experiments...", title="Summary", border_style="blue")

    by_type: dict[str, list] = {}
    for e in logs:
        by_type.setdefault(e["failure_type"], []).append(e)

    lines = Text()
    for ft in ["none", "crash", "loop", "garbage"]:
        entries = by_type.get(ft, [])
        if not entries:
            continue
        n       = len(entries)
        stopped = sum(1 for e in entries if e["pipeline_stopped"])
        done    = sum(1 for e in entries if e["pipeline_completed"])
        col     = COLORS.get(ft, "white")
        lines.append(f"{ft.upper():10}", style=f"bold {col}")
        lines.append(f"  runs={n}  stopped={stopped}/{n}  done={done}/{n}\n")

    return Panel(lines, title=f"Summary  ({len(logs)} runs)", border_style="blue")


def main():
    console.print("[bold blue]GraphHeal Dashboard[/bold blue] — watching results/failure_log.json")
    console.print("Ctrl+C to quit\n")

    with Live(console=console, refresh_per_second=0.5, screen=False) as live:
        while True:
            logs = load()
            from rich.columns import Columns
            live.update(Columns([make_table(logs), make_panel(logs)]))
            time.sleep(2)


if __name__ == "__main__":
    main()