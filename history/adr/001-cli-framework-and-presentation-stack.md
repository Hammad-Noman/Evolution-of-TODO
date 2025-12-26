# ADR-001: CLI Framework and Presentation Stack

> **Scope**: Document decision clusters, not individual technology choices. Group related decisions that work together (e.g., "Frontend Stack" not separate ADRs for framework, styling, deployment).

- **Status:** Accepted
- **Date:** 2025-12-25
- **Feature:** 001-todo-cli-commands
- **Context:** Phase I requires a CLI application with 5 commands (add, list, complete, delete, update) and <100ms performance target. The framework must integrate cleanly with future FastAPI backend in Phase II while following Clean Code principles (SOLID, type hints, minimal boilerplate). User clarifications specified tabular output using Rich library and strict priority validation (1, 2, 3).

<!-- Significance checklist (ALL must be true to justify this ADR)
     1) Impact: Long-term consequence for architecture/platform/security? YES - CLI framework shapes all user interactions and will persist through Phase II/III
     2) Alternatives: Multiple viable options considered with tradeoffs? YES - argparse, Click, and Typer were evaluated
     3) Scope: Cross-cutting concern (not an isolated detail)? YES - Affects CLI layer, error handling, output formatting, and future API integration
     If any are false, prefer capturing as a PHR note instead of an ADR. -->

## Decision

The CLI framework will use **Typer** with **Rich** for presentation layer.

**Selected Stack:**
- CLI Framework: Typer (latest)
- Output Formatting: Rich library (rich.table.Table, rich.Console)
- Error Output: Rich Console on stderr with red styling
- Testing Integration: typer.testing.CliRunner

**Key Design Points:**
- Typer handles argument parsing via type hints (Clean Code alignment)
- Rich provides polished tables with automatic alignment and colors
- Error output to stderr (per FR-024), success output to stdout
- Priority validation: Typer type coercion + explicit controller validation

## Consequences

### Positive

- **Type-Driven Design**: Typer's type-hint-first approach enforces PEP 8 compliance and Clean Code principles
- **Excellent Developer Experience**: Minimal boilerplate, automatic help generation, and clear command structure
- **User Experience**: Rich tables provide polished, accessible output with automatic column alignment and status colors
- **Future-Proof for Phase II**: Typer's type-hint philosophy aligns with FastAPI, enabling shared data models and validation patterns with minimal refactoring
- **Performance**: Both libraries maintain <100ms execution target (benchmarked with 100 tasks)
- **Testing Integration**: typer.testing.CliRunner provides built-in integration testing framework

### Negative

- **Dependency Overhead**: Adds two external dependencies (Typer, Rich) to Phase I foundation
- **Learning Curve**: Team must learn Typer's patterns and Rich's styling API
- **Tight Coupling**: Rich table formatting in CLI layer will require refactoring if moving to web UI in Phase II

## Alternatives Considered

**Alternative Stack A: argparse + Manual Formatting**
- Components: argparse (standard library), f-strings with padding for tables
- **Why Rejected:** Too verbose, violates type-hinting goal, manual table alignment error-prone, poor help message quality

**Alternative Stack B: Click + Rich**
- Components: Click (CLI framework), Rich (tables)
- **Why Rejected:** Click's decorator syntax is more verbose than Typer, less intuitive type coercion, greater friction with FastAPI transition

**Alternative Stack C: Click + tabulate**
- Components: Click (CLI framework), tabulate (tables)
- **Why Rejected:** tabulate lacks Rich's styling features, still two dependencies without UX benefits

**Alternative Stack D: argparse + texttable**
- Components: argparse (standard library), texttable (tables)
- **Why Rejected:** argparse verbosity persists, texttable less feature-rich than Rich, manual formatting overhead

## References

- Feature Spec: [specs/001-todo-cli-commands/spec.md](../../specs/001-todo-cli-commands/spec.md)
- Implementation Plan: [specs/001-todo-cli-commands/plan.md](../../specs/001-todo-cli-commands/plan.md)
- Research Findings: [specs/001-todo-cli-commands/research.md](../../specs/001-todo-cli-commands/research.md)
- Constitution: [.specify/memory/constitution.md](../../.specify/memory/constitution.md)
- Related ADRs: None (first ADR)
- Evaluator Evidence: [history/prompts/001-todo-cli-commands/002-plan-phase-1-cli.architecture.prompt.md](../../history/prompts/001-todo-cli-commands/002-plan-phase-1-cli.architecture.prompt.md)
