from pipeline.state import PipelineState


def run_validator_crash(state: PipelineState) -> PipelineState:
    """
    FAILURE TYPE 1 — Node Crash
    ===========================
    What it simulates:
      API timeout, service down, out-of-memory, tool call exception.

    What happens to the pipeline:
      RuntimeError is raised → LangGraph has no handler → entire
      pipeline crashes → Writer never runs → all Researcher +
      Analyst work is lost → human must manually restart.

    Expected result in your paper:
      Pipeline stopped = 100%  |  Task completed = 0%
    """
    print("\n  [Validator] Starting validation...")
    state["current_agent"] = "Validator"
    print("  [Validator] Connecting to validation API...")
    print("  [Validator] ERROR: Connection timed out after 30s")

    # THIS is the failure — no recovery, no fallback
    raise RuntimeError(
        "Validator agent crashed: API connection timeout. "
        "Service unavailable. No fallback configured."
    )