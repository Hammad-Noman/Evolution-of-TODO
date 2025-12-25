# Feature Specification: Phase I Todo CLI Commands

**Feature Branch**: `001-todo-cli-commands`
**Created**: 2024-12-24
**Status**: Draft
**Input**: Comprehensive specifications for 5 CLI commands: add, list, complete, delete, update

## User Scenarios & Testing

### User Story 1 - Add Task (Priority: P1)

User wants to quickly create a new Todo item with a title and optionally define its priority.

**Why this priority**: Core requirement for any todo system - without ability to create tasks, system provides no value.

**Independent Test**: Can be fully tested by creating a task with various priority levels and verifying it appears in subsequent list command.

**Acceptance Scenarios**:

1. **Given** application state is empty, **When** user executes command: `python todo.py add "Design API schema" --priority 1`, **Then** output must contain a success message including title and priority 1.
2. **Given** application has existing tasks, **When** user adds a new task, **Then** new task must be added to existing tasks without losing previous data.
3. **Given** user omits --priority flag, **When** user adds a task, **Then** default priority 2 (medium) must be applied.

---

### User Story 2 - List Tasks (Priority: P1)

User wants to view all current tasks to understand what needs to be done.

**Why this priority**: Essential user need - without visibility of tasks, users cannot manage their work effectively.

**Independent Test**: Can be fully tested by populating task list and verifying correct display format and filtering.

**Acceptance Scenarios**:

1. **Given** store has 2 tasks (1 completed, 1 pending), **When** user runs `python todo.py list`, **Then** output contains both task titles and their correct status symbols.
2. **Given** user has 5 tasks with different priorities, **When** user runs list, **Then** all tasks displayed with their IDs and priorities.
3. **Given** no tasks exist, **When** user runs list, **Then** friendly message appears: "No tasks found. Use 'add' to create one."

---

### User Story 3 - Complete Task (Priority: P2)

User wants to mark a specific task as finished.

**Why this priority**: Critical for task lifecycle - marking completion is fundamental to todo management workflow.

**Independent Test**: Can be fully tested by completing a pending task and verifying status change reflects in list output.

**Acceptance Scenarios**:

1. **Given** a task with ID 1 exists and is pending, **When** user runs `python todo.py complete 1`, **Then** output confirms completion.
2. **Given** task with ID 1 is already completed, **When** user marks it complete again, **Then** command succeeds but informs user "Task was already completed."
3. **Given** a task with ID 99 does not exist, **When** user marks it complete, **Then** clear "Task not found" error message displays.

---

### User Story 4 - Delete Task (Priority: P2)

User wants to permanently remove a task from list.

**Why this priority**: Important for data management - users need ability to remove outdated or incorrect tasks.

**Independent Test**: Can be fully tested by deleting a task and confirming it no longer appears in list output.

**Acceptance Scenarios**:

1. **Given** a task with ID 1 exists, **When** user runs `python todo.py delete 1`, **Then** output confirms deletion and subsequent list shows task removed.
2. **Given** user tries to delete non-existent task ID 99, **When** user runs delete, **Then** "Task not found" error displays.

---

### User Story 5 - Update Task (Priority: P2)

User wants to correct a typo or change priority of an existing task.

**Why this priority**: Quality of life feature - users frequently need to modify task details after initial creation.

**Independent Test**: Can be fully tested by creating a task, updating its attributes, and verifying changes persist.

**Acceptance Scenarios**:

1. **Given** a task with ID 1 exists ("Buy Milk", Priority 2), **When** user runs `python todo.py update 1 --priority 1`, **Then** output shows task is now Priority 1 but title remains "Buy Milk".
2. **Given** user updates both title and priority simultaneously, **When** user runs update with both flags, **Then** both attributes are modified.
3. **Given** user provides no optional arguments, **When** user runs update, **Then** helpful message "Nothing to update - provide --title or --priority" or help appears.

---

## Edge Cases

- **Concurrent operations**: What happens if user runs multiple commands rapidly? (Expected: Each command executes independently)
- **Invalid task IDs**: How does system handle negative IDs, zero, or extremely large numbers? (Expected: Clear "Task not found" error)
- **Invalid priorities**: What happens if priority is not 1, 2, or 3? (Expected: Clear error with valid range message)
- **Empty titles**: What happens if user adds task with empty string? (Expected: Error "Title cannot be empty")
- **Duplicate tasks**: Can users create multiple tasks with same title? (Expected: Yes, each gets unique ID)

## Requirements

### Functional Requirements

**FR-001**: Application MUST define a top-level command named `add` using Typer framework.
**FR-002**: Application MUST accept one required positional argument for task's title when adding.
**FR-003**: Application MUST accept an optional integer option for priority (e.g., 1 for high, 3 for low). Default is 2 (medium).
**FR-004**: New task object MUST be added to in-memory data store (e.g., a Python list or dictionary).
**FR-005**: On successful task creation, application MUST print a clear, one-line message confirming task ID, title, and priority.
**FR-006**: If priority is provided but is not an integer (e.g., "high") or is out of defined range (e.g., 0 or 10), system MUST print a clear error message and exit gracefully.
**FR-007**: Command named `list` (or `ls` alias) via Typer with no required arguments.
**FR-008**: Optional flag `--all` to show completed tasks or `--priority` to sort by priority. Default behavior: Show all tasks.
**FR-009**: Display MUST use a clean, tabular or list view with columns: ID, Status (e.g., [ ] or [x]), Priority, and Title.
**FR-010**: If no tasks exist, print friendly message "No tasks found. Use 'add' to create one."
**FR-011**: Command named `complete` (or `done` alias) via Typer accepting task_id (integer).
**FR-012**: If task_id does not exist, display clear "Task not found" error.
**FR-013**: Update task's is_completed status to True on completion.
**FR-014**: Print confirmation "Task [ID] 'Title' marked as completed."
**FR-015**: Command named `delete` (or `rm`) via Typer accepting task_id (integer).
**FR-016**: If task_id does not exist, display "Task not found" error.
**FR-017**: Remove task object from in-memory store on deletion.
**FR-018**: Print confirmation "Task [ID] deleted."
**FR-019**: Command named `update` via Typer accepting task_id (integer) and optional `--title` (string) and `--priority` (int).
**FR-020**: Only update fields provided (--title or --priority). Preserve others.
**FR-021**: Print confirmation showing new state of task.
**FR-022**: If no optional arguments provided for update, print "Nothing to update - provide --title or --priority" or show help.
**FR-023**: Help text MUST be available for all commands via `--help` flag.
**FR-024**: Clear error messages MUST go to stderr, success messages to stdout.
**FR-025**: Exit code 0 for success, non-zero for errors.

### Performance Requirements

**PR-001**: Entire execution of any command (from invocation to output) MUST complete in less than 100ms.
**PR-002**: Rendering task list for up to 100 tasks MUST complete in less than 100ms.

### Key Entities

**Task Entity**:
- Represents a single todo item
- Attributes:
  - id: Unique identifier (integer starting from 1, auto-incrementing)
  - title: Task description/name (string, 1-200 characters)
  - priority: Importance level (integer: 1=high, 2=medium, 3=low)
  - is_complete: Completion status (boolean, default False)

**In-Memory Store**:
- Global list or dictionary in Python application scope
- Persists tasks only during application runtime
- Lost on application restart (per Phase I constraint)

## Success Criteria

### Measurable Outcomes

**SC-001**: Users can create a task with title and priority in under 100ms from command invocation.
**SC-002**: List command displays all tasks with correct ID, status, priority, and title columns for up to 100 tasks.
**SC-003**: Complete, delete, and update commands execute successfully with appropriate confirmation messages in under 100ms per operation.
**SC-004**: All commands provide helpful error messages for invalid input (non-existent IDs, out-of-range priorities, empty titles).
**SC-005**: Help text is available and understandable for all 5 commands.

### Quality Outcomes

**User Experience**:
- Users can manage their todo list through intuitive CLI commands
- Clear feedback provided for all operations (success or error)
- Empty state handled gracefully with actionable guidance

**Maintainability**:
- Code follows Clean Code principles from constitution (SOLID, DRY, KISS)
- Easy to extend with new commands or features
- Clear separation between CLI input handling and business logic

## Implementation Verification Framework

### Project Setup & Configuration

- [ ] Initialize project with uv (or standard venv)
- [ ] Create pyproject.toml with dependencies: typer, rich (optional for tables), pytest
- [ ] Configure ruff and black (line length 88) in pyproject.toml
- [ ] Create directory structure: app/ (core logic), tests/ (integration/unit)

### Core Entities (In-Memory)

- [ ] Define Task data class/model with fields: id (int), title (str), priority (int, default=2), is_complete (bool)
- [ ] Create a global InMemoryStore (singleton pattern or module-level list) to hold Task objects
- [ ] Implement helper: generate_id() to auto-increment IDs

### Business Logic (Controller Layer)

- [ ] Implement add_task(title, priority) → Returns Task
- [ ] Implement get_all_tasks() → Returns List[Task]
- [ ] Implement complete_task(task_id) → Returns Task or raises ValueError
- [ ] Implement delete_task(task_id) → Returns bool or raises ValueError
- [ ] Implement update_task(task_id, title=None, priority=None) → Returns Task

### CLI Implementation (Typer)

- [ ] Command add: Accepts title (arg) and --priority (opt). Prints success message
- [ ] Command list: Lists all tasks. Handles empty state gracefully. Formats output (ID, Status, Priority, Title)
- [ ] Command complete: Accepts task_id. Handles "not found" errors
- [ ] Command delete: Accepts task_id. Handles "not found" errors
- [ ] Command update: Accepts task_id and optional --title/--priority. Handles no arguments gracefully

### Testing (100% Critical Path Coverage)

#### Unit Tests

- [ ] Test all Controller Layer functions for success and error cases (invalid ID, defaults)
- [ ] Test Task data class for field validation

#### Integration Tests

- [ ] Test full CLI flows using typer.testing.CliRunner:
  - Scenario: Add → List → Update → Complete → Delete
- [ ] Performance Test: Script that runs list with 100 tasks and asserts execution time < 0.1s

### SMART Success Evals (Verification Framework)

Use this table to objectively pass/fail implementation:

| ID | SMART Eval Description | Metric / Pass Criteria | Time-Bound / Limit |
|----|---------------------|----------------------|-------------------|
| SE-01 | Verify Installation | Running `python -m app --help` displays all 5 commands (add, list, complete, delete, update) | Immediate |
| SE-02 | Verify 'Add' Logic | Run add "Test Task" --priority 1. Output must contain "ID: 1" and "Priority: 1" | < 100ms |
| SE-03 | Verify 'List' Formatting | Run list. Output must contain headers/columns for ID, Status, Priority, Title | < 100ms |
| SE-04 | Verify State Persistence | Run add "A", then add "B", then list. Output must show 2 distinct items | N/A (Session duration) |
| SE-05 | Verify Error Handling | Run complete 999 (non-existent). Output must be printed to stderr (or red text) saying "Task not found" | < 100ms |
| SE-06 | Verify Critical Coverage | Run `pytest --cov=app`. Report must show 100% coverage for app/logic.py (or equivalent controller file) | Test Suite Duration |
| SE-07 | Verify Performance | Script inserts 100 items, then runs list. Total execution time for list command must be logged. Must be < 0.1s | Test Suite Duration |

---

**Phase Reference**: Phase I (100 points) - In-Memory Python Console App
**Constitution Reference**: Spec-Driven Development, Typer CLI, <100ms performance, Clean Code principles
