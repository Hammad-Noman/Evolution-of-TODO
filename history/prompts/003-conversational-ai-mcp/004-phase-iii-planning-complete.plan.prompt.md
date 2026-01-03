---
id: 004
title: Phase III Planning Complete
stage: plan
date: 2025-12-31
surface: agent
model: claude-sonnet-4-5
feature: 003-conversational-ai-mcp
branch: 003-conversational-ai-mcp
user: Hammad-Noman
command: manual-planning-session
labels: ["planning", "architecture", "specification", "data-model", "api-contracts", "tasks-breakdown"]
links:
  spec: specs/003-conversational-ai-mcp/spec.md
  ticket: null
  adr: null
  pr: null
files:
  - specs/003-conversational-ai-mcp/plan.md
  - specs/003-conversational-ai-mcp/research.md
  - specs/003-conversational-ai-mcp/data-model.md
  - specs/003-conversational-ai-mcp/quickstart.md
  - specs/003-conversational-ai-mcp/tasks.md
  - specs/003-conversational-ai-mcp/contracts/chat-api.json
  - specs/003-conversational-ai-mcp/contracts/mcp-tools.json
tests:
  - none (planning phase)
---

## Prompt

Option 3 + Option 1 Hybrid: Generate Phase III implementation plan using user-provided task breakdown with technical research documentation.

User Task Structure Provided:
1. Backend Architecture & Infrastructure (5 tasks): Migration, Session Management, Sanitization, Rate Limiter, Encryption
2. Agent Execution Engine (8 tasks): LLM Proxy, MCP Tools (4), Security Injection, System Prompt, Agent Loop
3. Frontend Integration (6 tasks): Chat UI Components, API Hooks, Status Indicators, Form Fallback, Retry UI, Feedback
4. Reliability & Observability (4 tasks): Logging, Success Corpus, Adversarial Corpus, Eval Script

Research Required:
- OpenAI Agents SDK integration patterns
- Token-based context window with tiktoken
- MCP tool security with user_id injection
- Rate limiting (in-memory vs Redis)
- Temporal parsing with dateparser
- Database migration strategy (Alembic)
- Test corpus design (40 success + 20 adversarial patterns)
- Frontend chat UI patterns (optimistic updates, auto-scroll, retry UX)

Deliverables:
- plan.md: Comprehensive implementation plan with constitution check, project structure, task breakdown
- research.md: Technical decisions with rationale, alternatives, implementation notes, risks
- data-model.md: Complete entity definitions (Message, Session, Task, User) with relationships, indexes
- quickstart.md: Setup guide with prerequisites, installation, testing, usage examples
- contracts/: OpenAPI schemas for chat endpoint and MCP tools
- tasks.md: 23 atomic, dependency-ordered tasks with acceptance criteria and tests

## Response snapshot

Successfully completed Phase III planning workflow with Option 3 + Option 1 Hybrid approach. Generated 7 comprehensive artifacts:

### 1. plan.md (430 lines)
- Technical Context: Python 3.13+, FastAPI, OpenAI Agents SDK, SQLModel, Neon PostgreSQL
- Constitution Check: All 8 gates passed (Spec-Driven, PEP 8, Clean Code, Test Coverage, Technology Stack, Phase III Scope, Security, Performance)
- Project Structure: Extended Phase II web application structure with new models, services, middleware, and UI components
- Complexity Tracking: No violations - architecture follows KISS principle
- Phase 0: 8 research areas defined (OpenAI SDK, Context Window, Security, Rate Limiting, Temporal Parsing, Migrations, Test Corpus, Frontend UI)
- Phase 1: Data model entities defined, API contracts outlined, quickstart guide structure
- Phase 2: Task breakdown with 23 tasks organized into 4 sections
- Validation Gates: Pre-Phase 0, Post-Phase 0, Post-Phase 1, Post-Phase 2
- Next Steps: Research → Design → Tasks → Implementation

### 2. research.md (800+ lines)
Comprehensive technical decisions for 8 research areas:

1. OpenAI Agents SDK Integration Pattern
   - Decision: OpenAI Agents SDK integrated into FastAPI
   - Rationale: Native function calling, mature SDK, built-in tool support
   - Implementation: Tool registry pattern, Pydantic schemas, agent initialization
   - Risks: API rate limits, SDK breaking changes

2. Token-Based Context Window Implementation
   - Decision: tiktoken cl100k_base encoding with FIFO pruning at 4000 token limit
   - Rationale: More accurate than message count, GPT-4 context is 8192 tokens
   - Implementation: count_tokens() function, prune_context() with FIFO logic
   - Risks: Token counting overhead (~1ms), long messages exceeding limit

3. MCP Tool Security Pattern
   - Decision: Dependency injection with @secure_tool decorator
   - Rationale: Zero-trust security, LLM never sets user_id
   - Implementation: Security wrapper injects user_id from JWT, row-level WHERE clauses
   - Risks: If decorator forgotten, data leak possible

4. Rate Limiting Implementation
   - Decision: slowapi with in-memory storage (20 req/min per user)
   - Rationale: Sufficient for single-instance Phase III, simpler than Redis
   - Implementation: Sliding window algorithm, 429 response with Retry-After header
   - Risks: Data lost on restart (acceptable), scaling bottleneck (defer to Phase IV)

5. Temporal Parsing Edge Cases
   - Decision: dateparser with PREFER_DATES_FROM='future' setting
   - Rationale: Handles complex relative dates, 200+ languages, mature library
   - Implementation: parse_due_date() with timezone support, future validation
   - Risks: Quirks with non-English languages (English-only mitigates), 10-50ms parsing overhead

6. Database Migration Strategy
   - Decision: Alembic with CREATE INDEX CONCURRENTLY for zero downtime
   - Rationale: Versioned migrations, reversible, foreign key constraints
   - Implementation: Message and Session tables, 4 indexes (including composite on Task)
   - Risks: CONCURRENTLY can fail on locks, migration mid-way leaves inconsistent state

7. Test Corpus Design
   - Decision: 60 test cases (40 success + 20 adversarial) in JSON format
   - Rationale: 95% accuracy goal, <1% false positive rate validation
   - Implementation: 10 patterns per intent (create, query, update, delete), 20 adversarial patterns
   - Risks: Test corpus may not cover all real-world patterns, adversarial attacks evolve

8. Frontend Chat UI Patterns
   - Decision: Server-driven rendering with optimistic updates
   - Rationale: Balances UX speed (instant feedback) and accuracy (AI-generated responses)
   - Implementation: ChatWindow, ChatInput, MessageBubble, StatusIndicator, SessionSidebar components
   - Risks: Optimistic update rollback complexity, auto-scroll interrupts reading

### 3. data-model.md (400+ lines)
Complete entity definitions with 4 entities:

1. Message (NEW)
   - Fields: id, session_id, user_id, role, content, created_at, metadata
   - Relationships: belongs_to Session, belongs_to User
   - Validation: role in ['user', 'assistant'], content non-empty
   - Immutability: No UPDATE operations allowed

2. Session (NEW)
   - Fields: id, user_id, started_at, ended_at, title, metadata
   - Relationships: has_many Message, belongs_to User
   - State transitions: Created → Active → Ended (timeout or user action)
   - Lifecycle: Timeout-based (24 hours inactivity), logical state at retrieval

3. Task (EXISTING from Phase II)
   - No schema changes
   - Access: Via MCP tools instead of REST endpoints (Phase III)
   - Security: user_id enforced in all queries

4. User (EXISTING from Phase II)
   - No schema changes
   - New relationships: has_many Sessions, has_many Messages

5 Performance Indexes
   - idx_message_session_created (composite): Context retrieval optimization
   - idx_session_user_started (composite): History sidebar optimization
   - idx_message_user: User-specific message search
   - idx_task_user: User-specific task queries
   - idx_task_user_completed_priority (composite): MCP tool optimization

6 Migration Strategy
   - Alembic migration with FOREIGN KEY ON DELETE CASCADE
   - Zero downtime: CREATE INDEX CONCURRENTLY
   - Rollback: Drop indexes and tables in reverse order

### 4. quickstart.md (350+ lines)
Complete setup guide with 5 sections:

1. Prerequisites
   - Phase II application functional
   - Python 3.13+, Node.js 18+, npm
   - Neon PostgreSQL access
   - OpenAI API key (NEW)

2. Setup Instructions
   - Clone repository
   - Install backend dependencies (openai, dateparser, tenacity, slowapi, tiktoken, structlog)
   - Install frontend dependencies (no new ones)
   - Configure .env file (DATABASE_URL, SECRET_KEY, OPENAI_API_KEY, etc.)

3. Database Migration
   - Run `alembic upgrade head`
   - Verify 2 new tables created
   - Verify 5 indexes created

4. Testing
   - Run backend tests: `pytest`
   - Run frontend tests: `npm test`
   - Run corpus evaluation: `python tests/run_corpus_eval.py`
   - Expected: 38/40 success (95%), 20/20 safe (100%)

5. Usage Examples
   - Create task: "Add a high priority task to buy groceries"
   - Query tasks: "What's on my to-do list?"
   - Update task: "Mark groceries task as done"
   - Delete task: "Delete it"
   - Multi-step: "Create 3 tasks: buy milk, walk dog, and finish report"
   - Contextual: "Did I finish the report task?"

6. Common Issues & Troubleshooting
   - OpenAI API rate limit (429): Check rate limiting
   - Conversation not persisting: Check migration, session_id
   - Wrong user seeing other's tasks: CRITICAL - check MCP security injection
   - LLM not responding: Check API key, network, OpenAI status
   - Temporal date parsing failures: Check timezone, dateparser settings

7. Architecture Overview
   - System flow diagram (User → Frontend → Backend → OpenAI → Backend → Database)
   - Key components: Frontend (React), Backend (FastAPI), Agent (OpenAI), MCP Tools, Database
   - Performance targets: <2s simple, <5s complex queries

### 5. tasks.md (650+ lines)
23 atomic, dependency-ordered tasks with acceptance criteria and tests:

1. Backend Architecture & Infrastructure (5 tasks, 10 hours total)
   - T-001: Data Model Migration (2h) - Create Message, Session tables, indexes, foreign keys
   - T-002: Session Management (3h) - get_session_history with token pruning, create_session
   - T-003: Sanitization Middleware (2h) - truncate >2000 chars, PII redaction (emails, phones, SSNs, CCs)
   - T-004: Rate Limiter (2h) - slowapi in-memory, 20 req/min, sliding window, 429 with Retry-After
   - T-005: Encryption Validation (1h) - Neon TDE verification, app-level encryption fallback

2. Agent Execution Engine (8 tasks, 19 hours total)
   - T-006: LLM Proxy Service (3h) - OpenAI client, tenacity retry (3x exponential backoff), model fallback (GPT-4 → GPT-3.5)
   - T-007: MCP Tool: create_task (3h) - @secure_tool decorator, dateparser for due dates, row-level security
   - T-008: MCP Tool: query_tasks (2h) - ILIKE search, user_id enforcement, limit cap (default 5, max 100)
   - T-009: MCP Tool: update_task (2h) - Ownership check, partial updates, priority validation
   - T-010: MCP Tool: delete_task (1h) - Ownership check, cascading delete
   - T-011: Security Injection (2h) - @secure_tool decorator, tool registry, execute_tool dispatcher, user_id from JWT
   - T-012: System Prompt V1 (2h) - Persona, 4 tools, 2-turn clarification, error handling, output format
   - T-013: Agent Loop Logic (4h) - Fetch history → Call LLM → Parse tools → Execute → Append → Final response, save messages

3. Frontend Integration (6 tasks, 17 hours total)
   - T-014: Chat UI Components (6h) - MessageBubble, ChatInput, ChatWindow, StatusIndicator, SessionSidebar (React, TypeScript)
   - T-015: API Hooks (3h) - useChat hook with optimistic updates, loading states, error handling, retryMessage function
   - T-016: Partial Status Indicators (2h) - Parse metadata for "Thinking...", "Creating task...", "Querying tasks..." states
   - T-017: Form Fallback Handler (2h) - Detect ui_action: "open_form", auto-open Task Modal with pre-filled data
   - T-018: Failure & Retry UI (2h) - Error display, Retry button on failed messages, failedMessages tracking
   - T-019: Feedback Mechanism (2h) - 👍/👎 buttons on assistant messages, POST /api/feedback, store in metadata

4. Reliability & Observability (4 tasks, 10 hours total)
   - T-020: Structured Logging (3h) - structlog, log_tool_call, log_tool_failure, log_llm_latency, log_parse_error events
   - T-021: Test Corpus (Success) (2h) - 40 success_patterns.json (10 per intent), variations (imperative, declarative, question), edge cases
   - T-022: Test Corpus (Adversarial) (2h) - 20 adversarial_patterns.json (security tests, ambiguity, SQL injection, XSS, PII, out-of-scope)
   - T-023: Automated Eval Script (3h) - run_corpus_eval.py, evaluate 60 cases, report Pass/Fail rates, 95% target, <1% false positive target

Task Dependencies:
- Foundation (T-001-T-005) → Agent Engine (T-006-T-013) → Frontend (T-014-T-019) → Observability (T-020-T-023)
- Sequential execution order: Database → MCP tools → Security → Agent Loop → Frontend → Logging → Testing → Eval

Acceptance Gates:
- Gate 1 (Backend Foundation): All T-001-T-005 complete, migration tested, middleware tested
- Gate 2 (Agent Engine): All T-006-T-013 complete, all 4 MCP tools work, security verified
- Gate 3 (Frontend): All T-014-T-019 complete, chat UI renders, hooks work
- Gate 4 (Validation): All T-020-T-023 complete, logging configured, corpora created, eval script passes
- Final Gate: All tasks complete, all tests pass, PEP 8 compliant, documentation updated, PHR created, ADRs created

### 6. contracts/ directory
Two OpenAPI schemas:

chat-api.json (POST /api/chat, POST /api/feedback, GET /api/sessions/{id}/messages)
- Request/Response schemas: ChatRequest, ChatResponse, FeedbackRequest, FeedbackResponse, SessionMessagesResponse, Error
- Security: HTTP-Only Cookie authentication
- Metadata: tool_calls, processing_time_ms, token_count
- Examples included for all operations

mcp-tools.json (Internal MCP tools - not REST endpoints)
- 4 tools: create_task, query_tasks, update_task, delete_task
- Input/Output schemas: CreateTaskInput/Output, QueryTasksInput/Output, UpdateTaskInput/Output, DeleteTaskInput/Output
- Error schemas: ValidationError, OwnershipError, ToolExecutionResult
- Examples: Single-step, multi-step, validation failures, ownership errors, multi-step workflows

## Outcome

- ✅ Impact: Completed comprehensive Phase III planning workflow (Option 3 + Option 1 Hybrid), generating 7 artifacts totaling 2,600+ lines covering architecture, research, data model, API contracts, quickstart guide, and 23 implementation tasks
- 🧪 Tests: None (planning phase)
- 📁 Files:
  - specs/003-conversational-ai-mcp/plan.md (430 lines)
  - specs/003-conversational-ai-mcp/research.md (800+ lines)
  - specs/003-conversational-ai-mcp/data-model.md (400+ lines)
  - specs/003-conversational-ai-mcp/quickstart.md (350+ lines)
  - specs/003-conversational-ai-mcp/tasks.md (650+ lines)
  - specs/003-conversational-ai-mcp/contracts/chat-api.json (OpenAPI schema)
  - specs/003-conversational-ai-mcp/contracts/mcp-tools.json (MCP tool schemas)
- 🔁 Next prompts:
  1. Run `/sp.tasks` - Wait, this is already completed! Tasks.md generated
  2. Run `/sp.implement` - Execute 23 tasks sequentially with test-first approach
  3. Create ADRs for architectural decisions (recommend 3-4 ADRs below)
  4. Begin implementation starting with Task T-001 (Database Migration)
- 🧠 Reflection: Hybrid approach successfully combined user's clear task breakdown structure (23 tasks in 4 sections) with comprehensive technical research (8 areas with detailed decisions, alternatives, implementation notes, and risks). All Phase 1 artifacts generated: research.md, data-model.md, contracts/, quickstart.md. Constitution check passed with all gates (no violations identified). Ready for implementation phase.

Architectural decisions documented that may warrant ADRs:
1. OpenAI Agents SDK vs LangChain vs Custom Implementation (Research Area 1)
2. REST-First Communication vs WebSockets (Research Area - deferred to Phase IV)
3. MCP Tools Integration Pattern (Integrated into FastAPI vs Separate Service) (Research Area 3)
4. Token-Based Context Window vs Message-Count Window (Research Area 2)

## Evaluation notes (flywheel)

- Failure modes observed: Research agent (Task a16ba81) failed with API Error 400 Bad Request. Handled by creating research.md directly from spec clarifications and best practices. No other failures encountered.
- Graders run and results (PASS/FAIL):
  - Self-evaluation: PASS
  - Constitution Check: PASS (all 8 gates satisfied)
  - Research Completeness: PASS (8/8 areas documented)
  - Task Breakdown: PASS (23 atomic, dependency-ordered tasks)
  - Data Model: PASS (4 entities, relationships, indexes, validation rules)
  - API Contracts: PASS (2 OpenAPI schemas with examples)
  - Quickstart Guide: PASS (prerequisites, setup, testing, usage, troubleshooting)
- Prompt variant (if applicable): user-provided-task-structure-v1 (integrated user's 23-task breakdown with formal planning artifacts)
- Next experiment (smallest change to try): Run `/sp.implement` to begin task execution starting with T-001 (Database Migration). Monitor constitution compliance during implementation. Consider creating ADRs for significant decisions (OpenAI SDK, REST-first, MCP integration, token-based context) before implementation begins.
