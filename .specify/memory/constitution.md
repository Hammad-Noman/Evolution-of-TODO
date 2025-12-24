# Evolution of TODO - Hackathon II Constitution

## Core Principles

### I. Spec-Driven Development (NON-NEGOTIABLE)
All development follows the **Specify → Plan → Tasks → Implement** workflow:
- **NO MANUAL CODING ALLOWED** - Every feature must be specified first
- Claude Code generates all implementation from specs
- Spec refinement continues until Claude produces correct output
- Each code change must map to a validated task in `speckit.tasks`
- Phase boundaries are strictly enforced - no cross-phase feature development

### II. PEP 8 Compliance
Python code must strictly follow PEP 8 style guide:
- Use `ruff` or `black` for automatic formatting
- Maximum line length: 88 characters (black default)
- Use descriptive variable and function names (snake_case)
- Class names use PascalCase
- Import order: standard library → third-party → local imports
- Type hints required for all function signatures
- Docstrings follow Google style or NumPy style

### III. Clean Code Principles
Code must be maintainable, readable, and遵循 SOLID principles:
- **Single Responsibility**: Each function/class has one reason to change
- **Open/Closed**: Open for extension, closed for modification
- **Liskov Substitution**: Subtypes must be substitutable for base types
- **Interface Segregation**: Many client-specific interfaces better than one general interface
- **Dependency Inversion**: Depend on abstractions, not concretions
- Functions should be small and do one thing
- Avoid magic numbers and strings - use named constants
- DRY (Don't Repeat Yourself) - extract repeated code
- KISS (Keep It Simple, Stupid) - prefer simple solutions
- YAGNI (You Aren't Gonna Need It) - implement only what's needed now

### IV. Test Coverage (NON-NEGOTIABLE)
Testing strategy: **Integration + Unit Tests**
- **Unit Tests**: Test individual functions in isolation using `pytest`
- **Integration Tests**: Test complete user workflows and interactions
- **Critical Paths Coverage**: Focus on core user paths (add → list → complete → delete)
- All tests must pass before any implementation submission
- Tests are written BEFORE implementation (TDD approach preferred)
- Mock external dependencies for unit tests
- Integration tests cover critical user paths (add → list → complete → delete)

### V. Command-Line Interface Design
Phase 1 console application uses CLI-style commands:
- Commands: `add`, `delete`, `update`, `list`, `complete`
- Subcommands for options (e.g., `add --title "Task name" --desc "Description"`)
- Clear error messages go to stderr
- Success messages go to stdout
- Support JSON output format for integration testing
- Help text available for all commands (`--help` flag)
- Exit codes: 0 for success, non-zero for errors

## Technology Stack (NON-NEGOTIABLE)

### Phase I: Console Application
- **Language**: Python 3.13+
- **Package Manager**: UV
- **CLI Framework**: `typer` (modern, type-safe CLI library)
- **Testing**: `pytest`, `pytest-cov`
- **Linting/Formatting**: `ruff`, `black`
- **Type Checking**: `mypy` (optional but recommended)

### Phase II: Full-Stack Application
- **Frontend**: Next.js 16+ (App Router)
- **Backend**: Python FastAPI
- **ORM**: SQLModel
- **Database**: Neon Serverless PostgreSQL
- **Authentication**: Better Auth with JWT
- **CLI**: Claude Code, Spec-Kit Plus

### Phases III-V: Advanced Features
- **AI Framework**: OpenAI Agents SDK
- **MCP Server**: Official MCP SDK
- **UI**: OpenAI ChatKit
- **Containerization**: Docker, Docker Desktop
- **Orchestration**: Kubernetes (Minikube, DOKS, GKE, AKS, or OKE)
- **Package Manager**: Helm Charts
- **AI DevOps**: kubectl-ai, Kagent, Docker AI (Gordon)
- **Event Streaming**: Kafka (Redpanda recommended)
- **Distributed Runtime**: Dapr

## Phase Constraints

### Phase I Scope (100 points)
**IN SCOPE:**
- Add Task - Create new todo items
- Delete Task - Remove tasks from the list
- Update Task - Modify existing task details
- View Task List - Display all tasks
- Mark as Complete - Toggle task completion status
- In-memory storage (tasks lost on restart)
- CLI interface with command-line arguments
- Integration + Unit tests

**OUT OF SCOPE:**
- Persistent storage (database, files)
- User authentication
- Priorities, tags, categories
- Search, filter, sort
- Due dates, recurring tasks
- Web interface

### Phase II Scope (150 points)
**IN SCOPE:**
- All Phase I features as web application
- RESTful API endpoints
- Responsive frontend interface
- Persistent storage (Neon PostgreSQL)
- User authentication (Better Auth)
- JWT token-based API security

**OUT OF SCOPE:**
- AI chatbot interface
- MCP server
- Advanced features (priorities, tags, search)
- Kubernetes deployment

### Phase III Scope (200 points)
**IN SCOPE:**
- All Phase II features
- Conversational AI interface
- OpenAI Agents SDK integration
- MCP server with task tools
- Stateless chat endpoint
- Conversation history in database

**OUT OF SCOPE:**
- Kubernetes deployment
- Kafka event streaming
- Dapr integration

### Phase IV Scope (250 points)
**IN SCOPE:**
- All Phase III features
- Docker containerization
- Kubernetes deployment (Minikube)
- Helm charts
- kubectl-ai and Kagent usage
- Docker AI (Gordon) for operations

**OUT OF SCOPE:**
- Cloud deployment (DigitalOcean, GKE, AKS, OKE)
- Kafka integration
- Advanced features

### Phase V Scope (300 points)
**IN SCOPE:**
- All Phase IV features
- Cloud deployment (AKS/GKE/OKE)
- Kafka event streaming
- Dapr integration (Pub/Sub, State, Bindings, Secrets)
- Advanced features (recurring tasks, due dates, reminders)
- Priorities, tags, search, filter, sort
- CI/CD pipeline
- Monitoring and logging

## Development Workflow

### 1. Specification Phase (Specify)
- Create/Update `specs/<feature>/spec.md`
- Include user stories, requirements, acceptance criteria
- Define edge cases and constraints
- Get user approval before proceeding

### 2. Planning Phase (Plan)
- Generate `specs/<feature>/plan.md`
- Define architecture, components, interfaces
- Identify dependencies and sequencing
- Document technical decisions with rationale

### 3. Task Breakdown (Tasks)
- Create `specs/<feature>/tasks.md`
- Break plan into atomic, testable tasks
- Each task has: ID, description, preconditions, expected outputs
- Tasks reference spec and plan sections

### 4. Implementation (Implement)
- Claude Code executes tasks sequentially
- Code references Task IDs in comments
- No code without corresponding task
- Test each task before moving to next

### 5. Quality Gates
- All tests must pass
- Code must pass linting/formatting
- No TODO or FIXME comments in submitted code
- PHR (Prompt History Record) created for each major operation
- ADR (Architecture Decision Record) for significant decisions

## Error Handling Standards

- **User Input**: Validate all user input with clear error messages
- **Exception Handling**: Catch specific exceptions, not generic `Exception`
- **Error Messages**: User-friendly, actionable guidance
- **Logging**: Structured logging with appropriate levels (DEBUG, INFO, WARNING, ERROR)
- **Graceful Degradation**: Fail safely with informative messages

## Documentation Requirements

- **README.md**: Project overview, setup instructions, usage examples
- **CLAUDE.md**: Agent instructions for Claude Code
- **Specs/**: All specification files organized by feature and phase
- **Comments**: Code comments for complex logic only (clear code preferred)
- **Docstrings**: Required for all public functions and classes

## Security Principles

- **No Secrets in Code**: All secrets in environment variables or secure stores
- **Input Validation**: Validate and sanitize all user input
- **SQL Injection Prevention**: Use parameterized queries (SQLModel handles this)
- **Authentication**: JWT tokens with proper expiration
- **Authorization**: User data isolation enforced at API level

## Performance Guidelines

- **Phase I**: < 100ms for all in-memory operations
- **Phase II**: < 200ms for API endpoints (excluding database)
- **Phase III**: < 2s for AI chat responses
- **Phase IV**: < 500ms for container startup
- **Phase V**: < 100ms for event processing

## Code Review Standards

- Every PR must reference at least one task ID
- All tests must pass
- No breaking changes without ADR documentation
- Code must follow all principles in this constitution
- Reviewer must verify spec-to-code traceability

## Governance

### Authority
- This constitution supersedes all other project practices
- All phases must strictly adhere to phase scope constraints
- Amendments require documented rationale and migration plan

### Compliance Verification
- Judges will review the SDD process, prompts, and iterations
- Submissions evaluated based on spec-driven approach quality
- Manual coding will result in disqualification
- Code quality and test coverage are evaluated for each phase

### Migration
- If constitution is amended, update version and date
- Document what changed and why in a PHR
- Update all affected spec files if necessary

## Bonus Points Alignment

### Reusable Intelligence (+200 points)
- Create and use reusable intelligence via Claude Code Subagents
- Create and use Agent Skills
- Document intelligence patterns in `specs/`

### Cloud-Native Blueprints (+200 points)
- Create and use Cloud-Native Blueprints via Agent Skills
- Blueprint templates in `.specify/templates/`
- Document blueprint usage in specs

### Multi-language Support (+100 points)
- Urdu language support in chatbot
- Internationalization patterns in code

### Voice Commands (+200 points)
- Voice input for todo commands
- Speech-to-text integration

**Version**: 1.1.0 | **Ratified**: 2024-12-24 | **Last Amended**: 2024-12-24
