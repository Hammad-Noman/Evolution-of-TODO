# Implementation Plan: Phase I Todo CLI Commands

**Branch**: `001-todo-cli-commands` | **Date**: 2024-12-25 | **Spec**: [spec.md](./spec.md)
**Input**: Feature specification from `/specs/001-todo-cli-commands/spec.md`

**Note**: This template is filled in by the `/sp.plan` command. See `.specify/templates/commands/plan.md` for the execution workflow.

## Summary

Phase I implements a Python console application for managing todo items through a CLI interface. The system provides five core commands (add, list, complete, delete, update) with in-memory storage, <100ms performance target, and follows Spec-Driven Development principles.

## Technical Context

**Language/Version**: Python 3.13+
**Primary Dependencies**: typer (CLI framework), rich (tabular output), pytest (testing), ruff (linting), black (formatting)
**Storage**: In-memory (Python list/dictionary) - persists only during runtime
**Testing**: pytest with typer.testing.CliRunner for integration tests, pytest-cov for coverage
**Target Platform**: Cross-platform CLI (Linux, macOS, Windows)
**Project Type**: Single (console application)
**Performance Goals**: <100ms execution for all commands (from invocation to output)
**Constraints**: <100ms p95 latency, in-memory only (no persistence), critical path coverage (no percentage-based)
**Scale/Scope**: Up to 100 tasks in memory, 5 CLI commands, 5 user stories

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

### Phase I Constitution Compliance

| Principle | Status | Notes |
|-----------|--------|-------|
| Spec-Driven Development (NON-NEGOTIABLE) | ✅ PASS | Following Specify → Plan → Tasks → Implement workflow |
| PEP 8 Compliance | ✅ PASS | Using ruff/black with 88 char line length |
| Clean Code Principles (SOLID) | ✅ PASS | Separation of CLI, controller, and data layers |
| Test Coverage (NON-NEGOTIABLE) | ✅ PASS | Critical path coverage (unit + integration) |
| CLI Design (Typer) | ✅ PASS | Typer framework used for all commands |
| Phase I Scope Constraints | ✅ PASS | In-memory only, no persistence, no web UI |

**GATE STATUS**: ✅ ALL PASSES - Proceed to Phase 0 research

## Project Structure

### Documentation (this feature)

```text
specs/001-todo-cli-commands/
├── plan.md              # This file (/sp.plan command output)
├── research.md          # Phase 0 output (/sp.plan command)
├── data-model.md        # Phase 1 output (/sp.plan command)
├── quickstart.md        # Phase 1 output (/sp.plan command)
├── contracts/           # Phase 1 output (/sp.plan command)
└── tasks.md             # Phase 2 output (/sp.tasks command - NOT created by /sp.plan)
```

### Source Code (repository root)

```text
app/
├── __init__.py         # Package initialization
├── models.py            # Task dataclass (data model)
├── store.py             # InMemoryStore with ID generation
├── controller.py        # Business logic layer (add, list, complete, delete, update)
└── cli.py              # Typer CLI commands (add, list, complete, delete, update)

tests/
├── __init__.py         # Test package initialization
├── test_models.py       # Unit tests for Task model
├── test_store.py        # Unit tests for InMemoryStore
├── test_controller.py   # Unit tests for controller logic
└── test_cli.py         # Integration tests using typer.testing.CliRunner

pyproject.toml           # Project configuration with dependencies
.ruff.toml              # Ruff linting configuration
pyproject.toml           # Project metadata and dependencies
```

**Structure Decision**: Single project structure selected for console application. Clear separation of concerns:
- `models.py`: Data structures (Task entity)
- `store.py`: Data layer (InMemoryStore with ID generation)
- `controller.py`: Business logic (separated from CLI)
- `cli.py`: Presentation layer (Typer commands)

## Complexity Tracking

> **Fill ONLY if Constitution Check has violations that must be justified**

| Violation | Why Needed | Simpler Alternative Rejected Because |
|-----------|------------|-------------------------------------|
| N/A | N/A | No constitution violations - all principles followed |

## Phase 0: Research & Technology Decisions

### Research Findings

#### Decision 1: Task Model Implementation
**Chosen**: Python `dataclass` for Task entity
**Rationale**:
- Lightweight, built-in to Python 3.7+
- Automatic `__init__`, `__repr__`, `__eq__` methods
- Type hints natively supported
- Simpler than Pydantic for in-memory only scenario

**Alternatives Considered**:
- Pydantic model: Overhead for in-memory only, better for validation/serialization
- Plain class: More boilerplate, missing standard methods
- NamedTuple: Immutable (tasks need to be updatable)

#### Decision 2: InMemoryStore Design
**Chosen**: Singleton module-level store with encapsulated ID generation
**Rationale**:
- Follows SOLID (Single Responsibility - store manages its own state)
- ID generation lives in store (per user clarification)
- Simple `tasks: List[Task]` dictionary with `_next_id: int` counter
- Thread-safe for single-process CLI use

**Alternatives Considered**:
- Global list/dictionary: Violates SOLID, state scattered
- Singleton class pattern: Over-engineering for single instance
- Factory pattern: Not needed for single store type

#### Decision 3: Rich Table Output
**Chosen**: `rich.table.Table` for list command output
**Rationale**:
- Per user clarification - improves UX
- Automatic column alignment and styling
- Supports colors for status indicators
- Maintains <100ms performance for 100 tasks

**Alternatives Considered**:
- f-strings with padding: Manual alignment, less polished
- tabulate library: Additional dependency, less feature-rich
- texttable library: Similar to rich but less integrated

#### Decision 4: Priority Validation Strategy
**Chosen**: Typer's type coercion + explicit validation in controller
**Rationale**:
- Typer handles string-to-int conversion
- Controller validates range (1, 2, 3) with ValueError
- Clear error message: "Priority must be 1, 2, or 3"

**Alternatives Considered**:
- Click's `Choice` type: Locks to specific values but less flexible
- Custom Typer type: Over-engineering for simple range check

#### Decision 5: Error Output Channel
**Chosen**: Rich tables on stdout, errors on stderr with red styling
**Rationale**:
- Success output (including tables) to stdout per FR-024
- Errors to stderr for piping/logging
- Rich's `Console(stderr=True)` for colored error messages

**Alternatives Considered**:
- All rich output to stderr: Inconsistent with FR-024
- Plain text errors: Less user experience friendly

## Phase 1: Design & Contracts

### Data Model

#### Task Entity

```python
@dataclass
class Task:
    """Represents a single todo item."""
    id: int
    title: str
    priority: int  # 1=high, 2=medium, 3=low
    is_complete: bool = False
```

**Validation Rules**:
- `id`: Auto-incrementing integer starting from 1 (managed by InMemoryStore)
- `title`: String, 1-200 characters (validated in controller)
- `priority`: Integer, must be 1, 2, or 3 (validated in controller)
- `is_complete`: Boolean, defaults to False

**State Transitions**:
- `is_complete`: False → True (via complete command)
- `priority`: 1 ↔ 2 ↔ 3 (via update command)
- `title`: Any valid string (via update command)

#### InMemoryStore

```python
class InMemoryStore:
    """In-memory store for tasks with auto-incrementing ID generation."""
    def __init__(self) -> None:
        self._tasks: Dict[int, Task] = {}
        self._next_id: int = 1

    def add(self, task: Task) -> Task:
        """Add a task and return it with assigned ID."""
        ...

    def get_all(self) -> List[Task]:
        """Return all tasks."""
        ...

    def get_by_id(self, task_id: int) -> Task:
        """Get task by ID or raise ValueError."""
        ...

    def update(self, task_id: int, **kwargs) -> Task:
        """Update task fields."""
        ...

    def delete(self, task_id: int) -> bool:
        """Delete task by ID, return True if found."""
        ...
```

**Methods**:
- `add(task)`: Assign ID, store task, return task
- `get_all()`: Return list of all tasks
- `get_by_id(id)`: Return task or raise ValueError
- `update(id, **kwargs)`: Update fields, return task or raise ValueError
- `delete(id)`: Remove task, return True if found, False otherwise

### API Contracts

#### Controller Layer Interface

```python
def add_task(title: str, priority: int = 2) -> Task:
    """Add a new task with validation.

    Args:
        title: Task description (1-200 chars)
        priority: 1=high, 2=medium, 3=low (default)

    Returns:
        Task object with assigned ID

    Raises:
        ValueError: If title empty or priority not 1/2/3
    """

def get_all_tasks() -> List[Task]:
    """Return all tasks in store.

    Returns:
        List of all Task objects (empty list if none)
    """

def complete_task(task_id: int) -> Task:
    """Mark task as complete.

    Args:
        task_id: Task ID to complete

    Returns:
        Updated Task object

    Raises:
        ValueError: If task_id not found
    """

def delete_task(task_id: int) -> bool:
    """Delete task from store.

    Args:
        task_id: Task ID to delete

    Returns:
        True if task was deleted, False if not found

    Note:
        Returns bool instead of raising error for idempotency
    """

def update_task(task_id: int, title: Optional[str] = None, priority: Optional[int] = None) -> Task:
    """Update task fields.

    Args:
        task_id: Task ID to update
        title: New title (optional)
        priority: New priority 1/2/3 (optional)

    Returns:
        Updated Task object

    Raises:
        ValueError: If task_id not found, no updates provided,
                   or priority not 1/2/3
    """
```

#### CLI Command Contracts

**add**:
```bash
python todo.py add "Task title" [--priority PRIORITY]

Success output (stdout): "Added task [ID]: 'Title' (Priority: P)"
Error output (stderr): "Title cannot be empty" or "Priority must be 1, 2, or 3"
Exit code: 0 (success), 1 (error)
```

**list**:
```bash
python todo.py list [--all] [--priority]

Success output (stdout): Rich table with columns:
  ID | Status | Priority | Title
Error output (stderr): N/A (only friendly empty message in table)
Exit code: 0 (always)
```

**complete**:
```bash
python todo.py complete TASK_ID

Success output (stdout): "Task [ID] 'Title' marked as completed."
Error output (stderr): "Task not found: [ID]"
Exit code: 0 (success), 1 (error)
```

**delete**:
```bash
python todo.py delete TASK_ID

Success output (stdout): "Task [ID] deleted."
Error output (stderr): "Task not found: [ID]"
Exit code: 0 (success), 1 (error)
```

**update**:
```bash
python todo.py update TASK_ID [--title TITLE] [--priority PRIORITY]

Success output (stdout): "Updated task [ID]: 'Title' (Priority: P)"
Error output (stderr): "Task not found: [ID]" or "Nothing to update" or "Priority must be 1, 2, or 3"
Exit code: 0 (success), 1 (error)
```

### Error Taxonomy

| Error | Type | HTTP/CLI Code | Message | Recovery |
|-------|------|---------------|---------|-----------|
| Task not found | ValueError | Exit 1 | "Task not found: {id}" | Correct task ID |
| Invalid priority | ValueError | Exit 1 | "Priority must be 1, 2, or 3" | Use 1, 2, or 3 |
| Empty title | ValueError | Exit 1 | "Title cannot be empty" | Provide non-empty title |
| Nothing to update | ValueError | Exit 1 | "Nothing to update - provide --title or --priority" | Add update argument |
| Invalid task ID | ValueError | Exit 1 | "Task not found: {id}" | Provide valid ID |

## Phase 1 Constitution Re-Check

After design phase, verify all constitution principles still hold:

| Principle | Status | Design Verification |
|-----------|--------|-------------------|
| Spec-Driven Development | ✅ PASS | Design directly from spec requirements |
| PEP 8 Compliance | ✅ PASS | Dataclasses, type hints, snake_case names |
| Clean Code (SOLID) | ✅ PASS | Layer separation: models → store → controller → cli |
| Test Coverage | ✅ PASS | Controller and store fully testable |
| CLI Design (Typer) | ✅ PASS | Typer contracts defined for all 5 commands |
| Phase I Scope | ✅ PASS | In-memory only, no persistence |

**GATE STATUS**: ✅ ALL PASSES - Ready for `/sp.tasks`

## Implementation Stages

### Stage 1: Foundation (5 points)
- PL-001: Initialize project structure and pyproject.toml
- PL-002: Implement Task dataclass model

### Stage 2: Data Layer (20 points)
- PL-003: Implement InMemoryStore with ID generation
- PL-004: Implement store CRUD methods

### Stage 3: Controller Logic (30 points)
- PL-005: Implement add_task with priority validation
- PL-006: Implement complete_task, delete_task, update_task

### Stage 4: CLI Implementation (35 points)
- PL-007: Implement add command CLI
- PL-008: Implement list command with Rich tables
- PL-009: Implement complete, delete, update commands

### Stage 5: Testing & Verification (45 points)
- PL-010: Unit tests for store and controller
- PL-011: Integration tests for CLI flows
- PL-012: Performance test for 100 tasks

**Total Estimated Points**: 135 points

---

**Next Steps**:
1. Run `/sp.tasks` to create task breakdown with acceptance criteria
2. Execute tasks sequentially using `/sp.implement`
3. Run SMART Success Evals to verify implementation
