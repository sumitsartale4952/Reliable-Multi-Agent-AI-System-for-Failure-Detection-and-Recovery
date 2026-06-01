"""
GRAPHHEAL — DETECTION PHASE
============================
Run this to execute all experiments and generate failure_log.json.

Usage:
    python run_experiments.py              # all 40 runs (10 per type)
    python run_experiments.py --type crash # only crash experiments
    python run_experiments.py --runs 3     # 3 per type (faster, cheaper)
    python run_experiments.py --type none --runs 2   # just 2 baseline runs

In a second terminal, watch live:
    python dashboard/live_view.py
"""

import sys
import time
import argparse
import traceback
import warnings

# Fix langchain.debug AttributeError by patching it before imports
try:
    import langchain
    if not hasattr(langchain, 'debug'):
        langchain.debug = False
except (ImportError, AttributeError):
    pass

try:
    from rich.console import Console
    from rich.rule import Rule
except ImportError:
    print("Run: pip install rich")
    sys.exit(1)

from config import TASK, EXPERIMENTS_PER_FAILURE_TYPE, RESULTS_DIR
from pipeline.graph import build_pipeline, get_initial_state
from logger.failure_logger import log_experiment, print_summary

from agents.validator          import run_validator_normal
from failures.crash_failure    import run_validator_crash
from failures.loop_failure     import run_validator_loop
from failures.garbage_failure  import run_validator_garbage

# Configure console for Windows compatibility
console = Console(force_terminal=True, width=100, legacy_windows=True)

VALIDATORS = {
    "none":    run_validator_normal,
    "crash":   run_validator_crash,
    "loop":    run_validator_loop,
    "garbage": run_validator_garbage,
}

LABELS = {
    "none":    "[green]BASELINE — no failure[/green]",
    "crash":   "[red]TYPE 1 — Node Crash[/red]",
    "loop":    "[yellow]TYPE 2 — Infinite Loop[/yellow]",
    "garbage": "[magenta]TYPE 3 — Garbage Output[/magenta]",
}


def run_one(run_num: int, failure_type: str) -> dict:
    """Runs a single experiment and logs it."""
    validator_fn = VALIDATORS[failure_type]
    pipeline     = build_pipeline(validator_fn)
    state        = get_initial_state(TASK)

    console.print(f"\n  Run #{run_num:02d}  |  {LABELS[failure_type]}")
    console.print(f"  {'─' * 50}")

    start          = time.time()
    error          = None
    writer_reached = False

    try:
        final_state    = pipeline.invoke(state)
        writer_reached = final_state.get("final_output") is not None
        duration       = time.time() - start

        if failure_type == "garbage":
            val = final_state.get("validation_output", "")
            if "INVALID_TOKEN" in val:
                console.print(
                    "  [magenta]WARNING: Corrupt validation data reached Writer.[/magenta]"
                )

        status = "[green]COMPLETED[/green]" if writer_reached else "[yellow]PARTIAL[/yellow]"
        console.print(f"  Result: {status}  |  Time: {duration:.2f}s")
        return log_experiment(run_num, failure_type, final_state, None, duration, writer_reached)

    except Exception as e:
        duration = time.time() - start
        error    = e
        etype    = type(e).__name__
        console.print(f"  Result: [red]FAILED ({etype})[/red]  |  Time: {duration:.2f}s")
        console.print(f"  Error:  [dim]{str(e)[:80]}[/dim]")
        console.print(f"  Writer reached: [red]NO[/red]  |  Work lost: [red]YES[/red]")
        return log_experiment(run_num, failure_type, state, error, duration, False)


def run_all(failure_types: list[str], runs_per_type: int):
    total = len(failure_types) * runs_per_type

    console.print(Rule("[bold]GraphHeal — Failure Detection Phase[/bold]"))
    console.print(f"  Task:            {TASK[:65]}...")
    console.print(f"  Failure types:   {', '.join(failure_types)}")
    console.print(f"  Runs per type:   {runs_per_type}")
    console.print(f"  Total runs:      {total}")
    console.print(f"  Output:          {RESULTS_DIR}/failure_log.json")
    console.print(Rule())

    run_num = 1
    for ft in failure_types:
        console.print(f"\n{Rule(f'[bold]{LABELS[ft]}[/bold]')}")
        for _ in range(runs_per_type):
            try:
                entry = run_one(run_num, ft)
                tag   = "DONE" if entry["pipeline_completed"] else "FAIL"
                console.print(f"  Logged → run #{run_num:02d} [{tag}]")
            except Exception as e:
                console.print(f"  [bold red]Runner error on run #{run_num}: {e}[/bold red]")
                traceback.print_exc()
            run_num += 1

    console.print(Rule())
    print_summary(f"{RESULTS_DIR}/failure_log.json")
    console.print(f"\n[bold green]All {total} experiments complete![/bold green]")
    console.print(f"Open [cyan]{RESULTS_DIR}/failure_log.json[/cyan] to view your data.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="GraphHeal Detection Phase")
    parser.add_argument(
        "--type",
        choices=["none", "crash", "loop", "garbage", "all"],
        default="all",
    )
    parser.add_argument("--runs", type=int, default=EXPERIMENTS_PER_FAILURE_TYPE)
    args = parser.parse_args()

    types = ["none", "crash", "loop", "garbage"] if args.type == "all" else [args.type]
    run_all(types, args.runs)