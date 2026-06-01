import time
from pipeline.state import PipelineState
from config import LOOP_TIMEOUT_SECONDS


def run_validator_loop(state: PipelineState) -> PipelineState:
    """
    FAILURE TYPE 2 — Infinite Loop / Hang
    ======================================
    What it simulates:
      LLM enters endless reasoning loop, tool call never returns,
      agent waits for a response that never comes.

    What happens to the pipeline:
      Pipeline hangs at Validator node indefinitely. No error is
      raised. No output. Writer never reached. In a real system,
      a human must kill the process manually.

    We simulate with a timed loop so experiments complete in finite
    time — but the detection logic is identical.

    Expected result in your paper:
      Pipeline stopped = 100%  |  Task completed = 0%  |  Avg hang time = Xs
    """
    print("\n  [Validator] Starting validation...")
    state["current_agent"] = "Validator"
    print("  [Validator] Running deep fact-check... (no timeout configured)")

    start = time.time()
    while True:
        elapsed = time.time() - start
        print(f"  [Validator] Still running... {elapsed:.1f}s elapsed", end="\r")
        time.sleep(0.5)
        if elapsed > LOOP_TIMEOUT_SECONDS:
            # In a real system with no monitoring, this NEVER breaks.
            # We break it here only so the experiment can log and continue.
            raise TimeoutError(
                f"Validator hung for {elapsed:.1f}s with no output. "
                "Detected as infinite loop — pipeline blocked."
            )