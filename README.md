# Todo CLI - Phase I

A command-line todo application built with Python, Typer, and Rich.

## Features

- **Add tasks** with optional priority (1=High, 2=Medium, 3=Low)
- **List tasks** in a formatted table
- **Complete tasks** by ID
- **Delete tasks** by ID
- **Update tasks** (title and/or priority)

## Installation

```bash
uv sync --all-extras
```

## Usage

```bash
# Add a task
python -m app add "Buy groceries" --priority 1

# List all tasks
python -m app list

# Complete a task
python -m app complete 1

# Delete a task
python -m app delete 1

# Update a task
python -m app update 1 --title "New title" --priority 2
```

## Development

```bash
# Run tests
pytest tests/ -v

# Run with coverage
pytest tests/ --cov=app

# Lint code
ruff check app/ tests/

# Format code
black app/ tests/
```

## Phase I Constraints

- In-memory storage (tasks lost on restart)
- No persistence layer
- <100ms performance target for all operations
