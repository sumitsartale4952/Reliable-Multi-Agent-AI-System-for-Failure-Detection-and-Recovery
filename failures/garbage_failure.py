from pipeline.state import PipelineState


def run_validator_garbage(state: PipelineState) -> PipelineState:
    """
    FAILURE TYPE 3 — Garbage Output (Silent Failure)
    =================================================
    What it simulates:
      LLM hallucinates wrong format, JSON parse fails silently,
      agent returns an error string instead of actual validation.

    What happens to the pipeline:
      NO exception is raised. Pipeline continues normally.
      Writer receives corrupt garbage as its validation input.
      Final output appears to succeed but is meaningless.
      This is the most dangerous failure — it looks like success.

    Expected result in your paper:
      Pipeline stopped = 0%  |  Task "completed" = 100%
      BUT output_quality = CORRUPTED for all 10 runs
      This proves silent failures are invisible without detection.
    """
    print("\n  [Validator] Starting validation...")
    state["current_agent"] = "Validator"
    print("  [Validator] Validation complete.")  # lies — it didn't actually validate

    # Agent writes garbage silently — no error, no warning
    state["validation_output"] = (
        "{'status': null, 'error': 'context_length_exceeded', "
        "'retry': true, 'facts': [], 'confidence': -1, "
        "'raw': '\\x00\\x00INVALID_TOKEN\\x00'}"
    )

    print("  [Validator] Output written.")  # pipeline continues with garbage
    return state