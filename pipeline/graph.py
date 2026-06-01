from langgraph.graph import StateGraph, END
from pipeline.state import PipelineState
from agents.researcher import run_researcher
from agents.analyst import run_analyst
from agents.writer import run_writer


def build_pipeline(validator_fn):
    """
    Builds the 4-node LangGraph pipeline.

    validator_fn is swapped per experiment:
      run_validator_normal  -> no failure (baseline)
      run_validator_crash   -> Type 1: exception raised
      run_validator_loop    -> Type 2: hangs forever
      run_validator_garbage -> Type 3: silent bad output

    IMPORTANT: Zero error handling here — this is intentional.
    We are proving that without a self-healing mechanism,
    any failure in any node kills the entire pipeline.
    """
    graph = StateGraph(PipelineState)

    graph.add_node("researcher", run_researcher)
    graph.add_node("analyst",    run_analyst)
    graph.add_node("validator",  validator_fn)   # <-- the failure injection point
    graph.add_node("writer",     run_writer)

    graph.set_entry_point("researcher")
    graph.add_edge("researcher", "analyst")
    graph.add_edge("analyst",    "validator")
    graph.add_edge("validator",  "writer")
    graph.add_edge("writer",     END)

    return graph.compile()


def get_initial_state(task: str) -> PipelineState:
    """Returns a fresh blank state for each experiment run."""
    return PipelineState(
        task=task,
        research_output=None,
        analysis_output=None,
        validation_output=None,
        final_output=None,
        current_agent=None,
        failed_agent=None,
        failure_type=None,
        pipeline_completed=False,
        error_message=None,
    )