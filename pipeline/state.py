from typing import TypedDict, Optional


class PipelineState(TypedDict):
    """
    Shared memory passed between every agent node in LangGraph.
    Think of it as a baton passed in a relay race —
    each agent reads from it and adds its output.
    """
    task:                str            # original task
    research_output:     Optional[str]  # set by Researcher
    analysis_output:     Optional[str]  # set by Analyst
    validation_output:   Optional[str]  # set by Validator (may fail)
    final_output:        Optional[str]  # set by Writer
    current_agent:       Optional[str]  # which agent is running now
    failed_agent:        Optional[str]  # which agent failed
    failure_type:        Optional[str]  # crash / loop / garbage / none
    pipeline_completed:  bool           # True only if Writer finished
    error_message:       Optional[str]  # actual error text