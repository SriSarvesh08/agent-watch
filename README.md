# Technical Assignment

This repository contains solutions for a three-part technical assignment demonstrating token optimization, debugging multi-step pipelines, and CI/CD deployment strategies.

## Project Structure

- `part1-token-optimization/`: Demonstrates strategies for reducing token usage in LLM pipelines.
- `part2-debugging/`: Demonstrates how to trace, debug, and fix a multi-step LLM pipeline.
- `part3-cicd/`: Demonstrates CI/CD workflows and deployment strategies.
- `tests/`: Basic verification tests.

## Setup Instructions

1. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

## Running Part 1: Token Optimization

Part 1 contrasts a naive, bloated LLM agent pipeline with an optimized version.

1. **Run the Naive Pipeline**:
   ```bash
   python part1-token-optimization/before_pipeline.py
   ```
   *This simulates injecting massive unstructured context.*

2. **Run the Optimized Pipeline**:
   ```bash
   python part1-token-optimization/after_pipeline.py
   ```
   *This simulates chunking/RAG, conversation summarization, and prompt filtering.*

See `part1-token-optimization/OPTIMIZATION.md` for details.

## Running Part 2: Debugging Walkthrough

Part 2 contains a flawed pipeline with injection bugs (hangs, missing validation, wrong logic) and a fixed version.

1. **Run the Broken Pipeline**:
   ```bash
   python part2-debugging/broken_pipeline.py
   ```
   *You'll see it fail in various ways.*

2. **Run the Fixed Pipeline**:
   ```bash
   python part2-debugging/fixed_pipeline.py
   ```
   *You'll see structured logging and successful execution.*

See `part2-debugging/DEBUGGING.md` for a complete walkthrough of the debugging process.

## Running Tests (Part 3)

Run the test suite using `pytest`:
```bash
pytest tests/
```

See `part3-cicd/DEPLOYMENT.md` for deployment strategies and rollback plans, and `.github/workflows/ci-cd.yml` for the CI/CD pipeline.
