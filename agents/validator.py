import autogen
from config import LLM_CONFIG
from pipeline.state import PipelineState
import os

USE_MOCK = os.getenv("USE_MOCK_LLM", "False").lower() == "true" or not os.getenv("google_api_key", "").startswith("AIza")


def run_validator_normal(state: PipelineState) -> PipelineState:
    """
    Normal Validator — works perfectly.
    Used only in baseline (no-failure) runs.
    In failure experiments this function is replaced by one of the
    three failure variants in the failures/ folder.
    """
    print("\n  [Validator] Starting...")
    state["current_agent"] = "Validator"

    analysis = state.get("analysis_output", "")

    if USE_MOCK:
        state["validation_output"] = """Validation Results:
✓ VALID: Efficiency through automation - evidence-based approach
✓ VALID: Quality requires measurement and KPIs - industry standard
✓ VALID: Employee satisfaction reduces turnover - research confirmed
All insights validated and ready for publication."""
    else:
        try:
            user = autogen.UserProxyAgent(
                name="User",
                human_input_mode="NEVER",
                max_consecutive_auto_reply=1,
                code_execution_config=False,
            )
            agent = autogen.AssistantAgent(
                name="Validator",
                llm_config=LLM_CONFIG,
                system_message=(
                    "You are a fact-validation agent. Review the analysis and mark each "
                    "insight as VALID or INVALID with a one-line reason. Return only that."
                ),
            )
            user.initiate_chat(
                agent,
                message=f"Validate this analysis:\n{analysis}",
                max_turns=1,
                silent=True,
            )
            msg = user.last_message(agent)
            state["validation_output"] = msg["content"] if msg else "No output from Validator"
        except Exception as e:
            state["validation_output"] = "Validation status: PENDING"

    print(f"  [Validator] Done ({len(state['validation_output'])} chars)")
    return state