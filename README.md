# GraphHeal - Multi-Agent Pipeline Failure Research Framework

A research framework for studying failure modes in multi-agent LangGraph pipelines. Tests three types of failures: crashes, infinite loops, and silent garbage output.

## Quick Start

### 1. Setup Environment

```bash
# Create and activate virtual environment (recommended)
python -m venv venv
venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### 2. Configure API Key

Edit `.env` file:
```
OPENAI_API_KEY=sk-your-actual-key-here
```

### 3. Run Experiments

```bash
python run_experiments.py
```

This will:
- Run 4 experiment scenarios (normal, crash, loop, garbage)
- Generate `results/failure_log.json` with detailed failure data
- Generate `results/summary_report.txt` with human-readable summary

### 4. Monitor in Real-Time (Optional)

Open a second terminal:
```bash
python dashboard/live_view.py
```

## Project Structure

```
graphheal/
├── agents/                 # Agent implementations
│   ├── researcher.py      # Gathers research (stable)
│   ├── analyst.py         # Analyzes findings (stable)
│   ├── validator.py       # Validates quality (baseline)
│   └── writer.py          # Generates reports (stable)
│
├── failures/              # Failure type implementations
│   ├── crash_failure.py   # Type 1: Raises RuntimeError
│   ├── loop_failure.py    # Type 2: Infinite loop/hang
│   └── garbage_failure.py # Type 3: Silent bad output
│
├── pipeline/              # Pipeline orchestration
│   ├── state.py          # Shared TypedDict
│   └── graph.py          # LangGraph 4-node pipeline
│
├── logger/               # Logging utilities
│   └── failure_logger.py # Writes failure_log.json
│
├── dashboard/            # Monitoring tools
│   └── live_view.py      # Real-time failure monitor
│
├── results/              # Auto-created output
│   ├── failure_log.json  # Structured failure data (Table 1)
│   └── summary_report.txt # Human readable summary
│
├── run_experiments.py    # START HERE
├── config.py            # Settings + API keys
├── requirements.txt     # Python dependencies
└── .env                 # Environment variables
```

## Failure Types

### Type 1: Crash Failure
- **Implementation**: `failures/crash_failure.py`
- **Behavior**: Raises `RuntimeError` immediately
- **Detectability**: High (exception caught)
- **Impact**: Pipeline stops abruptly

### Type 2: Loop Failure
- **Implementation**: `failures/loop_failure.py`
- **Behavior**: Infinite loop without return
- **Detectability**: Medium (detected via timeout)
- **Impact**: Resource exhaustion, pipeline hang

### Type 3: Garbage Failure
- **Implementation**: `failures/garbage_failure.py`
- **Behavior**: Returns corrupted data silently
- **Detectability**: Low (no exception raised)
- **Impact**: Invalid output passes through validation

## Pipeline Flow

```
Task Input
    ↓
[Researcher] → Research findings
    ↓
[Analyst] → Detailed analysis
    ↓
[Validator] → Validation result (PASSED/FAILED)
    ↓
[Writer] → Final report
    ↓
Output
```

## Configuration

Edit `config.py` to customize:
- **OPENAI_API_KEY**: Your OpenAI key
- **DEFAULT_TASK**: Task to analyze
- **EXPERIMENT_CONFIG**: Which failure types to test
- **LOGGING_CONFIG**: Output paths and verbosity
- **PIPELINE_CONFIG**: Cache, streaming, debug options

## Output Files

### failure_log.json
Structured data for analysis:
```json
[
  {
    "timestamp": "2026-04-22T14:30:45.123456",
    "failure_type": "CRASH",
    "task": "Analyze operational efficiency...",
    "error": "Crash failure: Node experienced critical error...",
    "execution_time": 0.45,
    "validation_result": null,
    "has_output": false
  },
  ...
]
```

### summary_report.txt
Human-readable summary with:
- Total failures logged
- Execution times
- Failure breakdown by type
- Results for each scenario

## Use Cases

- **Research**: Study failure propagation in multi-agent systems
- **Testing**: Validate error handling strategies
- **Benchmarking**: Compare agent robustness
- **Papers**: Generate failure_log.json data for research papers

## Troubleshooting

**Issue**: "Module not found" errors
- **Solution**: Ensure you're in the right directory and virtualenv is activated

**Issue**: "Invalid API key" error
- **Solution**: Check your `.env` file has valid OpenAI key (starts with `sk-`)

**Issue**: Experiments run too slowly
- **Solution**: Adjust `timeout_seconds` in `config.py`

**Issue**: No failures being logged
- **Solution**: Ensure `results/` directory exists and is writable

## Requirements

- Python 3.10+
- OpenAI API key
- ~100MB disk space for dependencies

## License

Research use only.

## Contact

For questions or issues, check the results directory for detailed logs.
