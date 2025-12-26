# Tasks: Phase I Todo CLI Commands

**Input**: Design documents from `/specs/001-todo-cli-commands/`
**Prerequisites**: plan.md, spec.md, research.md
**Branch**: `001-todo-cli-commands`
**Date**: 2025-12-25

**Tests**: Tests ARE REQUIRED per specification (Unit + Integration + Performance per constitution)

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (e.g., US1, US2, US3, US4, US5)
- Include exact file paths in descriptions

## Path Conventions

- **Single project**: `app/`, `tests/` at repository root (per plan.md)
- Structure:
  ```
  app/
  ├── __init__.py
  ├── models.py      # Task dataclass
  ├── store.py       # InMemoryStore
  ├── controller.py  # Business logic
  └── cli.py         # Typer CLI

  tests/
  ├── __init__.py
  ├── unit/
  │   ├── test_models.py
  │   ├── test_store.py
  │   └── test_controller.py
  ├── integration/
  │   └── test_cli.py
  └── performance/
      └── test_performance.py
  ```

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Project initialization and basic structure

- [ ] T001 Create project directory structure: `app/`, `tests/`, `tests/unit/`, `tests/integration/`, `tests/performance/`
- [ ] T002 Create `pyproject.toml` with dependencies: python 3.13+, typer, rich, pytest, pytest-cov, ruff, black
- [ ] T003 [P] Create `app/__init__.py` with package initialization
- [ ] T004 [P] Create `tests/__init__.py` and subdirectory `__init__.py` files

**Checkpoint**: Project structure ready, dependencies installable via `uv sync`

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Core infrastructure that MUST be complete before ANY user story can be implemented

**⚠️ CRITICAL**: No user story work can begin until this phase is complete

### Task Data Model (SP-002)

- [ ] T005 Implement Task dataclass in `app/models.py` with fields: id (int), title (str), priority (int, default=2), is_complete (bool, default=False)

### In-Memory Store (SP-003, SP-004)

- [ ] T006 Implement InMemoryStore class scaffold in `app/store.py` with `_tasks: Dict[int, Task]` and `_next_id: int` counter
- [ ] T007 Implement `_generate_id()` private method in `app/store.py` for auto-incrementing IDs
- [ ] T008 Implement `add(task: Task) -> Task` method in `app/store.py`
- [ ] T009 [P] Implement `get_all() -> List[Task]` method in `app/store.py`
- [ ] T010 [P] Implement `get_by_id(task_id: int) -> Task` method in `app/store.py` with ValueError on not found
- [ ] T011 [P] Implement `delete(task_id: int) -> bool` method in `app/store.py`
- [ ] T012 [P] Implement `update(task_id: int, **kwargs) -> Task` method in `app/store.py`
- [ ] T013 Create module-level store instance `store = InMemoryStore()` in `app/store.py`

### Unit Tests for Store

- [ ] T014 [P] Create `tests/unit/test_models.py` with tests for Task dataclass creation and defaults
- [ ] T015 [P] Create `tests/unit/test_store.py` with tests for InMemoryStore CRUD operations (add, get_all, get_by_id, delete, update)
- [ ] T016 [P] Add tests for InMemoryStore error cases (get_by_id not found, delete not found) in `tests/unit/test_store.py`

**Checkpoint**: Foundation ready - Task model and InMemoryStore fully functional and tested. User story implementation can now begin.

---

## Phase 3: User Story 1 - Add Task (Priority: P1) 🎯 MVP

**Goal**: User can quickly create a new Todo item with a title and optionally define its priority.

**Independent Test**: Run `python -m app add "Test Task" --priority 1` and verify output contains "ID: 1" and "Priority: 1"

### Controller Logic for Add (SP-005)

- [ ] T017 [US1] Create `app/controller.py` with imports from models and store
- [ ] T018 [US1] Implement `add_task(title: str, priority: int = 2) -> Task` in `app/controller.py` with validation:
  - Empty title validation → ValueError("Title cannot be empty")
  - Priority range validation (1, 2, 3) → ValueError("Priority must be 1, 2, or 3")
  - Call store.add() and return Task

### CLI for Add Command (SP-007)

- [ ] T019 [US1] Create `app/cli.py` with Typer app initialization
- [ ] T020 [US1] Implement `add` command in `app/cli.py`:
  - Accepts `title: str` positional argument
  - Accepts `--priority: int` optional argument (default=2)
  - Calls controller.add_task()
  - Prints success: "Added task [ID]: 'Title' (Priority: P)"
  - Handles ValueError → prints to stderr, exit code 1
- [ ] T021 [US1] Add `__main__.py` entry point in `app/__main__.py` to run CLI via `python -m app`

### Tests for User Story 1

- [ ] T022 [P] [US1] Create `tests/unit/test_controller.py` with tests for add_task success and validation errors
- [ ] T023 [P] [US1] Create `tests/integration/test_cli.py` with CliRunner test for add command success
- [ ] T024 [P] [US1] Add CliRunner tests for add command error cases (empty title, invalid priority) in `tests/integration/test_cli.py`

**Checkpoint**: User Story 1 (Add Task) fully functional. Can add tasks with valid priorities, errors handled gracefully.

---

## Phase 4: User Story 2 - List Tasks (Priority: P1)

**Goal**: User can view all current tasks to understand what needs to be done.

**Independent Test**: After adding 2 tasks, run `python -m app list` and verify Rich table with columns: ID, Status, Priority, Title

### CLI for List Command (SP-008)

- [ ] T025 [US2] Implement `get_all_tasks() -> List[Task]` in `app/controller.py` (calls store.get_all())
- [ ] T026 [US2] Implement `list` command in `app/cli.py`:
  - Uses Rich Table with columns: ID, Status ([ ] or [x]), Priority, Title
  - Handles empty state: "No tasks found. Use 'add' to create one."
  - Rich table output to stdout
- [ ] T027 [US2] Add Rich Console import and table styling in `app/cli.py`

### Tests for User Story 2

- [ ] T028 [P] [US2] Add unit test for get_all_tasks() in `tests/unit/test_controller.py`
- [ ] T029 [P] [US2] Add CliRunner test for list command with tasks in `tests/integration/test_cli.py`
- [ ] T030 [P] [US2] Add CliRunner test for list command empty state in `tests/integration/test_cli.py`

**Checkpoint**: User Story 2 (List Tasks) fully functional. Rich table displays all tasks with correct formatting.

---

## Phase 5: User Story 3 - Complete Task (Priority: P2)

**Goal**: User can mark a specific task as finished.

**Independent Test**: After adding a task, run `python -m app complete 1` and verify "Task 1 'Title' marked as completed."

### Controller Logic for Complete (SP-006)

- [ ] T031 [US3] Implement `complete_task(task_id: int) -> Task` in `app/controller.py`:
  - Calls store.get_by_id() to find task
  - Sets task.is_complete = True
  - Returns updated task
  - Raises ValueError if not found
  - Handles "already completed" case with appropriate message

### CLI for Complete Command (SP-009)

- [ ] T032 [US3] Implement `complete` command in `app/cli.py`:
  - Accepts `task_id: int` positional argument
  - Calls controller.complete_task()
  - Prints success: "Task [ID] 'Title' marked as completed."
  - Handles "already completed": "Task [ID] was already completed."
  - Handles ValueError → "Task not found: [ID]" to stderr, exit code 1

### Tests for User Story 3

- [ ] T033 [P] [US3] Add unit test for complete_task() success in `tests/unit/test_controller.py`
- [ ] T034 [P] [US3] Add unit test for complete_task() not found in `tests/unit/test_controller.py`
- [ ] T035 [P] [US3] Add CliRunner test for complete command in `tests/integration/test_cli.py`

**Checkpoint**: User Story 3 (Complete Task) fully functional. Tasks can be marked complete with appropriate feedback.

---

## Phase 6: User Story 4 - Delete Task (Priority: P2)

**Goal**: User can permanently remove a task from the list.

**Independent Test**: After adding a task, run `python -m app delete 1` and verify "Task 1 deleted." and task no longer in list.

### Controller Logic for Delete (SP-006)

- [ ] T036 [US4] Implement `delete_task(task_id: int) -> bool` in `app/controller.py`:
  - Calls store.delete()
  - Returns True if deleted
  - Raises ValueError if not found

### CLI for Delete Command (SP-009)

- [ ] T037 [US4] Implement `delete` command in `app/cli.py`:
  - Accepts `task_id: int` positional argument
  - Calls controller.delete_task()
  - Prints success: "Task [ID] deleted."
  - Handles ValueError → "Task not found: [ID]" to stderr, exit code 1

### Tests for User Story 4

- [ ] T038 [P] [US4] Add unit test for delete_task() success in `tests/unit/test_controller.py`
- [ ] T039 [P] [US4] Add unit test for delete_task() not found in `tests/unit/test_controller.py`
- [ ] T040 [P] [US4] Add CliRunner test for delete command in `tests/integration/test_cli.py`

**Checkpoint**: User Story 4 (Delete Task) fully functional. Tasks can be removed from the store.

---

## Phase 7: User Story 5 - Update Task (Priority: P2)

**Goal**: User can correct a typo or change priority of an existing task.

**Independent Test**: After adding "Buy Milk" with priority 2, run `python -m app update 1 --priority 1` and verify priority changed to 1, title unchanged.

### Controller Logic for Update (SP-006)

- [ ] T041 [US5] Implement `update_task(task_id: int, title: Optional[str] = None, priority: Optional[int] = None) -> Task` in `app/controller.py`:
  - Validates at least one of title/priority provided → ValueError("Nothing to update - provide --title or --priority")
  - Validates priority range if provided (1, 2, 3)
  - Calls store.update() with provided fields
  - Returns updated task
  - Raises ValueError if not found

### CLI for Update Command (SP-009)

- [ ] T042 [US5] Implement `update` command in `app/cli.py`:
  - Accepts `task_id: int` positional argument
  - Accepts `--title: str` optional argument
  - Accepts `--priority: int` optional argument
  - Calls controller.update_task()
  - Prints success: "Updated task [ID]: 'Title' (Priority: P)"
  - Handles validation errors → stderr, exit code 1

### Tests for User Story 5

- [ ] T043 [P] [US5] Add unit test for update_task() success (title only, priority only, both) in `tests/unit/test_controller.py`
- [ ] T044 [P] [US5] Add unit test for update_task() validation errors in `tests/unit/test_controller.py`
- [ ] T045 [P] [US5] Add CliRunner test for update command in `tests/integration/test_cli.py`

**Checkpoint**: User Story 5 (Update Task) fully functional. All 5 user stories now complete.

---

## Phase 8: Polish & Cross-Cutting Concerns

**Purpose**: Performance testing, final validation, and code quality

### Performance Testing (SP-012)

- [ ] T046 Create `tests/performance/test_performance.py` with performance test:
  - Insert 100 tasks
  - Measure list command execution time
  - Assert < 100ms (per PR-001, PR-002)

### SMART Success Evals Validation

- [ ] T047 Run SE-01: Verify `python -m app --help` displays all 5 commands
- [ ] T048 Run SE-02: Verify add "Test Task" --priority 1 output contains "ID: 1" and "Priority: 1"
- [ ] T049 Run SE-03: Verify list output contains ID, Status, Priority, Title columns
- [ ] T050 Run SE-04: Verify state persistence within session (add A, add B, list shows both)
- [ ] T051 Run SE-05: Verify complete 999 outputs "Task not found" to stderr
- [ ] T052 Run SE-06: Run `pytest --cov=app` and verify controller.py has 100% coverage
- [ ] T053 Run SE-07: Run performance test and verify list < 100ms with 100 tasks

### Code Quality

- [ ] T054 [P] Run `ruff check app/ tests/` and fix any linting issues
- [ ] T055 [P] Run `black app/ tests/` for formatting
- [ ] T056 Run all tests: `pytest tests/ -v --cov=app`

**Checkpoint**: Phase I implementation complete. All SMART Success Evals pass, code quality verified.

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies - can start immediately
- **Foundational (Phase 2)**: Depends on Setup completion - BLOCKS all user stories
- **User Stories (Phase 3-7)**: All depend on Foundational phase completion
  - User stories can proceed sequentially in priority order (P1 → P2)
  - US1 (Add) and US2 (List) are both P1, implement in order
  - US3 (Complete), US4 (Delete), US5 (Update) are all P2, can parallel after US1/US2
- **Polish (Phase 8)**: Depends on all user stories being complete

### User Story Dependencies

| Story | Priority | Depends On | Can Parallel With |
|-------|----------|------------|-------------------|
| US1 (Add) | P1 | Phase 2 only | - |
| US2 (List) | P1 | Phase 2, US1 (needs tasks to list) | - |
| US3 (Complete) | P2 | Phase 2, US1 (needs task to complete) | US4, US5 |
| US4 (Delete) | P2 | Phase 2, US1 (needs task to delete) | US3, US5 |
| US5 (Update) | P2 | Phase 2, US1 (needs task to update) | US3, US4 |

### Within Each User Story

1. Controller logic first (business rules)
2. CLI implementation second (presentation)
3. Tests can run in parallel with implementation for TDD approach

### Parallel Opportunities

- T003, T004: Setup `__init__.py` files
- T009, T010, T011, T012: Store methods after scaffold
- T014, T15, T16: Unit tests for store
- T022, T023, T024: US1 tests
- T028, T029, T030: US2 tests
- T033, T034, T035: US3 tests
- T038, T039, T040: US4 tests
- T043, T044, T045: US5 tests
- T054, T055: Code quality checks

---

## Parallel Example: Phase 2 Store Methods

```bash
# After T008 (add method), these can run in parallel:
Task: T009 - Implement get_all() in app/store.py
Task: T010 - Implement get_by_id() in app/store.py
Task: T011 - Implement delete() in app/store.py
Task: T012 - Implement update() in app/store.py
```

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Complete Phase 1: Setup
2. Complete Phase 2: Foundational (CRITICAL - Task model + Store)
3. Complete Phase 3: User Story 1 (Add Task)
4. **STOP and VALIDATE**: Test `python -m app add "Test" --priority 1` works
5. Continue with remaining stories

### Incremental Delivery

1. Setup + Foundational → Foundation ready
2. Add User Story 1 (Add) → Test independently → MVP!
3. Add User Story 2 (List) → Test independently → Can see tasks
4. Add User Story 3 (Complete) → Test independently → Full lifecycle
5. Add User Story 4 (Delete) → Test independently → Task removal
6. Add User Story 5 (Update) → Test independently → Task modification
7. Run SMART Evals → Final validation

### Sequential Strategy (Recommended for Solo Developer)

```
Phase 1 → Phase 2 → Phase 3 (US1) → Phase 4 (US2) → Phase 5 (US3) → Phase 6 (US4) → Phase 7 (US5) → Phase 8
```

---

## Task Summary

| Phase | Tasks | Parallel Tasks |
|-------|-------|----------------|
| Phase 1: Setup | 4 | 2 |
| Phase 2: Foundational | 13 | 7 |
| Phase 3: US1 Add | 6 | 3 |
| Phase 4: US2 List | 6 | 3 |
| Phase 5: US3 Complete | 5 | 3 |
| Phase 6: US4 Delete | 5 | 3 |
| Phase 7: US5 Update | 5 | 3 |
| Phase 8: Polish | 11 | 2 |
| **Total** | **55** | **26** |

---

## Notes

- All tasks include exact file paths for implementation
- [P] tasks = different files, no dependencies on incomplete tasks
- [Story] label maps task to specific user story for traceability
- Each user story should be independently completable and testable
- Commit after each task or logical group
- Stop at any checkpoint to validate story independently
- Run `pytest` frequently to catch regressions
