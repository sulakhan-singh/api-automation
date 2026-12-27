# REST API Automation Framework

Pytest and Requests checks for a local product API, including schema and boundary validation.

An independent quality engineering portfolio demonstration.

## Requirements

Python 3.11 or newer.

## Setup

Create and activate a virtual environment, then install dependencies.

```bash
python -m venv .venv
# Windows PowerShell
.\.venv\Scripts\Activate.ps1
# macOS / Linux
# source .venv/bin/activate
python -m pip install -r requirements.txt
```

## Run

```bash
python -m pytest
```

## Project files

- `api.py`
- `conftest.py`
- `pytest.ini`
- `requirements.txt`
- `test_api.py`
- `test_schema.py`

## Notes

Tests run against local examples and produce repeatable results.
