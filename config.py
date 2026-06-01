"""
GraphHeal Configuration
Contains API keys, task definitions, and experiment settings.
"""

import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Google API Configuration
GOOGLE_API_KEY = os.getenv("google_api_key", "your-key-here")

# LLM Configuration for AutoGen with Google Gemini
LLM_CONFIG = {
    "config_list": [
        {
            "model": "gemini-pro",
            "api_key": GOOGLE_API_KEY,
            "api_type": "google",
        }
    ],
    "temperature": 0.7,
}

# Task Configuration
TASK = """
Analyze the following problem and provide comprehensive insights:
"How can organizations improve their operational efficiency while maintaining 
quality standards and employee satisfaction?"

Please provide:
1. Research on current best practices
2. Detailed analysis with actionable recommendations
3. Implementation roadmap
4. Risk mitigation strategies
"""

# Experiment Settings
EXPERIMENTS_PER_FAILURE_TYPE = 10  # Number of runs per failure type
RESULTS_DIR = "results"  # Directory for output files
LOOP_TIMEOUT_SECONDS = 5  # Timeout for infinite loop simulation

# Detailed Experiment Configuration
EXPERIMENT_CONFIG = {
    "timeout_seconds": 30,  # Timeout for each pipeline execution
    "max_retries": 3,  # Maximum retries on failure
    "log_failures": True,  # Enable failure logging
    "failure_types_to_test": [
        "none",  # Normal execution (baseline)
        "crash",  # Crash failure (Type 1)
        "loop",  # Loop failure (Type 2)
        "garbage",  # Garbage failure (Type 3)
    ],
}

# Logging Configuration
LOGGING_CONFIG = {
    "log_dir": RESULTS_DIR,
    "failure_log_file": f"{RESULTS_DIR}/failure_log.json",
    "summary_report_file": f"{RESULTS_DIR}/summary_report.txt",
    "verbose": True,
}

# Pipeline Configuration
PIPELINE_CONFIG = {
    "use_cache": False,
    "stream_output": False,
    "debug_mode": False,
}
