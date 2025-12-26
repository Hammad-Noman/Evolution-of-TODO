# ADR-002: Layered Architecture for Phase I CLI Application

> **Scope**: Document decision clusters, not individual technology choices. Group related decisions that work together (e.g., "Frontend Stack" not separate ADRs for framework, styling, deployment).

- **Status:** Accepted
- **Date:** 2025-12-25
- **Feature:** 001-todo-cli-commands
- **Context:** Phase I requires a CLI application with 5 commands (add, list, complete, delete, update) that follows Clean Code principles (SOLID) and enables future migration to FastAPI backend in Phase II. The application must be testable with critical path coverage and maintain <100ms performance.

<!-- Significance checklist (ALL must be true to justify this ADR)
     1) Impact: Long-term consequence for architecture/platform/security? YES - Defines how all code is structured and will persist through Phase II
     2) Alternatives: Multiple viable options considered with tradeoffs? YES - Monolith, MVC, 3-tier were evaluated
     3) Scope: Cross-cutting concern (not an isolated detail)? YES - Affects every file in the codebase
     If any are false, prefer capturing as a PHR note instead of an ADR. -->

## Decision

The application will use a **4-layer architecture** with clear separation of concerns.

**Selected Architecture:**
- **Models Layer** (`app/models.py`): Data structures (Task entity using dataclass)
- **Store Layer** (`app/store.py`): Data access with encapsulated ID generation (InMemoryStore)
- **Controller Layer** (`app/controller.py`): Business logic and validation
- **CLI Layer** (`app/cli.py`): Presentation layer (Typer commands)

**Key Design Principles:**
- Dependency Inversion: CLI depends on controller abstractions, not concrete implementations
- Single Responsibility: Each layer has one purpose (data structure, storage, logic, presentation)
- Testability: Each layer can be tested in isolation by mocking dependencies
- Encapsulation: Store manages its own state and ID generation (per user clarification)

**Data Flow:**
```
User Input → CLI Layer (Typer) → Controller Layer (Validation) → Store Layer (InMemoryStore) → Models Layer (Task)
          ↓                      ↓                       ↓                       ↓
   Rich Output ←   Success/Error Messages ←    Updated Task Data ←   Task Entity
```

## Consequences

### Positive

- **Clean Code Compliance**: Enforces SOLID principles (Single Responsibility, Dependency Inversion)
- **High Testability**: Unit tests can mock each layer independently (critical for 100% coverage)
- **Easy Extension**: New commands can be added by extending controller and CLI layers
- **Phase II Migration Ready**: Store layer can be swapped for database (SQLModel) without touching controller or CLI
- **Clear Separation**: Business logic is isolated from presentation, enabling reuse (e.g., web UI in Phase II)
- **Parallel Development**: Different team members can work on different layers simultaneously

### Negative

- **Overhead for Simple Application**: 4 layers may seem excessive for a 100-point Phase I project
- **Indirection Cost**: More code files and imports to navigate than a monolithic script
- **Learning Curve**: Team must understand layer responsibilities and dependency rules
- **Potential for Over-Abstraction**: If layers are too tightly coupled, benefits are lost

## Alternatives Considered

**Alternative A: Monolithic Script (Single File)**
- Structure: All code in one `todo.py` file with functions and Typer commands
- **Why Rejected:** Violates SOLID, difficult to test, impossible to migrate to Phase II without rewrite, code becomes unmaintainable as features grow

**Alternative B: MVC Pattern (Model-View-Controller)**
- Structure: Models (Task), Views (Rich tables), Controllers (logic)
- **Why Rejected:** Doesn't capture data access layer cleanly, controller would manage both business logic and storage, harder to swap store for database in Phase II

**Alternative C: 3-Tier Architecture (Presentation-Business-Data)**
- Structure: CLI (presentation), Controller (business + storage combined), Models (data)
- **Why Rejected:** Data access layer is coupled with business logic, violates Single Responsibility, harder to test store in isolation

**Alternative D: Hexagonal Architecture (Ports and Adapters)**
- Structure: Domain (Task), Ports (repository interface), Adapters (CLI, store)
- **Why Rejected:** Over-engineering for Phase I in-memory only, excessive indirection, harder to understand for junior developers

## References

- Feature Spec: [specs/001-todo-cli-commands/spec.md](../../specs/001-todo-cli-commands/spec.md)
- Implementation Plan: [specs/001-todo-cli-commands/plan.md](../../specs/001-todo-cli-commands/plan.md)
- Research Findings: [specs/001-todo-cli-commands/research.md](../../specs/001-todo-cli-commands/research.md)
- Constitution: [.specify/memory/constitution.md](../../.specify/memory/constitution.md)
- Related ADRs: [ADR-001: CLI Framework and Presentation Stack](001-cli-framework-and-presentation-stack.md)
- Evaluator Evidence: [history/prompts/001-todo-cli-commands/002-plan-phase-1-cli.architecture.prompt.md](../../history/prompts/001-todo-cli-commands/002-plan-phase-1-cli.architecture.prompt.md)
