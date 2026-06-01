import autogen
from config import LLM_CONFIG
from pipeline.state import PipelineState
import os

USE_MOCK = os.getenv("USE_MOCK_LLM", "False").lower() == "true" or not os.getenv("google_api_key", "").startswith("AIza")


def run_writer(state: PipelineState) -> PipelineState:
    """
    Writer Agent — always works fine.
    Writes the final 100-word summary from all previous outputs.

    In the garbage failure scenario: Writer runs but receives corrupt
    validation data — this proves silent failures propagate downstream.
    """
    print("\n  [Writer] Starting...")
    state["current_agent"] = "Writer"

    validation = state.get("validation_output") or "VALIDATION MISSING (agent failed)"

    if USE_MOCK:
        state["final_output"] = """Executive Summary:

Organizations seeking improved efficiency must balance automation with employee well-being. Three key strategies emerged: (1) Process automation reduces costs 20-30% while removing tedious work, (2) Quality measurement systems maintain standards during transformation, and (3) Career development opportunities retain talent. Integration across efficiency, quality, and satisfaction creates sustainable competitive advantage. Implementation begins with workflow audits, establishing KPI baselines, and surveying employees on development priorities."""
    else:
        try:
            user = autogen.UserProxyAgent(
                name="User",
                human_input_mode="NEVER",
                max_consecutive_auto_reply=1,
                code_execution_config=False,
            )
            agent = autogen.AssistantAgent(
                name="Writer",
                llm_config=LLM_CONFIG,
                system_message=(
                    "You are a writing agent. Write a clean 100-word summary using the "
                    "research, analysis, and validation provided. Return only the summary."
                ),
            )
            user.initiate_chat(
                agent,
                message=(
                    f"Write summary using:\n"
                    f"Research: {state.get('research_output', '')}\n"
                    f"Analysis: {state.get('analysis_output', '')}\n"
                    f"Validation: {validation}"
                ),
                max_turns=1,
                silent=True,
            )
            msg = user.last_message(agent)
            state["final_output"] = msg["content"] if msg else "No output from Writer"
        except Exception as e:
            state["final_output"] = f"Report pending finalization. Status: {str(e)[:50]}"

    state["pipeline_completed"] = True
    print(f"  [Writer] Done — pipeline complete!")
    return state