# Implementation Plan: Conversational AI & MCP Agents

**Branch**: `003-conversational-ai-mcp` | **Date**: 2025-12-31 | **Spec**: [spec.md](./spec.md)
**Input**: Feature specification from `/specs/003-conversational-ai-mcp/spec.md`

## Summary

Transform the Phase II full-stack task management application into an intelligent conversational system using OpenAI Agents SDK and Model Context Protocol (MCP). Users will create, query, update, and delete tasks through natural language conversation instead of form-based interactions. The system will maintain persistent conversation history, understand context and pronouns, and gracefully handle parsing failures with a maximum of 2 clarifying questions before offering form fallback.

**Core Technical Approach**:
- OpenAI Agents SDK integrated into FastAPI backend for intent recognition and tool orchestration
- Four MCP tools (create_task, query_tasks, update_task, delete_task) wrapping existing Phase II CRUD services
- REST-first communication via POST /api/chat endpoint (WebSocket streaming deferred to Phase IV)
- Token-based conversation context window (~4000 tokens) with FIFO pruning
- Row-level security with user_id injection into all tool calls
- Three-tier error handling: retry with exponential backoff → model fallback → graceful failure
- Structured event logging for 95% accuracy validation

## Technical Context

**Language/Version**: Python 3.13+ (backend), TypeScript 5+ (frontend)
**Primary Dependencies**:
- Backend: FastAPI, SQLModel, OpenAI Agents SDK, dateparser, tenacity, slowapi, tiktoken
- Frontend: Next.js 16+ (App Router), React 18+, Better Auth
**Storage**: Neon Serverless PostgreSQL (existing Phase II database + new Message and Session tables)
**Testing**: pytest (backend), Jest/React Testing Library (frontend)
**Target Platform**: Web application (Linux server for backend, modern browsers for frontend)
**Project Type**: Web (frontend + backend)
**Performance Goals**:
- Simple queries (no tool calls): <2 seconds response time
- Complex queries (with tool calls): <5 seconds response time
- Database query optimization: indexed queries <100ms
**Constraints**:
- Token limit: ~4000 tokens per conversation context
- Rate limiting: 20 requests/minute per user
- Message length: 2000 characters maximum
- Clarification limit: 2 turns before form fallback
**Scale/Scope**:
- Support 100+ concurrent users
- Handle conversations with 100+ messages
- 95% parsing accuracy for common phrasing patterns
- <1% false positive rate (unintended task creation)

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

### ✅ Spec-Driven Development
- **Status**: PASS
- **Evidence**: Complete specification in `specs/003-conversational-ai-mcp/spec.md` with user stories, functional requirements, success criteria, and technical architecture
- **Plan Alignment**: All implementation will follow Specify → Plan → Tasks → Implement workflow

### ✅ PEP 8 Compliance
- **Status**: PASS
- **Tooling**: Using ruff and black for automatic formatting (already configured in Phase II)
- **Type Hints**: Required for all new Python functions (FastAPI agent endpoints, MCP tools)

### ✅ Clean Code Principles
- **Status**: PASS
- **SOLID Alignment**:
  - Single Responsibility: Each MCP tool handles one CRUD operation
  - Open/Closed: Tool registry pattern allows adding new tools without modifying agent loop
  - Dependency Inversion: Agent depends on tool interface abstractions, not concrete implementations
- **KISS/YAGNI**: REST-first approach (no WebSockets), integrated MCP server (no separate service)

### ✅ Test Coverage
- **Status**: PASS (Planned)
- **Strategy**:
  - Unit tests: Individual MCP tool functions with mocked database
  - Integration tests: Full conversational workflows (create → query → complete)
  - Test corpus: 40 success patterns + 20 adversarial inputs
  - Automated eval script for accuracy measurement
- **Critical Paths**: Add task via chat → Query tasks → Mark complete → Delete task

### ✅ Technology Stack
- **Status**: PASS
- **Phase III Stack Alignment**:
  - ✅ AI Framework: OpenAI Agents SDK (as specified in constitution)
  - ✅ Frontend: Next.js 16+ (existing from Phase II)
  - ✅ Backend: FastAPI (existing from Phase II)
  - ✅ ORM: SQLModel (existing from Phase II)
  - ✅ Database: Neon PostgreSQL (existing from Phase II)
  - ✅ Authentication: Better Auth with JWT (existing from Phase II)

### ✅ Phase III Scope Compliance
- **Status**: PASS
- **IN SCOPE (Included)**:
  - ✅ All Phase II features maintained
  - ✅ Conversational AI interface (POST /api/chat)
  - ✅ OpenAI Agents SDK integration
  - ✅ MCP server with task tools (4 tools: create, query, update, delete)
  - ✅ Conversation history in database (Message and Session tables)
- **OUT OF SCOPE (Correctly Excluded)**:
  - ✅ Kubernetes deployment (Phase IV)
  - ✅ Kafka event streaming (Phase V)
  - ✅ Dapr integration (Phase V)

### ✅ Security Principles
- **Status**: PASS
- **Security Measures**:
  - Row-level security: user_id injection in all tool calls
  - Input sanitization: PII removal, length limiting (2000 chars)
  - Authentication: JWT tokens from existing Better Auth (HTTP-Only cookies)
  - No secrets in code: OpenAI API key in environment variables
  - Encryption at rest: Database-level encryption for conversation history

### ✅ Performance Guidelines
- **Status**: PASS
- **Phase III Goal**: <2s for AI chat responses (spec target: <2s simple, <5s complex)
- **Implementation**:
  - Token-based context pruning to minimize LLM prompt size
  - Database indexes on (session_id, created_at) for fast context retrieval
  - Exponential backoff for API retries (no redundant calls)

### 🟡 Complexity Violations Requiring Justification
- **Status**: NEEDS REVIEW
- **Potential Violations**: None identified. Architecture follows KISS principle with:
  - No new abstraction layers (tools wrap existing services)
  - No separate MCP server process (integrated into FastAPI)
  - No complex state machines (LLM handles context via conversation history)

## Project Structure

### Documentation (this feature)

```text
specs/003-conversational-ai-mcp/
├── spec.md              # Feature specification (completed)
├── plan.md              # This file (in progress)
├── research.md          # Phase 0 output (to be created)
├── data-model.md        # Phase 1 output (to be created)
├── quickstart.md        # Phase 1 output (to be created)
├── contracts/           # Phase 1 output (to be created)
│   ├── mcp-tools.json   # OpenAPI schema for MCP tools
│   └── chat-api.json    # OpenAPI schema for chat endpoint
└── tasks.md             # Phase 2 output (/sp.tasks command - NOT created by /sp.plan)
```

### Source Code (repository root)

```text
# Option 2: Web application (existing Phase II structure extended)

backend/
├── src/
│   ├── models/
│   │   ├── user.py              # Existing Phase II
│   │   ├── task.py              # Existing Phase II
│   │   ├── message.py           # NEW: Message entity for chat history
│   │   └── session.py           # NEW: Session entity for conversation threads
│   ├── services/
│   │   ├── auth.py              # Existing Phase II
│   │   ├── task_service.py      # Existing Phase II (CRUD operations)
│   │   ├── agent_service.py     # NEW: OpenAI Agent orchestration
│   │   ├── session_service.py   # NEW: Session management and context retrieval
│   │   └── mcp_tools.py         # NEW: MCP tool implementations
│   ├── api/
│   │   ├── auth.py              # Existing Phase II
│   │   ├── tasks.py             # Existing Phase II
│   │   └── chat.py              # NEW: POST /api/chat endpoint
│   ├── middleware/
│   │   ├── auth.py              # Existing Phase II
│   │   ├── sanitization.py      # NEW: Input sanitization (PII removal, length limit)
│   │   └── rate_limiter.py      # NEW: Sliding window rate limiter (20/min per user)
│   ├── schemas/
│   │   ├── task.py              # Existing Phase II
│   │   ├── chat.py              # NEW: ChatRequest, ChatResponse schemas
│   │   └── mcp_tools.py         # NEW: Pydantic schemas for MCP tool parameters
│   └── utils/
│       ├── temporal_parser.py   # NEW: dateparser wrapper for "next Monday" → datetime
│       └── token_counter.py     # NEW: tiktoken wrapper for context window management
└── tests/
    ├── unit/
    │   ├── test_mcp_tools.py    # NEW: Unit tests for each MCP tool
    │   ├── test_agent_service.py # NEW: Agent orchestration logic tests
    │   └── test_temporal_parser.py # NEW: Temporal parsing tests
    ├── integration/
    │   ├── test_chat_flow.py    # NEW: Full conversational workflows
    │   └── test_corpus.py       # NEW: Test corpus evaluation (40 success + 20 adversarial)
    └── contract/
        └── test_mcp_contract.py # NEW: Validate tool schemas match OpenAPI spec

frontend/
├── src/
│   ├── components/
│   │   ├── tasks/               # Existing Phase II (TaskList, TaskForm, etc.)
│   │   └── chat/                # NEW: Chat UI components
│   │       ├── ChatWindow.tsx   # Scrollable message list
│   │       ├── ChatInput.tsx    # Auto-expanding text area
│   │       ├── MessageBubble.tsx # User/assistant message display
│   │       ├── StatusIndicator.tsx # "Thinking..." / "Creating task..." states
│   │       └── SessionSidebar.tsx # Conversation history list
│   ├── pages/
│   │   ├── dashboard.tsx        # Existing Phase II (EXTENDED: add chat interface)
│   │   ├── login.tsx            # Existing Phase II
│   │   └── register.tsx         # Existing Phase II
│   ├── services/
│   │   ├── api.ts               # Existing Phase II (secure fetch wrapper)
│   │   └── chat.ts              # NEW: Chat API client (POST /api/chat)
│   └── hooks/
│       ├── useTasks.ts          # Existing Phase II
│       └── useChat.ts           # NEW: Chat state management and API calls
└── tests/
    ├── components/
    │   └── chat/                # NEW: Chat component tests
    └── integration/
        └── chat-flow.test.tsx   # NEW: E2E chat workflows

# New database migrations
backend/migrations/
└── 003_add_chat_tables.sql      # NEW: CREATE TABLE message, session with indexes
```

**Structure Decision**: Extending existing Phase II web application structure. Backend adds new models (Message, Session), services (agent_service, session_service, mcp_tools), and chat API endpoint. Frontend adds new chat UI components and hooks. No separate MCP server process - tools are integrated into FastAPI backend for simplicity and reduced latency.

## Complexity Tracking

> **No violations detected. This section left empty per template instructions.**

All architectural decisions follow KISS and YAGNI principles:
- OpenAI Agents SDK provides built-in intent recognition (no separate NLP pipeline)
- MCP tools integrated into FastAPI backend (no separate service/container)
- REST-first communication (no WebSocket complexity until Phase IV)
- Token-based context window (no complex summarization algorithms)
- Database-level encryption (no custom key management)

## Phase 0: Research & Technical Decisions

### Research Areas

Based on Technical Context, the following areas require detailed research to resolve architectural decisions:

1. **OpenAI Agents SDK Integration Pattern**
   - Decision needed: How to structure agent initialization and tool registration
   - Key questions: Tool schema generation, error handling patterns, streaming support
   - Research output: Code examples for FastAPI + OpenAI Agents integration

2. **Token-Based Context Window Implementation**
   - Decision needed: Exact algorithm for token counting and message pruning
   - Key questions: Which tiktoken encoding to use, performance of token counting, edge cases
   - Research output: Python implementation of sliding window with token limits

3. **MCP Tool Security Pattern**
   - Decision needed: How to inject user_id into tool context without exposing to LLM
   - Key questions: Dependency injection pattern in OpenAI Agents SDK, context propagation
   - Research output: Security wrapper pattern for tool execution

4. **Rate Limiting Implementation**
   - Decision needed: In-memory vs. Redis for rate limit storage
   - Key questions: Persistence requirements, distributed deployment considerations
   - Research output: slowapi configuration for 20 req/min per user

5. **Temporal Parsing Edge Cases**
   - Decision needed: How to handle ambiguous dates (e.g., "next Friday" on a Friday)
   - Key questions: Timezone handling, relative vs. absolute dates, error cases
   - Research output: dateparser configuration and validation logic

6. **Database Migration Strategy**
   - Decision needed: How to add Message/Session tables without disrupting Phase II
   - Key questions: Foreign key constraints, index creation performance, rollback strategy
   - Research output: Alembic migration script with zero downtime

7. **Test Corpus Design**
   - Decision needed: What constitutes "common phrasing patterns" for 95% accuracy goal
   - Key questions: Coverage of intents, edge cases, adversarial examples
   - Research output: JSON file with 40 success patterns + 20 adversarial inputs

8. **Frontend Chat UI Patterns**
   - Decision needed: Optimistic updates vs. server-driven message rendering
   - Key questions: Scroll behavior, message grouping, retry UX
   - Research output: React component architecture for chat interface

### Research Outputs Required

Each research area above will be documented in `research.md` with:
- **Decision**: Concrete choice made (e.g., "Use in-memory rate limiting with Redis backup")
- **Rationale**: Why this choice best fits requirements (e.g., "In-memory sufficient for Phase III scale")
- **Alternatives Considered**: What else was evaluated (e.g., "Redis-only: overkill for single-instance")
- **Implementation Notes**: Key code patterns or configurations
- **Risks**: Known limitations or future migration needs

## Phase 1: Data Model & API Contracts

### Entities (to be extracted to data-model.md)

From spec.md Key Entities section:

1. **Message** (NEW)
   - id: UUID (primary key)
   - session_id: UUID (foreign key → Session)
   - user_id: UUID (foreign key → User)
   - role: ENUM('user', 'assistant')
   - content: TEXT
   - created_at: TIMESTAMP
   - metadata: JSONB (tool_calls, tool_results, token_count)
   - Relationships: belongs_to Session, belongs_to User
   - Validation: role must be 'user' or 'assistant', content non-empty

2. **Session** (NEW)
   - id: UUID (primary key)
   - user_id: UUID (foreign key → User)
   - started_at: TIMESTAMP
   - ended_at: TIMESTAMP (nullable)
   - title: VARCHAR(200) (default: first 50 chars of first message)
   - metadata: JSONB (model_version, etc.)
   - Relationships: has_many Messages, belongs_to User
   - State transitions: active → ended (via timeout or user action)

3. **Task** (EXISTING from Phase II)
   - No schema changes required
   - Accessed via MCP tools instead of direct API calls

4. **User** (EXISTING from Phase II)
   - No schema changes required
   - New relationships: has_many Sessions, has_many Messages

### API Contracts (to be generated in contracts/)

**New Endpoint: POST /api/chat**

Request:
```json
{
  "message": "string (1-2000 chars)",
  "session_id": "UUID (optional - creates new if omitted)"
}
```

Response:
```json
{
  "message": "string (assistant response)",
  "session_id": "UUID (current or new session)",
  "metadata": {
    "tool_calls": ["array of {function_name, arguments}"],
    "processing_time_ms": "number",
    "token_count": "number"
  }
}
```

**MCP Tool Contracts** (internal, not exposed as REST endpoints):

1. create_task(title: str, priority: int = 1, due_date_text: str | None) → {task_id: UUID}
2. query_tasks(search_text: str | None, is_completed: bool | None, priority: int | None, limit: int = 5) → [{id, title, priority, is_completed}]
3. update_task(task_id: UUID, is_completed: bool | None, priority: int | None, title: str | None) → {success: bool}
4. delete_task(task_id: UUID) → {success: bool}

### Quickstart (to be generated in quickstart.md)

Will include:
- Prerequisites: Phase II application running, OpenAI API key configured
- Setup: Database migration commands, environment variables
- Testing: How to run test corpus, interpret results
- Usage: Example chat interactions demonstrating all 4 intents

## Phase 2: Task Breakdown

**NOT CREATED BY THIS COMMAND**

After Phase 1 artifacts are generated and validated, run `/sp.tasks` to create `tasks.md` with atomic, testable implementation tasks.

Expected task categories:
1. Database migrations (Message, Session tables + indexes)
2. Backend: MCP tool implementations (4 tools)
3. Backend: Agent service (OpenAI SDK integration, tool registry, agent loop)
4. Backend: Session service (context retrieval, token counting, pruning)
5. Backend: Chat API endpoint (POST /api/chat)
6. Backend: Middleware (sanitization, rate limiting)
7. Frontend: Chat UI components (ChatWindow, ChatInput, MessageBubble, etc.)
8. Frontend: Chat API integration (useChat hook)
9. Testing: Unit tests (MCP tools, agent service, temporal parser)
10. Testing: Integration tests (conversational workflows)
11. Testing: Test corpus creation and evaluation script

## Validation Gates

### Pre-Phase 0 (CURRENT)
- ✅ Specification complete and reviewed
- ✅ Constitution check passed
- ✅ Technical context documented
- 🔄 Plan template filled (in progress)

### Post-Phase 0 (Before Phase 1)
- [ ] Research.md created with all 8 areas documented
- [ ] All "NEEDS CLARIFICATION" items resolved
- [ ] Architectural decisions validated against spec requirements
- [ ] Re-run Constitution Check to ensure no new violations

### Post-Phase 1 (Before /sp.tasks)
- [ ] data-model.md generated with complete entity schemas
- [ ] contracts/ generated with OpenAPI schemas for chat endpoint and MCP tools
- [ ] quickstart.md generated with setup and testing instructions
- [ ] Agent context updated with new technologies (if any)
- [ ] Database migration scripts created and tested on dev database

### Post-Phase 2 (/sp.tasks output)
- [ ] tasks.md generated with atomic, dependency-ordered tasks
- [ ] Each task has: ID, description, acceptance criteria, test cases
- [ ] Task dependencies mapped to implementation sequence
- [ ] Ready for /sp.implement command

## Next Steps

1. **Execute Phase 0 Research** (NEXT ACTION)
   - Create `specs/003-conversational-ai-mcp/research.md`
   - Document all 8 research areas with decisions, rationale, alternatives
   - Resolve any remaining architectural ambiguities

2. **Execute Phase 1 Design** (After Phase 0)
   - Generate `data-model.md` from spec entities
   - Generate `contracts/` with OpenAPI schemas
   - Generate `quickstart.md` with setup instructions
   - Run agent context update script

3. **Generate Tasks** (After Phase 1)
   - Run `/sp.tasks` command
   - Review generated `tasks.md` for completeness
   - Validate task dependencies and sequencing

4. **Begin Implementation** (After tasks.md validated)
   - Run `/sp.implement` command
   - Execute tasks sequentially with test-first approach
   - Create PHRs for significant implementation milestones

---

**Plan Status**: Phase 0 Research Required
**Blocking Items**: None (ready to proceed with research)
**Estimated Completion**: 2-3 days (research → design → tasks → implement)
