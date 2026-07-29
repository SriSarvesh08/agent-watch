# Technical Assignment: AI Pipeline Optimization & Reliability

This repository demonstrates a complete, production-ready approach to building and maintaining AI agent pipelines. It showcases disciplined engineering practices including cost-aware token optimization, robust debugging of intermittent failures, and strict CI/CD deployment workflows.

## Part 1 — Token Optimization

This section demonstrates how to drastically reduce the cost and latency of an LLM agent pipeline by preventing context bloat. The optimized pipeline implements three techniques: RAG-style keyword retrieval (to extract only relevant sentences from large documents), conversation history summarization (compressing older turns), and tool output field filtering (removing unnecessary JSON metadata).

**Results:**
- Before: 129,134 tokens
- After: 201 tokens
- Reduction: 99.84%

*Note: This 99.84% reduction is unusually high because the test document was deliberately built as an extreme simulation with ~99% repeated filler text. In realistic production documents with more varied content, these techniques typically yield a 60-90% token savings.*

**Run the pipelines:**
```bash
python part1-token-optimization/before_pipeline.py
python part1-token-optimization/after_pipeline.py
```
For full details on these strategies and their tradeoffs, read [OPTIMIZATION.md](part1-token-optimization/OPTIMIZATION.md).

## Part 2 — Debugging

This section tackles a notoriously flaky, multi-step pipeline suffering from three simulated failure modes: an unhandled network timeout (no retry mechanism), a malformed JSON parsing failure (crashing the pipeline), and a silent wrong-data mapping bug (mapping name instead of email). 

The `broken_pipeline.py` script fails probabilistically and intermittently across runs. The `fixed_pipeline.py` script resolves all three issues by introducing explicit timeouts with retry logic, rigorous schema validation using Pydantic, and corrected downstream data mapping.

**Run the pipelines:**
```bash
python part2-debugging/broken_pipeline.py
python part2-debugging/fixed_pipeline.py
```
For a comprehensive step-by-step diagnostic walkthrough, read [DEBUGGING.md](part2-debugging/DEBUGGING.md).

## Part 3 — CI/CD

This section enforces engineering rigor through automated testing and deployment. A GitHub Actions workflow runs static linting (flake8 + ruff) and unit tests (pytest) on every push, ensuring code quality before integration. On merges to the `main` branch, it automatically executes a mock deployment to a staging environment.

Secrets are handled securely via GitHub Actions Secrets (`DEPLOY_API_KEY`) and are never hardcoded in the repository workflow files. This pipeline has been verified live and is currently passing on GitHub Actions.

For a full explanation of secrets handling and the 5-minute incident rollback plan, read [DEPLOYMENT.md](part3-cicd/DEPLOYMENT.md).

## Setup Instructions

Follow these steps to set up the project locally:

1. **Clone the repository:**
   ```bash
   git clone https://github.com/SriSarvesh08/agent-watch.git
   cd agent-watch
   ```

2. **Create and activate a virtual environment:**
   - **Mac/Linux:**
     ```bash
     python3 -m venv venv
     source venv/bin/activate
     ```
   - **Windows PowerShell:**
     ```powershell
     python -m venv venv
     .\venv\Scripts\Activate.ps1
     ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

## Project Structure

```text
agent-watch/
├── .github/
│   └── workflows/
│       └── ci-cd.yml
├── part1-token-optimization/
│   ├── OPTIMIZATION.md
│   ├── after_pipeline.py
│   └── before_pipeline.py
├── part2-debugging/
│   ├── DEBUGGING.md
│   ├── broken_pipeline.py
│   └── fixed_pipeline.py
├── part3-cicd/
│   └── DEPLOYMENT.md
├── tests/
│   └── test_pipeline.py
├── requirements.txt
└── README.md
```
