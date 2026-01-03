---
id: 002
title: Phase III Specification Clarification
stage: spec
date: 2025-12-31
surface: agent
model: claude-sonnet-4-5
feature: 003-conversational-ai-mcp
branch: 003-conversational-ai-mcp
user: Hammad-Noman
command: manual-clarification-request
labels: ["specification", "clarification", "architecture", "mcp", "openai-agents", "database-schema", "security"]
links:
  spec: specs/003-conversational-ai-mcp/spec.md
  ticket: null
  adr: null
  pr: null
files:
  - specs/003-conversational-ai-mcp/spec.md
tests:
  - none
---

## Prompt

Write a detailed prompt to /sp.clarify the specifications written for Phase III of the hackathon.

### Context Provided
The user requested comprehensive clarifications across 8 critical areas of the Phase III specification:

1. AI Agent Framework & MCP Integration Architecture
2. Natural Language Parsing & Intent Recognition
3. Conversation Context Management
4. Database Schema for Messages & Sessions
5. Real-Time Communication Pattern
6. Security & Data Privacy
7. Error Handling & Graceful Degradation
8. Success Metrics Validation

Each area required concrete architectural decisions, implementation approaches, data schemas, and validation strategies to transform the high-level spec into an implementation-ready document.

## Response snapshot

### 1. AI Agent Framework & MCP Integration Architecture

**Framework Selection**: OpenAI Agents SDK

**MCP Tool Structure Strategy**:
- **Registry**: Central tool_registry dictionary mapping tool names to executable Python functions
- **Schema Definition**: JSON Schema auto-generated via Pydantic describing parameters to OpenAI API
- **Context Injection**: Dependency Injection pattern where tool execution wrapper automatically injects current_user and db_session

**Exact Interface Contracts**:

1. **create_task**
   - Purpose: Create a new task
   - Schema:
     ```python
     class CreateTaskSchema(BaseModel):
         title: str = Field(..., description="The main content of the task.")
         priority: int = Field(1, description="Priority level: 1 (High), 2 (Medium), 3 (Low). Default is 1.")
         due_date_text: Optional[str] = Field(None, description="Raw, unparsed text for due date (e.g., 'tomorrow', 'next week').")
     ```

2. **update_task**
   - Purpose: Modify existing task (mark done, change priority)
   - Schema:
     ```python
     class UpdateTaskSchema(BaseModel):
         task_id: str = Field(..., description="The UUID of the task to update.")
         is_completed: Optional[bool] = Field(None, description="Set to True to mark done, False to uncheck.")
         priority: Optional[int] = Field(None, description="New priority level (1-3).")
         title: Optional[str] = Field(None, description="New title if renaming the task.")
     ```

3. **delete_task**
   - Purpose: Permanently remove a task
   - Schema:
     ```python
     class DeleteTaskSchema(BaseModel):
         task_id: str = Field(..., description="The UUID of the task to delete.")
     ```

4. **query_tasks** (Critical - "The Eyes of the Agent")
   - Purpose: Find tasks to answer questions or get IDs for updates
   - Schema:
     ```python
     class QueryTasksSchema(BaseModel):
         search_text: Optional[str] = Field(None, description="Filter tasks by text in the title.")
         is_completed: Optional[bool] = Field(None, description="Filter by status: True (done) or False (pending).")
         priority: Optional[int] = Field(None, description="Filter by specific priority (1-3).")
         limit: int = Field(5, description="Max number of tasks to return. Default is 5.")
     ```

**MCP Server Location**: Integrated into existing FastAPI backend

**Frontend Communication**: REST endpoints (POST /api/chat)
- Primary: REST (HTTP POST) for simplicity & security
- Uses existing secure fetch client and HTTP-Only Cookie mechanism
- Future enhancement (Phase IV): WebSockets for streaming

**Authentication Flow**:
1. Frontend sends POST /api/chat with HTTP-Only Cookie (JWT)
2. FastAPI's get_current_user dependency validates JWT, loads User object
3. User object + db_session injected into Agent execution context
4. All MCP tool calls filtered by authenticated user_id in WHERE clauses
5. Security guarantee: Every query includes `Task.user_id == user_id` filter

### 2. Natural Language Parsing & Intent Recognition

**Intent Recognition**: Handled directly by LLM via system prompts and tool definitions (no separate NLP pipeline)

**Temporal Parsing**: Use specialized Python library (dateparser or chrono)
- LLM extracts raw text: "next Monday"
- MCP tool wrapper calls `dateparser.parse("next Monday")` → precise datetime
- Validated datetime inserted into database

**Parsing Confidence Fallback**: System asks for clarification ("Did you mean X?")
- Keeps user in conversational interface (Phase III goal)
- Maximum of 2 clarifying turns before offering form fallback

**Validation Strategy**: Two-stage validation in MCP Tool layer
1. **Schema Validation (Automatic)**: Pydantic enforces data types, presence, numerical ranges
2. **Business Logic Validation (Explicit)**: Custom checks in tool function (future dates, title length, priority 1-3)

### 3. Conversation Context Management

**Context Passing to LLM**: Full message history (stored in DB) with token limiting
- Token-based sliding window (not message count)
- FIFO principle to prune history sent to LLM

**Pronoun Resolution**: LLM handles via context (no explicit reference tracking)

**Context Window Exceeding 20 Messages**: Token-based sliding window drops oldest messages
- Messages remain in database
- Only pruned from LLM prompt, not deleted

**Session Context Persistence**: Reconstruct context from messages (no session_state JSON field)
- Query last N messages by session_id and created_at
- Build context array from Message records

### 4. Database Schema for Messages & Sessions

**Message Table Schema**:
```sql
CREATE TABLE message (
    id UUID PRIMARY KEY,
    session_id UUID NOT NULL INDEXED,
    user_id UUID NOT NULL FOREIGN KEY INDEXED,
    role VARCHAR NOT NULL,  -- 'user' or 'assistant'
    content TEXT NOT NULL,
    created_at TIMESTAMP NOT NULL INDEXED DEFAULT NOW(),
    metadata JSONB DEFAULT '{}'  -- {tool_calls: [], tool_results: [], token_count: int}
)
```

**metadata Column Purpose**:
- `tool_calls`: List of {function_name, arguments} the agent called
- `tool_results`: Raw JSON output from MCP tool execution
- `token_count`: Total tokens used for that message (cost auditing)

**Session Table Schema**:
```sql
CREATE TABLE session (
    id UUID PRIMARY KEY,
    user_id UUID NOT NULL FOREIGN KEY INDEXED,
    started_at TIMESTAMP NOT NULL DEFAULT NOW() INDEXED,
    ended_at TIMESTAMP NULL,
    title VARCHAR DEFAULT 'New Chat',  -- Auto-generated from first 50 chars of first message
    metadata JSONB DEFAULT '{}'  -- {model_version: str, etc.}
)
```

**Session Lifecycle**:
- **Primary End Trigger**: Timeout (24 hours of inactivity)
- **Secondary**: User clicks "Start New Chat" button
- **Implementation**: Logical state determined at retrieval time (not physical ended_at updates)
- Query: Select sessions where latest Message.created_at < 24 hours ago

**Tool Call Result Storage**: Embed in Message.metadata (not separate table)

**Performance Indexes**:
1. **Primary (Context Retrieval)**: `Message(session_id, created_at)` - Composite ASC
2. **Security/Multi-User**: `Session(user_id, started_at)` - Composite DESC
3. **Foreign Keys**: `Message(user_id)`, `Task(user_id)` - Single indexes
4. **MCP Tool Optimization**: `Task(user_id, is_completed, priority)` - Composite index

### 5. Real-Time Communication Pattern

**Streaming Responses**: Yes, but not for Phase III MVP
- Phase III: Wait for full response (simpler, meets <2s latency goal)
- Phase IV: Implement streaming for better UX

**Communication Protocol**:
- **Primary**: REST (POST /api/chat) for simplicity
- **Future**: SSE for streaming output or WebSockets for bidirectional

**Network Failure Handling**: Frontend Retry (User-Facing) + Backend Persistence (Reliability)
- Messages saved to DB before/after processing
- Frontend shows "Retry" button on failure
- No message queuing for Phase III

**Partial Tool Execution Status**: Yes, show status updates
- Frontend displays: "Creating task..." → "Task created successfully"
- Implement via metadata or status field in response

### 6. Security & Data Privacy

**Cross-User Data Access Prevention**:
- Pass user_id in tool call context (injected by backend)
- **Backend Enforcement**: Every SQL query includes `WHERE user_id = ?`
- Row-level security guarantee in SQLModel queries

**Input Sanitization**:
- **PII Removal**: Strip sensitive patterns before sending to LLM
- **Length Limiting**: Max message length (e.g., 2000 chars)
- **Injection Guardrails**: Escape special characters, validate input format

**Conversation History Encryption**: Yes, encrypt at rest
- Conversations may contain sensitive task details
- Use database-level encryption or application-level encryption for Message.content

**Rate Limiting**:
1. **User-Level**: Sliding Log algorithm in middleware (e.g., 20 requests/minute per user)
2. **Application-Level**: Token Bucket + Exponential Backoff for LLM API calls
3. Purpose: Prevent abuse, control costs, adhere to provider limits

### 7. Error Handling & Graceful Degradation

**Maximum Clarifying Questions**: 2 clarifying turns
- After 2nd question, if still ambiguous, defer or fail gracefully
- Prevents frustrating back-and-forth loops

**Form Fallback Trigger**: Hybrid (Failure Count + Complexity Detection)
- Offer form after N failed parsing attempts OR when error type indicates complexity
- Example: "I'm having trouble understanding. Would you like to use the form instead?"

**LLM API Failure Handling**: Three-Layered Resilience Strategy
1. **Layer 1**: Automated Retry with Exponential Backoff (transient issues)
2. **Layer 2**: Fallback to Simpler/Faster Model (cost/speed guardrail)
3. **Layer 3**: User Notification + Graceful Failure ("AI temporarily unavailable. Use form?")

**Failed Parsing Logging**: Structured Event Logging
- Log all parsing failures with {user_input, error_type, timestamp}
- Use for prompt engineering improvements
- Store in dedicated logging service (not Message table)

### 8. Success Metrics Validation

**Common Phrasing Patterns**: Test corpus required
- **Intent Categories**:
  - create_task: "Add milk", "Remind me to call Mom", "New task: Finish report"
  - query_tasks: "What's on my list?", "Show high-priority items", "Did I finish X?"
  - update_task: "Mark milk as done", "Change priority to high", "I completed X"
  - delete_task: "Remove milk task", "Delete last item", "I don't need to call Mom"
- **Variations**: Syntax (imperative/declarative/question), completeness, ambiguity
- Test corpus essential for development validation

**Production Accuracy Measurement**: Hybrid, layered approach
1. **Layer 1**: Automated Validation (Component Accuracy) - Unit tests on tool calls
2. **Layer 2**: Automated Task Success Rate (End-to-End) - Integration tests on full workflows
3. **Layer 3**: User Feedback (Subjective) - "Was this correct?" buttons in UI

**False Positive Rate**: Target near-zero (<1% FP)
- Creating unintended tasks frustrates users
- Prefer asking clarification over incorrect creation
- Implement confidence scoring in tool call validation

**Analytics Implementation**: Structured Event Logging
- Track: {intent_detected, tool_called, success/failure, user_feedback, timestamp}
- Use for monitoring 95% accuracy goal (SC-001)
- Store in dedicated analytics service or JSONB field

## Outcome

- ✅ Impact: Transformed high-level Phase III spec into implementation-ready documentation with concrete architectural decisions, exact schemas, and validation strategies
- 🧪 Tests: No tests executed (specification clarification session)
- 📁 Files: Referenced specs/003-conversational-ai-mcp/spec.md (will be updated with clarifications)
- 🔁 Next prompts:
  1. Update spec.md with clarified architectural decisions
  2. Run /sp.plan to generate detailed implementation plan
  3. Create ADRs for significant decisions (OpenAI Agents SDK, MCP integration, database schema)
  4. Run /sp.tasks to generate testable implementation tasks
- 🧠 Reflection: This clarification session addressed ALL 8 critical underspecified areas with production-ready decisions. Key highlights:
  - OpenAI Agents SDK with MCP tools integrated into FastAPI backend
  - REST-first communication (WebSockets deferred to Phase IV)
  - Comprehensive database schema with performance indexes
  - Multi-layered security (user_id injection, input sanitization, encryption at rest)
  - Three-tier error handling (retry → fallback → graceful failure)
  - Structured event logging for 95% accuracy validation

  The specification is now ready for planning and implementation phases. No ambiguity remains in core architecture, data models, or success criteria.

## Evaluation notes (flywheel)

- Failure modes observed: Initial spec lacked concrete implementation details for 8 critical architectural areas, which would have led to implementation paralysis or inconsistent decisions across the codebase
- Graders run and results (PASS/FAIL): Manual review - PASS (all 8 areas comprehensively clarified with production-ready decisions)
- Prompt variant (if applicable): user-driven-clarification-v1 (user provided detailed answers to structured clarification questions)
- Next experiment (smallest change to try): Update spec.md to incorporate these clarifications, then validate with /sp.plan to ensure architectural consistency before implementation
