"""
Failure Logger: Records all failures to JSON for analysis.
Writes to results/failure_log.json
"""

import json
import os
from datetime import datetime
from typing import Any, Dict, List
from pathlib import Path


class FailureLogger:
    """Logs pipeline failures to JSON for research and analysis."""
    
    def __init__(self, log_path: str = "results/failure_log.json"):
        """
        Initialize the failure logger.
        
        Args:
            log_path: Path to the log file
        """
        self.log_path = Path(log_path)
        self.log_path.parent.mkdir(parents=True, exist_ok=True)
        
        # Initialize log file if it doesn't exist
        if not self.log_path.exists():
            self.log_path.write_text(json.dumps([], indent=2))
    
    def log_failure(self, 
                   failure_type: str,
                   task: str,
                   error: str,
                   state: Dict[str, Any],
                   metadata: Dict[str, Any] = None) -> None:
        """
        Log a pipeline failure.
        
        Args:
            failure_type: Type of failure (CRASH, TIMEOUT, GARBAGE, etc.)
            task: The task that was being executed
            error: Error message or description
            state: Final pipeline state
            metadata: Additional metadata about the failure
        """
        # Read existing logs
        try:
            logs = json.loads(self.log_path.read_text())
        except (json.JSONDecodeError, FileNotFoundError):
            logs = []
        
        # Create failure record
        failure_record = {
            "timestamp": datetime.now().isoformat(),
            "failure_type": failure_type,
            "task": task[:100],  # Truncate for readability
            "error": error[:500],  # Truncate for readability
            "execution_time": state.get("execution_time", None),
            "validation_result": state.get("validation_result", None),
            "has_output": bool(state.get("final_output")),
            "metadata": metadata or {},
        }
        
        logs.append(failure_record)
        
        # Write updated logs
        self.log_path.write_text(json.dumps(logs, indent=2))
    
    def get_summary(self) -> Dict[str, Any]:
        """
        Get summary statistics from the failure log.
        
        Returns:
            Dictionary with failure statistics
        """
        try:
            logs = json.loads(self.log_path.read_text())
        except (json.JSONDecodeError, FileNotFoundError):
            return {}
        
        failure_types = {}
        for log in logs:
            ftype = log.get("failure_type", "UNKNOWN")
            failure_types[ftype] = failure_types.get(ftype, 0) + 1
        
        return {
            "total_failures": len(logs),
            "failure_types": failure_types,
            "latest_failure": logs[-1] if logs else None,
        }


# Global logger instance
_logger = FailureLogger()


def log_experiment(run_num: int, 
                  failure_type: str,
                  state: Dict[str, Any],
                  error: Exception = None,
                  execution_time: float = 0,
                  writer_reached: bool = False) -> Dict[str, Any]:
    """
    Log a single experiment run.
    
    Args:
        run_num: Run number
        failure_type: Type of failure (none, crash, loop, garbage)
        state: Pipeline state at end of execution
        error: Exception if one occurred
        execution_time: Time taken to execute
        writer_reached: Whether the writer node was reached
        
    Returns:
        Dictionary with experiment record
    """
    task = state.get("task", "")
    error_msg = str(error) if error else state.get("error_message")
    
    record = {
        "run_number": run_num,
        "failure_type": failure_type,
        "timestamp": datetime.now().isoformat(),
        "execution_time": execution_time,
        "writer_reached": writer_reached or state.get("pipeline_completed", False),
        "error": error_msg,
        "validation_output": state.get("validation_output"),
        "pipeline_completed": state.get("pipeline_completed", False),
        "failed_agent": state.get("failed_agent"),
    }
    
    # Log if there's an error or failure
    if error or failure_type != "none":
        _logger.log_failure(
            failure_type=failure_type.upper(),
            task=task,
            error=error_msg or f"Failure type: {failure_type}",
            state=state,
            metadata={"run_number": run_num}
        )
    
    return record


def print_summary(log_path: str = None):
    """
    Print summary statistics from the failure log.
    
    Args:
        log_path: Optional path to log file (unused, uses global logger)
    """
    summary = _logger.get_summary()
    print("\n" + "=" * 80)
    print("EXPERIMENT SUMMARY")
    print("=" * 80)
    print(f"Total failures logged: {summary.get('total_failures', 0)}")
    
    if summary.get("failure_types"):
        print("\nFailure breakdown:")
        for ftype, count in summary.get("failure_types", {}).items():
            print(f"  - {ftype}: {count}")
    
    print("=" * 80)
