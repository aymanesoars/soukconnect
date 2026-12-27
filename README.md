# SoukConnect

SoukConnect is a Python project for managing an online marketplace for Moroccan artisan
cooperatives. The current domain model covers products, cooperatives, clients, carts, and orders.

## Requirements

- Python 3.12 or newer

## Install

```shell
python -m venv .venv
```

Activate the virtual environment, then install the project tools:

```shell
python -m pip install -r requirements.txt
```

## Test and style checks

```shell
python -m pytest
python -m ruff check .
python -m ruff format --check .
```

## Project layout

- `soukconnect/` contains the domain model and application code.
- `tests/` contains the automated tests.
- `docs/` contains design documentation.
- `web/` contains the storefront prototype.