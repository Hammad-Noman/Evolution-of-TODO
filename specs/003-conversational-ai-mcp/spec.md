# Feature Specification: Conversational AI & MCP Agents

**Feature Branch**: `003-conversational-ai-mcp`
**Created**: 2025-12-30
**Updated**: 2025-12-31
**Status**: Implementation Ready
**Input**: User description: "📝 Phase III Specification: Conversational AI & MCP Agents - Evolution to Intelligent Agent (200 Points)"

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Natural Language Task Creation (Priority: P1)

Users want to create, modify, and complete tasks using natural conversation instead of filling out forms. They should be able to express tasks naturally, including context like priority and timing, and have the system understand and execute their intent.

**Why this priority**: This is the core value proposition of Phase III - enabling hands-free, conversational task management. It represents the fundamental shift from form-based to AI-driven interaction that differentiates this phase.

**Independent Test**: Can be fully tested by sending a natural language message like "Remind me to email the report by Friday, make it high priority" and verifying a task is created with correct attributes (title, priority, due date). Delivers immediate value by reducing the friction of task creation.

**Acceptance Scenarios**:

1. **Given** user is authenticated and on the dashboard, **When** user sends message "Add a high priority task 'Buy Milk'", **Then** system creates a task with title "Buy Milk" and priority=1 (High)
2. **Given** user has an active conversation, **When** user sends "Remind me to email the report by Friday, make it high priority", **Then** system creates task with title "Email report", priority=1, and due_date set to the next Friday
3. **Given** user sends ambiguous request "Add a task to call John", **When** system cannot determine priority or timing, **Then** system creates task with default priority (medium) and asks for clarification on timing
4. **Given** user sends "Create 3 tasks: buy groceries, walk dog, and finish report", **When** system processes the request, **Then** system creates 3 separate tasks with appropriate titles

---

### User Story 2 - Contextual Task Queries (Priority: P2)

Users want to ask questions about their tasks and receive natural language summaries. They should be able to query by status, priority, or time period and get intelligent summaries rather than raw data dumps.

**Why this priority**: This delivers the "intelligent assistant" experience by making task data easily accessible through conversation. It's secondary to creation but essential for the conversational experience.

**Independent Test**: Can be tested by creating a set of tasks with various statuses and priorities, then asking "What do I have left to do today?" and verifying the response includes a natural language summary of incomplete tasks with appropriate context.

**Acceptance Scenarios**:

1. **Given** user has 3 incomplete tasks and 2 complete tasks, **When** user asks "What do I have left to do today?", **Then** system responds with natural language summary of the 3 incomplete tasks, prioritized by urgency
2. **Given** user has tasks with mixed priorities, **When** user asks "Show me my high priority tasks", **Then** system filters and presents only priority=1 tasks in conversational format
3. **Given** user has no incomplete tasks, **When** user asks "What's on my list?", **Then** system responds with encouraging message like "You're all caught up! No pending tasks."
4. **Given** user asks "Did I finish the report task?", **When** system finds completed task matching "report", **Then** system confirms "Yes, you completed 'Finish report' on [date]"

---

### User Story 3 - Conversational Task Management (Priority: P2)

Users want to complete or delete tasks using natural language with contextual awareness. The system should understand pronouns and references to previously mentioned tasks within the conversation.

**Why this priority**: This completes the CRUD operations in conversational form and demonstrates context awareness, which is key to a natural AI experience.

**Independent Test**: Can be tested by a two-step conversation: "Add a task 'Sleep'" followed by "Delete it", verifying the system understands "it" refers to the just-created "Sleep" task.

**Acceptance Scenarios**:

1. **Given** user just created task "Buy groceries", **When** user immediately says "Mark it as done", **Then** system marks "Buy groceries" as complete
2. **Given** user asks "What do I have left to do?" and system mentions "Email report", **When** user says "Delete the email task", **Then** system deletes the task mentioned in context
3. **Given** user has task "Call John at 3pm", **When** user says "Change the call to 4pm instead", **Then** system updates the task's time reference
4. **Given** user says "Add a task 'Sleep'" then "Delete it", **When** system processes second request, **Then** system correctly identifies and deletes the "Sleep" task created moments ago

---

### User Story 4 - Persistent Conversation History (Priority: P3)

Users want their conversation history to persist across sessions so they can resume conversations and the AI remembers context from previous interactions.

**Why this priority**: This enhances the conversational experience but is not essential for core functionality. Users can still create and manage tasks without persistent history.

**Independent Test**: Can be tested by starting a conversation, creating a task, logging out, logging back in, and asking "What was I working on?" to verify the system recalls the previous conversation.

**Acceptance Scenarios**:

1. **Given** user had a conversation yesterday about project tasks, **When** user logs in today and asks "Continue where we left off", **Then** system summarizes the previous conversation context
2. **Given** user starts a conversation with multiple messages, **When** user navigates away and returns, **Then** conversation history is preserved and visible
3. **Given** user has multiple conversation sessions, **When** user wants to start fresh, **Then** system allows starting a new session while preserving old ones

---

### Edge Cases

- What happens when user provides ambiguous task descriptions (e.g., "Do the thing")? System should ask clarifying questions.
- How does system handle requests for tasks that don't exist (e.g., "Complete my grocery task" when no such task exists)? System should inform user and offer to show existing tasks.
- What happens when natural language parsing fails completely? System should gracefully fallback and offer form-based input option.
- How does system handle very long conversations (100+ messages)? System should maintain context window by summarizing older messages.
- What happens when user makes impossible requests (e.g., "Create a task for yesterday")? System should explain the limitation and offer alternative.
- How does system handle concurrent modifications (user edits task via form while AI is processing same task)? System should use optimistic locking or last-write-wins with notification.
- What happens when AI service is temporarily unavailable? System should show error message and fallback to traditional form-based interface.
- How does system handle multi-language input if user switches languages mid-conversation? Assume English-only for Phase III (document as future enhancement).

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: System MUST provide a conversational interface accessible from the dashboard for authenticated users
- **FR-002**: System MUST accept natural language input and parse it to identify task management intents (create, read, update, delete, query)
- **FR-003**: System MUST extract task attributes (title, priority, due_date, description) from natural language input
- **FR-004**: System MUST execute task operations by calling appropriate CRUD services based on parsed intent
- **FR-005**: System MUST generate natural language responses that confirm actions or provide requested information
- **FR-006**: System MUST maintain conversation context within a session to understand pronouns and references
- **FR-007**: System MUST store all conversation messages (user and assistant) in the database linked to the authenticated user
- **FR-008**: System MUST support session-based conversations where related messages are grouped together
- **FR-009**: System MUST load recent conversation history (last N messages) to provide context to the AI agent
- **FR-010**: System MUST ensure all task operations respect user authentication and only access tasks belonging to the authenticated user
- **FR-011**: System MUST handle parsing failures gracefully by asking clarifying questions or suggesting form-based input
- **FR-012**: System MUST respond to conversational queries within acceptable latency (target: <2 seconds for simple queries)
- **FR-013**: System MUST provide visual indicators in the UI when the agent is processing (e.g., "Thinking..." state)
- **FR-014**: System MUST support markdown formatting in agent responses for readable task lists and summaries
- **FR-015**: System MUST validate that task operations succeed before confirming to the user
- **FR-016**: System MUST handle multiple task operations in a single request (e.g., "Add 3 tasks: X, Y, Z")
- **FR-017**: System MUST persist conversation history across user sessions
- **FR-018**: System MUST provide a way for users to start a new conversation session
- **FR-019**: System MUST expose task CRUD operations as standardized tools following Model Context Protocol (MCP) specification
- **FR-020**: System MUST integrate with an AI agent framework that can reason about user intent and select appropriate tools

### Key Entities

- **Message**: Represents a single message in a conversation. Attributes include unique identifier, role (user or assistant), text content, timestamp, association with a user, and grouping into conversation sessions. Messages are immutable once created and ordered chronologically within sessions.

- **Session**: Represents a conversation thread grouping related messages. Attributes include unique identifier, association with a user, start timestamp, and optional end timestamp. Sessions provide context boundaries for the AI agent.

- **Task**: Existing entity from Phase II. Now also accessible through conversational interface. Attributes remain unchanged (title, description, priority, completion status, user ownership, timestamps).

- **User**: Existing entity from Phase II. Now has relationship to messages and sessions. Each user can have multiple conversation sessions and messages.

## Technical Architecture *(implementation details)*

### AI Agent Framework

**Framework Selection**: OpenAI Agents SDK

**Rationale**:
- Native integration with OpenAI's function calling capabilities
- Built-in support for tool definitions and execution
- Mature SDK with robust error handling
- Simplifies intent recognition through structured tool definitions

### MCP Tool Architecture

**Tool Structure Strategy**:

1. **Registry Pattern**: Central `tool_registry` dictionary mapping tool names (e.g., `create_task`) to executable Python functions
2. **Schema Definition**: JSON Schema auto-generated via Pydantic models that describe tool parameters to OpenAI API
3. **Context Injection**: Dependency Injection pattern where tool execution wrapper automatically injects `current_user` and `db_session` (AI never provides these)

**MCP Server Location**: Integrated into existing FastAPI backend (not a separate service)

### MCP Tool Specifications

#### 1. create_task
**Purpose**: Create a new task from natural language input

**AI Logic Flow**: "I need to add a task" → Calls `create_task` with extracted attributes

**Schema**:
```python
class CreateTaskSchema(BaseModel):
    title: str = Field(..., description="The main content of the task.")
    priority: int = Field(1, description="Priority level: 1 (High), 2 (Medium), 3 (Low). Default is 1.")
    due_date_text: Optional[str] = Field(None, description="Raw, unparsed text for due date (e.g., 'tomorrow', 'next week', 'in 3 days').")
```

**Implementation Notes**:
- `user_id` is injected by backend, NOT provided by AI
- `due_date_text` is parsed by `dateparser` library in tool wrapper to convert "next Monday" → precise datetime
- Pydantic validation ensures priority is 1-3, title is non-empty
- Business logic validation checks for future dates, reasonable title length

#### 2. query_tasks (Critical - "The Eyes of the Agent")
**Purpose**: Find tasks to answer questions or retrieve task IDs for updates/deletions

**AI Logic Flow**: "What do I have to do?" or "Find the ID for 'Buy Milk'" → Calls `query_tasks`

**Schema**:
```python
class QueryTasksSchema(BaseModel):
    search_text: Optional[str] = Field(None, description="Filter tasks by text in the title.")
    is_completed: Optional[bool] = Field(None, description="Filter by status: True (done) or False (pending).")
    priority: Optional[int] = Field(None, description="Filter by specific priority (1-3).")
    limit: int = Field(5, description="Max number of tasks to return. Default is 5.")
```

**Critical Role**: Without `query_tasks`, the AI is "blind" and cannot perform updates or deletions (needs UUIDs)

**Typical Multi-Step Flow**:
1. User: "Delete the milk task"
2. Agent calls: `query_tasks(search_text="milk")`
3. System returns: `[{id: "123-abc", title: "Buy Milk"}]`
4. Agent calls: `delete_task(task_id="123-abc")`

#### 3. update_task
**Purpose**: Modify existing task (mark complete, change priority, update title)

**AI Logic Flow**: "Mark 'Buy Milk' as done" → First `query_tasks` to find ID, then `update_task`

**Schema**:
```python
class UpdateTaskSchema(BaseModel):
    task_id: str = Field(..., description="The UUID of the task to update.")
    is_completed: Optional[bool] = Field(None, description="Set to True to mark done, False to uncheck.")
    priority: Optional[int] = Field(None, description="New priority level (1-3).")
    title: Optional[str] = Field(None, description="New title if renaming the task.")
```

#### 4. delete_task
**Purpose**: Permanently remove a task

**AI Logic Flow**: "Delete the task about email" → First `query_tasks` to find ID, then `delete_task`

**Schema**:
```python
class DeleteTaskSchema(BaseModel):
    task_id: str = Field(..., description="The UUID of the task to delete.")
```

### Communication Architecture

**Primary Communication Method**: REST API (HTTP POST)

**Endpoint**: `POST /api/chat`

**Request Payload**:
```json
{
  "message": "What tasks do I have today?",
  "session_id": "UUID_of_current_thread"
}
```

**Response Payload**:
```json
{
  "message": "You have 3 tasks today: ...",
  "session_id": "UUID_of_current_thread",
  "metadata": {
    "tool_calls": [...],
    "processing_time_ms": 1234
  }
}
```

**Rationale for REST-first approach**:
- Simplicity & Security: Uses existing secure fetch client and HTTP-Only Cookie authentication mechanism
- Meets latency requirement: Target <2s for simple queries is achievable with REST
- Minimizes risk: No need to introduce complex WebSocket infrastructure during hackathon phase

**Future Enhancement (Phase IV)**: WebSockets for streaming responses (typing effect) if response times exceed 2 seconds

### Authentication Flow

**Security Model**: HTTP-Only Cookie → JWT Validation → User Context Injection → Row-Level Security

**Step-by-Step Flow**:

1. **Frontend Initiates**: User sends message via Chat UI
2. **Secure Transport**: Browser automatically includes HTTP-Only Cookie (JWT) with `POST /api/chat` request
3. **FastAPI Authentication**: `get_current_user` dependency extracts JWT from cookie, validates signature, loads User object from database
4. **Context Injection**: User object + db_session injected into Agent execution context
5. **Tool Execution Security Gate**: Every MCP tool function includes `WHERE user_id = current_user.id` in database queries

**Critical Security Implementation**:
```python
def delete_task(task_id: str, context: dict):
    user_id = context['user'].id

    # The security gate - ensures data isolation
    db_session.query(Task).filter(
        Task.id == task_id,
        Task.user_id == user_id  # <-- CRITICAL: Row-level security
    ).delete()
    db_session.commit()
```

**Result**: Zero-trust architecture where user identity is passed internally by backend dependencies, guaranteeing strict data isolation (SC-007: 0% cross-user data access)

### Natural Language Processing Strategy

**Intent Recognition**: Handled directly by LLM via system prompts and tool definitions (no separate NLP pipeline)

**Rationale**:
- OpenAI's function calling is designed for intent recognition
- System prompt defines agent's role and available tools
- LLM naturally maps user intent to tool calls
- Reduces complexity by avoiding separate NLP service

**Temporal Parsing**: Use `dateparser` library for relative date conversion

**Implementation**:
1. LLM extracts raw text: "next Monday"
2. MCP tool wrapper calls: `dateparser.parse("next Monday", settings={'RELATIVE_BASE': user_timezone_now})`
3. Returns precise datetime: `2025-01-06 09:00:00`
4. Validated datetime inserted into database

**Parsing Failure Handling**: System asks for clarification (max 2 turns)

**Strategy**:
- **Low Confidence**: AI responds with "Did you mean X?" to clarify ambiguity
- **Maximum Clarifications**: 2 turns (prevents frustrating loops)
- **After 2 Failed Attempts**: Offer form-based fallback ("I'm having trouble understanding. Would you like to use the form instead?")

**Validation Strategy**: Two-stage validation in MCP tool layer

1. **Schema Validation (Automatic)**: Pydantic enforces data types, presence, numerical ranges
2. **Business Logic Validation (Explicit)**: Custom checks for domain rules
   - Priority must be 1-3
   - Due dates must be in the future
   - Title length 1-200 characters
   - Task UUID must exist and belong to user

### Conversation Context Management

**Context Storage**: Full message history stored in database

**Context Retrieval**: Token-based sliding window with FIFO pruning

**Implementation**:
1. Query last N messages by `session_id` and `created_at DESC`
2. Calculate total tokens using `tiktoken` library
3. If total exceeds limit (e.g., 4000 tokens), drop oldest messages until under limit
4. Build context array: `[{role: "user", content: "..."}, {role: "assistant", content: "..."}]`
5. Prepend system prompt defining agent role and available tools

**Pronoun Resolution**: LLM handles via context (no explicit reference tracking)

**Example**:
```
User: "Add a task 'Buy Milk'"
Assistant: "I've created the task 'Buy Milk'"
User: "Mark it as done"
Assistant: [Reads full context, understands "it" = "Buy Milk", calls update_task]
```

**Context Window Management**:
- **ASMP-003 Updated**: Context limited by token count (not message count) to ~4000 tokens
- **Pruning Strategy**: Drop oldest messages first (FIFO)
- **Database Retention**: All messages remain in database indefinitely (only pruned from LLM prompt)

### Database Schema

#### Message Table
```sql
CREATE TABLE message (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    session_id UUID NOT NULL,
    user_id UUID NOT NULL REFERENCES "user"(id) ON DELETE CASCADE,
    role VARCHAR(20) NOT NULL CHECK (role IN ('user', 'assistant')),
    content TEXT NOT NULL,
    created_at TIMESTAMP NOT NULL DEFAULT NOW(),
    metadata JSONB DEFAULT '{}'
);

-- Performance indexes
CREATE INDEX idx_message_session_created ON message(session_id, created_at DESC);
CREATE INDEX idx_message_user ON message(user_id);
```

**metadata Column Structure**:
```json
{
  "tool_calls": [
    {"function_name": "create_task", "arguments": {"title": "Buy Milk", "priority": 1}}
  ],
  "tool_results": [
    {"status": "success", "task_id": "123-abc", "message": "Task created successfully"}
  ],
  "token_count": 245
}
```

**Purpose**: Internal tracking for debugging, cost auditing, and transparency (not shown to end-user)

#### Session Table
```sql
CREATE TABLE session (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL REFERENCES "user"(id) ON DELETE CASCADE,
    started_at TIMESTAMP NOT NULL DEFAULT NOW(),
    ended_at TIMESTAMP NULL,
    title VARCHAR(200) DEFAULT 'New Chat',
    metadata JSONB DEFAULT '{}'
);

-- Performance indexes
CREATE INDEX idx_session_user_started ON session(user_id, started_at DESC);
```

**title Field Strategy**:
- **Initialization**: Set to first 50 characters of user's first message
- **Future Enhancement (Phase IV)**: Async LLM call to generate semantic title ("Tasks for Next Week")

**Session Lifecycle**:
- **Primary End Trigger**: Timeout (24 hours of inactivity)
- **Secondary Trigger**: User clicks "Start New Chat" button
- **Implementation**: Logical state determined at retrieval time (not physical `ended_at` updates)
- **Active Session Query**: `SELECT * FROM session WHERE user_id = ? AND (SELECT MAX(created_at) FROM message WHERE session_id = session.id) > NOW() - INTERVAL '24 hours'`

#### Performance Indexes

**Critical Indexes for Phase III**:

1. **Context Retrieval (Most Critical)**:
   - `message(session_id, created_at DESC)` - Composite index
   - Optimizes: Fetch last N messages for context window

2. **Security & Multi-User Isolation**:
   - `session(user_id, started_at DESC)` - Composite index
   - Optimizes: Fetch recent sessions for history sidebar

3. **Foreign Key Performance**:
   - `message(user_id)` - Single index
   - `task(user_id)` - Single index
   - Optimizes: User-specific queries and join efficiency

4. **MCP Tool Optimization**:
   - `task(user_id, is_completed, priority)` - Composite index
   - Optimizes: `query_tasks` tool calls with filters

### Security & Data Privacy

#### Cross-User Data Access Prevention

**Strategy**: Pass `user_id` in tool context + Backend enforcement in SQL queries

**Implementation**:
- Every MCP tool receives `context: dict` parameter with `context['user'].id`
- Every database query includes: `WHERE user_id = context['user'].id`
- SQLModel queries automatically filter by user_id
- Result: Row-level security guarantee (SC-007: 0% cross-user access)

#### Input Sanitization

**PII Removal**: Strip sensitive patterns before sending to LLM
- Credit card numbers (regex pattern)
- Social security numbers
- Email addresses (optional - may be legitimate task content)

**Length Limiting**: Max 2000 characters per message
- Prevents token exhaustion attacks
- Protects against prompt injection via extremely long inputs

**Injection Guardrails**:
- Escape special characters in user input
- Validate message format (JSON structure)
- Use parameterized queries for all database operations

#### Encryption at Rest

**Conversation History Encryption**: Yes, required for Phase III

**Rationale**: Conversations may contain sensitive task details (passwords, personal info, business data)

**Implementation Options**:
1. **Database-Level**: Enable Neon PostgreSQL's transparent data encryption (TDE)
2. **Application-Level**: Encrypt `message.content` before storage using `cryptography` library
   - Key stored in environment variable
   - Decrypt on retrieval before sending to LLM

**Recommended**: Database-level encryption (simpler, no key management complexity)

#### Rate Limiting

**Two-Layer Strategy**:

1. **User-Level Rate Limiter** (Application Middleware):
   - Algorithm: Sliding Log
   - Limit: 20 requests/minute per user
   - Purpose: Prevent abuse, protect infrastructure

2. **Application-Level Rate Limiter** (External API Calls):
   - Algorithm: Token Bucket + Exponential Backoff
   - Limit: Adhere to OpenAI API rate limits (e.g., 3500 requests/minute)
   - Purpose: Prevent service outages, control costs

**Implementation**:
```python
from slowapi import Limiter
from slowapi.util import get_remote_address

limiter = Limiter(key_func=get_remote_address)

@app.post("/api/chat")
@limiter.limit("20/minute")
async def chat_endpoint(message: str, current_user: User = Depends(get_current_user)):
    # ...
```

### Error Handling & Graceful Degradation

#### Maximum Clarifying Questions
**Limit**: 2 clarifying turns maximum

**Implementation**:
- Track clarification count in session metadata
- After 2nd clarification attempt, if still ambiguous: defer or fail gracefully
- Response: "I'm having difficulty understanding your request. Let's try a different approach. Would you like to use the task form instead?"

#### Form Fallback Trigger
**Strategy**: Hybrid (Failure Count + Complexity Detection)

**Triggers**:
1. **After N Failed Parsing Attempts**: 2 consecutive failures
2. **Complexity Detection**: LLM confidence score below threshold (if available)
3. **Error Type**: Ambiguity that cannot be resolved through clarification

**User Experience**:
```
Assistant: "I'm having trouble understanding. Would you like to use the form instead?"
[Show "Use Form" button]
```

#### LLM API Failure Handling
**Three-Layered Resilience Strategy**:

**Layer 1: Automated Retry with Exponential Backoff**
- Transient network errors (timeouts, 5xx responses)
- Retry sequence: 1s, 2s, 4s (max 3 attempts)
- Implementation: `tenacity` library with exponential backoff

**Layer 2: Fallback to Simpler/Faster Model**
- If primary model (GPT-4) fails repeatedly
- Fallback to faster model (GPT-3.5-turbo)
- Maintains service availability at reduced capability

**Layer 3: User Notification + Graceful Failure**
- If all retry/fallback attempts fail
- Show user-friendly message: "AI temporarily unavailable. Please try again or use the task form."
- Log incident for monitoring

**Implementation**:
```python
from tenacity import retry, stop_after_attempt, wait_exponential

@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=4))
async def call_openai_agent(messages: list):
    try:
        return await openai_agent.run(messages)
    except OpenAIError as e:
        if e.status_code >= 500:  # Server error - retry
            raise
        else:  # Client error - don't retry
            return fallback_response(e)
```

#### Failed Parsing Logging
**Strategy**: Structured Event Logging

**Log Structure**:
```json
{
  "event": "parsing_failure",
  "user_id": "uuid",
  "session_id": "uuid",
  "user_input": "original message",
  "error_type": "ambiguous_intent|missing_parameters|invalid_format",
  "confidence_score": 0.45,
  "timestamp": "2025-12-31T12:34:56Z"
}
```

**Storage**: Dedicated logging service (not Message table) or structured log files

**Purpose**:
- Identify common failure patterns
- Improve system prompts and tool definitions
- Track progress toward 95% accuracy goal (SC-001)

### Success Metrics Validation

#### Common Phrasing Patterns Test Corpus

**Test Corpus Required**: Yes, essential for development and validation

**Intent Categories with Sample Patterns**:

1. **create_task**:
   - Imperative: "Add milk to my list", "Create a task to call Mom"
   - Declarative: "I need to buy groceries", "Remember to finish the report"
   - Question: "Can you add 'walk dog' to my tasks?"
   - With attributes: "Add high priority task 'Email boss by Friday'"

2. **query_tasks**:
   - General: "What's on my to-do list?", "Show me my tasks"
   - Filtered: "Show high-priority items", "What did I complete today?"
   - Specific: "Did I finish the report?", "Is 'Buy Milk' on my list?"

3. **update_task**:
   - Completion: "Mark milk as done", "I completed the project"
   - Priority: "Change report priority to high", "Make this urgent"
   - Context-based: "Mark it as done" (requires pronoun resolution)

4. **delete_task**:
   - Direct: "Remove the milk task", "Delete 'Call John'"
   - Context-based: "Delete that last item", "I don't need that anymore"

**Corpus Dimensions**:
- Syntax variation: Imperative, declarative, question form
- Completeness: Full arguments vs. partial arguments requiring defaults
- Ambiguity: Clear vs. requiring clarification

**Usage**: Primary method for testing Agent reliability during development

#### Production Accuracy Measurement

**Hybrid, Layered Approach**:

**Layer 1: Automated Validation (Component Accuracy)**
- Unit tests on individual tool calls
- Verify tool schemas match expected formats
- Test Pydantic validation rules
- Measure: Tool call success rate

**Layer 2: Automated Task Success Rate (End-to-End Logic)**
- Integration tests on full conversational workflows
- Test: "Add milk" → verify task created with correct attributes
- Test: "Show my tasks" → verify correct filtering and formatting
- Measure: Workflow completion rate

**Layer 3: User Feedback (Subjective Accuracy & UX)**
- In-app feedback buttons: "Was this correct?" [Yes/No]
- Optional feedback text: "What went wrong?"
- Post-task survey: "Rate the AI assistant's helpfulness (1-5)"
- Measure: User satisfaction score

**Implementation**:
- Structured event logging for all three layers
- Track: `{intent_detected, tool_called, success/failure, user_feedback, timestamp}`
- Dashboard displaying accuracy metrics vs. SC-001 goal (95%)

#### False Positive Rate Target

**Target**: Near-zero false positive rate (<1%)

**Definition**: Creating unintended tasks or performing incorrect operations

**Rationale**: False positives frustrate users more than false negatives
- False Positive: AI creates task user didn't want → requires manual deletion, erodes trust
- False Negative: AI asks for clarification → minor inconvenience, maintains trust

**Strategy**: Prefer asking clarification over incorrect action
- Implement confidence thresholds in tool call validation
- If LLM confidence < 0.8, ask for confirmation before executing destructive operations (delete, update)
- Log all operations for audit trail

#### Analytics Implementation

**Structured Event Logging for All Conversational Interactions**:

**Event Types**:
1. **message_received**: User input captured
2. **intent_detected**: LLM's interpretation of user intent
3. **tool_called**: Which MCP tool was invoked with what parameters
4. **tool_result**: Success/failure + result data
5. **user_feedback**: Explicit user feedback on AI response
6. **parsing_failure**: Failed to understand user input

**Storage**:
- Option 1: Dedicated analytics service (e.g., Mixpanel, Amplitude)
- Option 2: Database table `analytics_event` with JSONB column
- Option 3: Structured log files parsed by log aggregation service

**Monitoring Dashboard**:
- Real-time accuracy metrics (SC-001: 95% goal)
- Error rate trends
- Most common failure patterns
- User satisfaction scores

**Purpose**: Track progress toward success criteria and identify improvement opportunities

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Users can successfully create a task using natural language with correct attributes extracted 95% of the time for common phrasing patterns
- **SC-002**: Simple conversational queries (no tool calls) receive responses within 2 seconds
- **SC-003**: Complex queries requiring tool calls (task creation/modification) complete within 5 seconds
- **SC-004**: Users can successfully complete a full task management workflow (create → query → complete) entirely through conversation without using forms
- **SC-005**: System correctly identifies and executes task operations (create, update, delete, query) from natural language with 90% accuracy
- **SC-006**: System maintains conversation context correctly, understanding references to previously mentioned tasks in at least 85% of cases
- **SC-007**: All task operations respect user authentication boundaries (0% cross-user data access)
- **SC-008**: Conversation history persists across sessions with 100% reliability
- **SC-009**: System handles parsing failures gracefully, asking for clarification instead of failing silently in 100% of ambiguous cases
- **SC-010**: Users report improved task management efficiency compared to form-based interface (measured through user feedback or time-to-task-completion metrics)

## Assumptions

- **ASMP-001**: Users are already authenticated through Phase II authentication system (no additional auth required for chat)
- **ASMP-002**: English is the primary language for natural language processing in Phase III
- **ASMP-003**: Conversation context window is limited to last 20 messages to balance context awareness with performance
- **ASMP-004**: Users have modern browsers that support WebSocket or SSE for real-time messaging (streaming responses are optional)
- **ASMP-005**: AI agent service has access to OpenAI API or compatible LLM service for natural language understanding
- **ASMP-006**: Task due dates mentioned in natural language (e.g., "Friday") are interpreted relative to current date in user's timezone
- **ASMP-007**: Priority levels mentioned as "high", "medium", "low" map to numeric values 1, 2, 3 respectively
- **ASMP-008**: Phase II CRUD services are available and functional to be wrapped as MCP tools
- **ASMP-009**: Database schema can be extended with new Message and Session tables without disrupting existing Task and User tables
- **ASMP-010**: Chat interface is accessible from dashboard but doesn't need to be available on login/register pages

## Dependencies

- **DEP-001**: Phase II full-stack application must be fully functional (authentication, task CRUD operations, database)
- **DEP-002**: OpenAI API access or compatible LLM service for AI agent capabilities
- **DEP-003**: MCP Server implementation compatible with OpenAI Agents SDK
- **DEP-004**: Database migration capability to add Message and Session tables to existing Neon PostgreSQL database
- **DEP-005**: Frontend framework (Next.js) must support real-time or near-real-time messaging patterns

## Out of Scope

- **OOS-001**: Multi-language support (English only for Phase III)
- **OOS-002**: Voice input/output (text-only conversation)
- **OOS-003**: Advanced NLP features like sentiment analysis or emotion detection
- **OOS-004**: Conversation export or sharing between users
- **OOS-005**: Integration with external calendars or scheduling systems
- **OOS-006**: Proactive task suggestions or reminders initiated by AI without user prompt
- **OOS-007**: Complex multi-turn task creation workflows (e.g., AI asking 5 follow-up questions to refine a task)
- **OOS-008**: Custom AI personality or conversation style preferences
- **OOS-009**: Integration with third-party task management systems
- **OOS-010**: Advanced conversation analytics or insights dashboard
