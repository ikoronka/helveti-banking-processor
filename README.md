# helveti-banking-processor

A refactor of a procedural Python banking script into a clean object-oriented design. University individual assignment, Focus A: Structured Python.

The original script processes banking transactions in a single flat loop with mixed concerns, cryptic variable names, and bare print statements. This project redesigns it into five classes with single responsibilities, structured logging, type hints, and a test suite.

## Stack

- **Python 3.9**
- **uv** for dependency and environment management
- **pandas** for CSV loading
- **pytest** for unit and integration tests
- **jupytext** for notebook generation

## Why jupytext?

The source of truth is `banking_processor.py`, a plain Python file using jupytext's percent format (`# %%` cell markers). The Jupyter notebook is generated from it at submission time and is not tracked in git.

This keeps the workflow sane: you write and edit Python, use git normally, and only touch the notebook at the end. No more fighting merge conflicts in JSON.

## Setup

```bash
uv sync --dev
```

## Run

```bash
uv run python3 banking_processor.py
```

## Test

```bash
uv run pytest test_banking_processor.py -v
```

## Generate notebook

```bash
uv run python3 -m jupytext --to notebook banking_processor.py
```

Then open `banking_processor.ipynb` and run all cells before submitting.
