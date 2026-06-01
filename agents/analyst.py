import autogen
from config import LLM_CONFIG
from pipeline.state import PipelineState
import os

USE_MOCK = os.getenv("USE_MOCK_LLM", "False").lower() == "true" or not os.getenv("google_api_key", "").startswith("AIza")


def run_analyst(state: PipelineState) -> PipelineState:
    """
    Analyst Agent — always works fine.
    Reads research output and produces top 3 insights.
    """
    print("\n  [Analyst] Starting...")
    state["current_agent"] = "Analyst"

    research = state.get("research_output", "")

    if USE_MOCK:
        state["analysis_output"] = f"""Analysis of research findings:

1. EFFICIENCY: Process automation can reduce operational costs by 20-30%
   - Implement RPA tools for repetitive tasks
   - Review bottlenecks in current workflows

2. QUALITY: Maintaining quality while improving efficiency requires proactive measurement
   - Set up real-time KPI dashboards
   - Train staff on quality standards

3. EMPLOYEE SATISFACTION: Balancing efficiency with job satisfaction prevents burnout
   - Ensure automation removes tedious work, not meaningful work
   - Provide clear career paths and development opportunities"""
    else:
        try:
            user = autogen.UserProxyAgent(
                name="User",
                human_input_mode="NEVER",
                max_consecutive_auto_reply=1,
                code_execution_config=False,
            )
            agent = autogen.AssistantAgent(
                name="Analyst",
                llm_config=LLM_CONFIG,
                system_message=(
                    "You are an analysis agent. From the research notes, identify the 3 most "
                    "important insights and explain briefly why each matters. Be concise."
                ),
            )
            user.initiate_chat(
                agent,
                message=f"Analyze this research:\n{research}",
                max_turns=1,
                silent=True,
            )
            msg = user.last_message(agent)
            state["analysis_output"] = msg["content"] if msg else "No output from Analyst"
        except Exception as e:
            state["analysis_output"] = f"Analysis pending for: {research[:100]}..."

    print(f"  [Analyst] Done ({len(state['analysis_output'])} chars)")
    return state