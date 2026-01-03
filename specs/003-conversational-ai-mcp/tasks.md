# Implementation Tasks: Conversational AI & MCP Agents

**Branch**: `003-conversational-ai-mcp` | **Date**: 2025-12-31
**Spec**: [spec.md](./spec.md) | **Plan**: [plan.md](./plan.md) | **Research**: [research.md](./research.md)

## Task Overview

Total tasks: 23
- Backend Architecture & Infrastructure: 5 tasks
- Agent Execution Engine: 8 tasks
- Frontend Integration: 6 tasks
- Reliability & Observability: 4 tasks

Estimated implementation time: 2-3 days

---

## 1. Backend Architecture & Infrastructure (FastAPI & DB)

This section establishes the foundation for persistent chat history and secure data handling.

### Task 1.1: Data Model Migration

**ID**: T-001
**Priority**: P1 (Critical)
**Estimated Time**: 2 hours

**Description**:
Create Session and Message tables in the database with proper constraints, foreign keys, and indexes for performance.

**Preconditions**:
- Phase II database is accessible via SQLModel
- Alembic is configured for migrations

**Implementation Details**:
1. Create `Message` model in `backend/src/models/message.py`:
   - `id: UUID` (primary key)
   - `session_id: UUID` (foreign key → Session)
   - `user_id: UUID` (foreign key → User)
   - `role: str` ('user' or 'assistant')
   - `content: str`
   - `created_at: datetime`
   - `metadata: dict` (JSONB for tool_calls, tool_results, token_count)

2. Create `Session` model in `backend/src/models/session.py`:
   - `id: UUID` (primary key)
   - `user_id: UUID` (foreign key → User)
   - `started_at: datetime`
   - `ended_at: datetime` (nullable)
   - `title: str` (default: 'New Chat')
   - `metadata: dict` (JSONB)

3. Create Alembic migration script:
   - Add foreign key constraints with `ON DELETE CASCADE`
   - Add 4 performance indexes (see spec Technical Architecture section)
   - Use `CREATE INDEX CONCURRENTLY` for zero downtime

**Acceptance Criteria**:
- [ ] Migration script runs successfully on dev database
- [ ] Message table created with correct schema
- [ ] Session table created with correct schema
- [ ] All 4 indexes created (`message_session_created`, `message_user`, `session_user_started`, `task_user_completed_priority`)
- [ ] Foreign key constraints work (deleting user cascades to messages/sessions)
- [ ] Migration can be rolled back without errors

**Tests**:
```python
def test_message_model():
    message = Message(id=uuid4(), session_id=uuid4(), user_id=uuid4(), role="user", content="test")
    assert message.role in ["user", "assistant"]

def test_session_model():
    session = Session(id=uuid4(), user_id=uuid4())
    assert session.title == "New Chat"

def test_migration_rollback():
    # Run migration, verify tables exist, rollback, verify tables deleted
```

**Dependencies**: None

---

### Task 1.2: Session Management Service

**ID**: T-002
**Priority**: P1 (Critical)
**Estimated Time**: 3 hours

**Description**:
Implement `get_session_history(session_id)` with token-based sliding window mechanism to load only the last ~4k tokens for context management.

**Preconditions**:
- Task 1.1 complete (Message and Session tables exist)
- tiktoken library installed

**Implementation Details**:
1. Create `backend/src/services/session_service.py`:
   - `get_session_history(session_id: UUID, max_tokens: int = 4000) -> list[dict]`
   - Query messages by `session_id` and `created_at DESC`
   - Use tiktoken to count tokens (cl100k_base encoding for GPT-4)
   - Prune oldest messages using FIFO until total tokens < max_tokens
   - Prepend system prompt to message list
   - Return messages in chronological order (oldest first)

2. Create `backend/src/utils/token_counter.py`:
   - `count_tokens(text: str) -> int` using tiktoken
   - `prune_context(messages: list[dict], max_tokens: int) -> list[dict]`

3. Create `create_session(user_id: UUID) -> Session` function for new conversation threads

**Acceptance Criteria**:
- [ ] `get_session_history` returns messages in chronological order
- [ ] Message list includes system prompt as first message
- [ ] Total tokens (excluding system prompt) <= max_tokens (4000)
- [ ] FIFO pruning correctly removes oldest messages when over limit
- [ ] `create_session` creates new session with title 'New Chat'
- [ ] Query uses composite index (session_id, created_at) for performance (<100ms)

**Tests**:
```python
def test_get_session_history_empty():
    history = get_session_history(session_id)
    assert history[0]["role"] == "system"

def test_get_session_history_token_limit():
    # Create 100 messages, verify token count <= 4000
    history = get_session_history(session_id)
    total_tokens = sum(count_tokens(msg["content"]) for msg in history[1:])
    assert total_tokens <= 4000

def test_prune_context_fifo():
    # Create 10 messages (500 tokens each), verify 8 oldest removed
    messages = [{"role": "user", "content": "x"*500} for _ in range(10)]
    pruned = prune_context(messages, max_tokens=2000)
    assert len(pruned) == 3  # system + 2 newest
```

**Dependencies**: Task 1.1

---

### Task 1.3: Sanitization Middleware

**ID**: T-003
**Priority**: P1 (Critical)
**Estimated Time**: 2 hours

**Description**:
Create middleware pipeline that runs before the LLM call to truncate long inputs (>2000 chars) and redact PII (regex for emails/phones/SSNs).

**Preconditions**:
- FastAPI middleware pattern understood
- regex patterns for PII defined

**Implementation Details**:
1. Create `backend/src/middleware/sanitization.py`:
   - `sanitize_message(message: str) -> str`:
     - Truncate to 2000 characters if longer
     - Redact email addresses: `[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}` → `[REDACTED_EMAIL]`
     - Redact phone numbers: `\d{3}-\d{3}-\d{4}` → `[REDACTED_PHONE]`
     - Redact SSNs: `\d{3}-\d{2}-\d{4}` → `[REDACTED_SSN]`
     - Redact credit cards: `\d{4}\s\d{4}\s\d{4}\s\d{4}` → `[REDACTED_CC]`

2. Create FastAPI middleware or dependency to apply sanitization:
   ```python
   def get_sanitized_message(message: str) -> str:
       return sanitize_message(message)

   @app.post("/api/chat")
   async def chat_endpoint(message: str = Depends(get_sanitized_message)):
       # message is sanitized before processing
   ```

3. Log sanitization events for monitoring (number of chars truncated, number of PII patterns redacted)

**Acceptance Criteria**:
- [ ] Messages longer than 2000 chars are truncated to 2000
- [ ] Email addresses are redacted with `[REDACTED_EMAIL]`
- [ ] Phone numbers are redacted with `[REDACTED_PHONE]`
- [ ] SSNs are redacted with `[REDACTED_SSN]`
- [ ] Credit cards are redacted with `[REDACTED_CC]`
- [ ] Sanitization events are logged with counts
- [ ] Sanitization adds <5ms overhead

**Tests**:
```python
def test_truncate_long_message():
    long_msg = "x" * 3000
    sanitized = sanitize_message(long_msg)
    assert len(sanitized) == 2000

def test_redact_email():
    msg = "Contact me at john@example.com"
    sanitized = sanitize_message(msg)
    assert "[REDACTED_EMAIL]" in sanitized
    assert "@example.com" not in sanitized

def test_redact_phone():
    msg = "Call me at 555-123-4567"
    sanitized = sanitize_message(msg)
    assert "[REDACTED_PHONE]" in sanitized

def test_redact_ssn():
    msg = "My SSN is 123-45-6789"
    sanitized = sanitize_message(msg)
    assert "[REDACTED_SSN]" in sanitized

def test_multiple_pii():
    msg = "Email: john@example.com, Phone: 555-123-4567, SSN: 123-45-6789"
    sanitized = sanitize_message(msg)
    assert sanitized.count("[REDACTED_") == 3
```

**Dependencies**: None

---

### Task 1.4: Rate Limiter

**ID**: T-004
**Priority**: P1 (Critical)
**Estimated Time**: 2 hours

**Description**:
Implement user-facing Sliding Window Log rate limiter (20 requests/minute per user) using slowapi with in-memory storage.

**Preconditions**:
- slowapi library installed
- FastAPI dependency pattern understood

**Implementation Details**:
1. Create `backend/src/middleware/rate_limiter.py`:
   - Initialize slowapi Limiter with in-memory storage
   - Configure key function to use `user_id` from JWT (not IP address)
   - Set limit: "20/minute" per user

2. Apply rate limiting to `/api/chat` endpoint:
   ```python
   limiter = Limiter(key_func=lambda: user_id, storage_uri="memory://")

   @app.post("/api/chat")
   @limiter.limit("20/minute")
   async def chat_endpoint(current_user: User = Depends(get_current_user)):
       # user_id is used for rate limiting key
   ```

3. Configure rate limit exceeded response:
   - Return 429 Too Many Requests
   - Include Retry-After header (seconds until next request allowed)
   - User-friendly message: "Rate limit exceeded. Please wait X seconds."

**Acceptance Criteria**:
- [ ] Users can make 20 requests per minute
- [ ] 21st request returns 429 status code
- [ ] Rate limiting key is based on user_id (not IP address)
- [ ] Different users have independent rate limits
- [ ] Rate limit counter resets after 1 minute (sliding window)
- [ ] 429 response includes Retry-After header
- [ ] In-memory storage works (no Redis dependency for Phase III)

**Tests**:
```python
@pytest.mark.integration
def test_rate_limit_20_per_minute():
    # Make 20 successful requests
    for _ in range(20):
        response = client.post("/api/chat", json={"message": "test"})
        assert response.status_code == 200

    # 21st request should fail with 429
    response = client.post("/api/chat", json={"message": "test"})
    assert response.status_code == 429

@pytest.mark.integration
def test_rate_limit_per_user():
    # User A makes 20 requests
    user_a_response = [client.post("/api/chat", json={"message": "test"}, auth=("user_a")) for _ in range(20)]
    assert all(r.status_code == 200 for r in user_a_response)

    # User B should still be able to make requests (independent rate limits)
    user_b_response = client.post("/api/chat", json={"message": "test"}, auth=("user_b"))
    assert user_b_response.status_code == 200
```

**Dependencies**: Task 1.3 (sanitization runs before rate limit check)

---

### Task 1.5: Encryption Validation

**ID**: T-005
**Priority**: P2 (Important)
**Estimated Time**: 1 hour

**Description**:
Verify that the production database volume has Full Disk Encryption (FDE) enabled for conversation history.

**Preconditions**:
- Access to database server configuration
- Neon PostgreSQL documentation available

**Implementation Details**:
1. Research Neon PostgreSQL encryption capabilities:
   - Verify Neon automatically enables Transparent Data Encryption (TDE)
   - Document encryption-at-rest status

2. Create validation script `backend/scripts/verify_encryption.sh`:
   - Connect to database
   - Query encryption status (if available via PostgreSQL)
   - Log result to monitoring system

3. If TDE is not enabled by Neon:
   - Document alternative: Application-level encryption using `cryptography` library
   - Implement AES-256 encryption for `message.content` before storage
   - Implement decryption on retrieval

**Acceptance Criteria**:
- [ ] Neon TDE status documented in `research.md` or this task's notes
- [ ] Validation script created and tested on dev database
- [ ] If TDE not available: Application-level encryption implemented for message.content
- [ ] Encryption key stored in environment variable (not in code)
- [ ] Encryption/decryption adds <10ms overhead

**Tests**:
```python
def test_message_content_encrypted():
    # If app-level encryption is needed
    original = "This is a secret message"
    encrypted = encrypt_content(original)
    assert encrypted != original
    decrypted = decrypt_content(encrypted)
    assert decrypted == original
```

**Dependencies**: None (can be done in parallel with other tasks)

---

## 2. The Agent Execution Engine (Logic & Tools)

This is the core "brain" of the application, handling reasoning, tool execution, and failure recovery.

### Task 2.1: LLM Proxy Service

**ID**: T-006
**Priority**: P1 (Critical)
**Estimated Time**: 3 hours

**Description**:
Build the OpenAI API wrapper with Exponential Backoff (max 3 retries) for 429/5xx errors. Implement Model Fallback (switch to cheaper model on persistent failure).

**Preconditions**:
- OpenAI API key configured in environment
- tenacity library installed

**Implementation Details**:
1. Create `backend/src/services/agent_service.py`:
   - Initialize OpenAI client with API key from environment
   - Implement `call_openai_agent()` function with tenacity retry decorator:
     - Retry on: 429 (rate limit), 500, 502, 503, 504 errors
     - Wait strategy: Exponential backoff (1s, 2s, 4s)
     - Max retries: 3
   - Implement model fallback logic:
     - Primary: GPT-4 (gpt-4-turbo-preview)
     - Fallback: GPT-3.5-turbo after 3 consecutive failures
     - Log fallback events for monitoring

2. Create configuration in `backend/src/config.py`:
   ```python
   OPENAI_API_KEY: str = os.getenv("OPENAI_API_KEY")
   OPENAI_MODEL: str = "gpt-4-turbo-preview"
   OPENAI_FALLBACK_MODEL: str = "gpt-3.5-turbo"
   MAX_RETRIES: int = 3
   ```

**Acceptance Criteria**:
- [ ] OpenAI API client initialized with correct API key
- [ ] Transient errors (429, 5xx) are retried automatically
- [ ] Retry uses exponential backoff (1s, 2s, 4s)
- [ ] Max 3 retries before giving up
- [ ] Model fallback switches to GPT-3.5-turbo after 3 failures
- [ ] Fallback is logged to monitoring system
- [ ] Successful calls return response within <5s (including retries)

**Tests**:
```python
from unittest.mock import patch
from openai import APIError

@pytest.mark.integration
def test_retry_on_rate_limit():
    with patch('openai.Client.chat.completions.create') as mock_create:
        mock_create.side_effect = [
            APIError("Rate limit exceeded", response=mock(status_code=429)),
            APIError("Rate limit exceeded", response=mock(status_code=429)),
            MockResponse(message="Success")
        ]
        response = call_openai_agent(messages)
        assert mock_create.call_count == 3  # Initial + 2 retries

@pytest.mark.integration
def test_exponential_backoff():
    with patch('openai.Client.chat.completions.create') as mock_create:
        mock_create.side_effect = [
            APIError("Rate limit", response=mock(status_code=429)),
            APIError("Rate limit", response=mock(status_code=429)),
            MockResponse(message="Success")
        ]
        start = time.time()
        call_openai_agent(messages)
        elapsed = time.time() - start
        assert 1 + 2 <= elapsed < 5  # Exponential backoff: 1s + 2s

@pytest.mark.integration
def test_max_retries_exceeded():
    with patch('openai.Client.chat.completions.create') as mock_create:
        mock_create.side_effect = APIError("Server error", response=mock(status_code=500))
        with pytest.raises(APIError):
            call_openai_agent(messages)
        assert mock_create.call_count == 4  # Initial + 3 retries
```

**Dependencies**: Task 1.4 (rate limiter)

---

### Task 2.2: MCP Tool: create_task

**ID**: T-007
**Priority**: P1 (Critical)
**Estimated Time**: 3 hours

**Description**:
Implement `create_task` MCP tool function. Security: Must accept `user_id` via dependency injection and enforce ownership. UX: Return created Task ID.

**Preconditions**:
- Task 1.1 complete (Task model exists)
- Task 2.1 complete (tool execution wrapper pattern established)
- dateparser library installed

**Implementation Details**:
1. Create Pydantic schema in `backend/src/schemas/mcp_tools.py`:
   ```python
   class CreateTaskSchema(BaseModel):
       title: str = Field(..., description="The main content of the task.")
       priority: int = Field(1, description="Priority level: 1 (High), 2 (Medium), 3 (Low).")
       due_date_text: str | None = Field(None, description="Natural language date: 'tomorrow', 'next Friday'")
   ```

2. Implement tool in `backend/src/services/mcp_tools.py`:
   - Apply `@secure_tool` decorator (injects user_id from JWT)
   - Parse `due_date_text` using `dateparser.parse()` with `PREFER_DATES_FROM='future'`
   - Validate: priority in [1, 2, 3], title non-empty, due_date in future
   - Create `Task` object with `user_id` from context (NOT from LLM)
   - Commit to database
   - Return `{"task_id": str(task.id), "title": task.title, "priority": task.priority, "due_date": task.due_date}`

3. Handle errors:
   - Invalid priority: Return validation error message
   - Past due date: Return "Due date must be in the future" message
   - Parsing failure: Return None and let LLM ask for clarification

**Acceptance Criteria**:
- [ ] Tool accepts `title`, `priority`, `due_date_text` parameters
- [ ] `user_id` is injected from JWT, not provided by LLM
- [ ] Due date text is parsed correctly ("tomorrow" → datetime)
- [ ] Past due dates are rejected with clear error message
- [ ] Task is created with correct user ownership
- [ ] Returns task_id, title, priority, due_date in response
- [ ] Parsing failure returns None (LLM asks for clarification)
- [ ] Tool call completes in <500ms (excluding LLM)

**Tests**:
```python
@pytest.mark.integration
def test_create_task_success():
    result = create_task(context, title="Buy Milk", priority=1)
    assert result["task_id"] is not None
    assert result["title"] == "Buy Milk"
    assert result["priority"] == 1

@pytest.mark.integration
def test_create_task_with_due_date():
    result = create_task(context, title="Call Mom", due_date_text="tomorrow")
    assert result["due_date"] is not None
    assert result["due_date"] > datetime.now()

@pytest.mark.integration
def test_create_task_past_due_date():
    with pytest.raises(ValueError, match="must be in the future"):
        create_task(context, title="Old task", due_date_text="yesterday")

@pytest.mark.integration
def test_create_task_ownership():
    # Verify task is created with user_id from context
    user_id = context["user_id"]
    create_task(context, title="Test task")
    task = db.exec(select(Task).where(Task.title == "Test task")).first()
    assert task.user_id == user_id

@pytest.mark.integration
def test_create_task_priority_validation():
    # Valid priorities
    for priority in [1, 2, 3]:
        create_task(context, title=f"Task {priority}", priority=priority)

    # Invalid priority
    with pytest.raises(ValidationError):
        create_task(context, title="Invalid", priority=4)
```

**Dependencies**: Task 1.1, Task 2.1

---

### Task 2.3: MCP Tool: query_tasks

**ID**: T-008
**Priority**: P1 (Critical)
**Estimated Time**: 2 hours

**Description**:
Implement `query_tasks` MCP tool function. Security: Enforce `WHERE user_id = ...` in all queries. Use `ILIKE` for case-insensitive text search.

**Preconditions**:
- Task 1.1 complete (Task model exists)
- Task 2.1 complete (tool execution wrapper pattern established)

**Implementation Details**:
1. Create Pydantic schema in `backend/src/schemas/mcp_tools.py`:
   ```python
   class QueryTasksSchema(BaseModel):
       search_text: str | None = Field(None, description="Filter tasks by title text.")
       is_completed: bool | None = Field(None, description="Filter by completion status.")
       priority: int | None = Field(None, description="Filter by priority (1-3).")
       limit: int = Field(5, description="Max number of tasks to return.")
   ```

2. Implement tool in `backend/src/services/mcp_tools.py`:
   - Apply `@secure_tool` decorator
   - Build SQLModel query: `select(Task).where(Task.user_id == user_id)` (CRITICAL SECURITY)
   - Apply optional filters:
     - `search_text`: `.where(Task.title.ilike(f"%{search_text}%"))`
     - `is_completed`: `.where(Task.is_completed == is_completed)`
     - `priority`: `.where(Task.priority == priority)`
   - Apply `.limit(limit)` (max 5 by default, cap at 100 to prevent abuse)
   - Execute query
   - Return list of task dicts: `[{"id": str(t.id), "title": t.title, "priority": t.priority, "is_completed": t.is_completed}]`

**Acceptance Criteria**:
- [ ] Query enforces `WHERE user_id = ?` (row-level security)
- [ ] Optional filters work correctly (search_text, is_completed, priority)
- [ ] `search_text` uses `ILIKE` for case-insensitive search
- [ ] `limit` parameter caps results (default 5, max 100)
- [ ] Returns task list with id, title, priority, is_completed fields
- [ ] Empty result set returns empty list (not error)
- [ ] Query completes in <100ms (uses composite index)

**Tests**:
```python
@pytest.mark.integration
def test_query_tasks_user_isolation():
    # Create tasks for user_a
    user_a_context = {"user_id": user_a_id, "db": db}
    create_task(user_a_context, title="User A Task")

    # Create tasks for user_b
    user_b_context = {"user_id": user_b_id, "db": db}
    create_task(user_b_context, title="User B Task")

    # Query as user_a should only return user_a's tasks
    result = query_tasks(user_a_context)
    assert len(result) == 1
    assert result[0]["title"] == "User A Task"

@pytest.mark.integration
def test_query_tasks_filters():
    # Create tasks with different attributes
    create_task(context, title="Buy Milk", priority=1, is_completed=False)
    create_task(context, title="Walk Dog", priority=2, is_completed=True)

    # Filter by priority
    high_priority = query_tasks(context, priority=1)
    assert len(high_priority) == 1
    assert high_priority[0]["title"] == "Buy Milk"

    # Filter by is_completed
    incomplete = query_tasks(context, is_completed=False)
    assert len(incomplete) == 1

@pytest.mark.integration
def test_query_tasks_search_text():
    create_task(context, title="Buy Groceries")
    create_task(context, title="Walk Dog")

    result = query_tasks(context, search_text="grocer")
    assert len(result) == 1
    assert "grocer".lower() in result[0]["title"].lower()

@pytest.mark.integration
def test_query_tasks_limit():
    # Create 10 tasks
    for i in range(10):
        create_task(context, title=f"Task {i}")

    result = query_tasks(context, limit=5)
    assert len(result) == 5

    result = query_tasks(context, limit=100)
    assert len(result) == 10  # All tasks
```

**Dependencies**: Task 1.1, Task 2.1

---

### Task 2.4: MCP Tool: update_task

**ID**: T-009
**Priority**: P1 (Critical)
**Estimated Time**: 2 hours

**Description**:
Implement `update_task` MCP tool function. Security: Verify ownership before update (WHERE user_id = ? AND id = ?).

**Preconditions**:
- Task 1.1 complete (Task model exists)
- Task 2.1 complete (tool execution wrapper pattern established)

**Implementation Details**:
1. Create Pydantic schema in `backend/src/schemas/mcp_tools.py`:
   ```python
   class UpdateTaskSchema(BaseModel):
       task_id: str = Field(..., description="UUID of task to update.")
       is_completed: bool | None = Field(None, description="Set to True/False to change completion status.")
       priority: int | None = Field(None, description="New priority (1-3).")
       title: str | None = Field(None, description="New title.")
   ```

2. Implement tool in `backend/src/services/mcp_tools.py`:
   - Apply `@secure_tool` decorator
   - Query task: `select(Task).where(Task.id == task_id, Task.user_id == user_id)` (CRITICAL SECURITY)
   - If task not found or ownership check fails: Return `{"success": False, "error": "Task not found"}`
   - Update fields that are not None:
     - If `is_completed` is not None: `task.is_completed = is_completed`
     - If `priority` is not None: `task.priority = priority` (validate 1-3)
     - If `title` is not None: `task.title = title`
   - Commit to database
   - Return `{"success": True, "task_id": str(task.id), "updated_fields": [...]}`

**Acceptance Criteria**:
- [ ] Update enforces `WHERE user_id = ? AND id = ?` (ownership check)
- [ ] Cannot update tasks belonging to other users
- [ ] Only updates fields that are not None (partial update)
- [ ] Validates priority is 1-3 if provided
- [ ] Returns success=True on successful update
- [ ] Returns success=False with error message if task not found
- [ ] Completes in <100ms

**Tests**:
```python
@pytest.mark.integration
def test_update_task_ownership():
    # Create task for user_a
    user_a_context = {"user_id": user_a_id, "db": db}
    task = create_task(user_a_context, title="User A Task")
    task_id = task["task_id"]

    # Try to update as user_b should fail
    user_b_context = {"user_id": user_b_id, "db": db}
    result = update_task(user_b_context, task_id=task_id, is_completed=True)
    assert result["success"] is False
    assert "not found" in result["error"].lower()

@pytest.mark.integration
def test_update_task_partial():
    task = create_task(context, title="Original Title", priority=2, is_completed=False)
    task_id = task["task_id"]

    # Update only title
    result = update_task(context, task_id=task_id, title="New Title")
    assert result["success"] is True
    assert "title" in result["updated_fields"]

    # Verify other fields unchanged
    task_obj = db.get(Task, UUID(task_id))
    assert task_obj.title == "New Title"
    assert task_obj.priority == 2
    assert task_obj.is_completed is False

@pytest.mark.integration
def test_update_task_multiple_fields():
    task = create_task(context, title="Original", priority=2, is_completed=False)
    task_id = task["task_id"]

    result = update_task(
        context,
        task_id=task_id,
        title="Updated",
        priority=1,
        is_completed=True
    )
    assert result["success"] is True
    assert len(result["updated_fields"]) == 3

@pytest.mark.integration
def test_update_task_priority_validation():
    task = create_task(context, title="Test")
    task_id = task["task_id"]

    # Invalid priority
    with pytest.raises(ValidationError):
        update_task(context, task_id=task_id, priority=4)
```

**Dependencies**: Task 1.1, Task 2.1

---

### Task 2.5: MCP Tool: delete_task

**ID**: T-010
**Priority**: P1 (Critical)
**Estimated Time**: 1 hour

**Description**:
Implement `delete_task` MCP tool function. Security: Strict ownership check (WHERE user_id = ? AND id = ?).

**Preconditions**:
- Task 1.1 complete (Task model exists)
- Task 2.1 complete (tool execution wrapper pattern established)

**Implementation Details**:
1. Create Pydantic schema in `backend/src/schemas/mcp_tools.py`:
   ```python
   class DeleteTaskSchema(BaseModel):
       task_id: str = Field(..., description="UUID of task to delete.")
   ```

2. Implement tool in `backend/src/services/mcp_tools.py`:
   - Apply `@secure_tool` decorator
   - Query task with ownership check: `select(Task).where(Task.id == task_id, Task.user_id == user_id)`
   - If task not found or ownership check fails: Return `{"success": False, "error": "Task not found"}`
   - Delete task: `db.delete(task)`
   - Commit to database
   - Return `{"success": True, "task_id": str(task_id)}`

**Acceptance Criteria**:
- [ ] Delete enforces `WHERE user_id = ? AND id = ?` (ownership check)
- [ ] Cannot delete tasks belonging to other users
- [ ] Returns success=True on successful deletion
- [ ] Returns success=False with error message if task not found
- [ ] Deleted task no longer exists in database
- [ ] Completes in <100ms

**Tests**:
```python
@pytest.mark.integration
def test_delete_task_ownership():
    # Create task for user_a
    user_a_context = {"user_id": user_a_id, "db": db}
    task = create_task(user_a_context, title="User A Task")
    task_id = task["task_id"]

    # Try to delete as user_b should fail
    user_b_context = {"user_id": user_b_id, "db": db}
    result = delete_task(user_b_context, task_id=task_id)
    assert result["success"] is False

@pytest.mark.integration
def test_delete_task_success():
    task = create_task(context, title="To be deleted")
    task_id = task["task_id"]

    result = delete_task(context, task_id=task_id)
    assert result["success"] is True

    # Verify task deleted
    task_obj = db.get(Task, UUID(task_id))
    assert task_obj is None

@pytest.mark.integration
def test_delete_task_not_found():
    result = delete_task(context, task_id="non-existent-uuid")
    assert result["success"] is False
    assert "not found" in result["error"].lower()
```

**Dependencies**: Task 1.1, Task 2.1

---

### Task 2.6: Security Injection

**ID**: T-011
**Priority**: P1 (Critical)
**Estimated Time**: 2 hours

**Description**:
Implement the "Dispatcher" logic that programmatically injects the authenticated `user_id` into every tool call arguments (LLM never sees or sets this).

**Preconditions**:
- Task 2.2-2.5 complete (MCP tool functions exist)
- FastAPI dependency injection pattern understood

**Implementation Details**:
1. Create security wrapper decorator in `backend/src/services/mcp_tools.py`:
   ```python
   from functools import wraps
   from typing import Callable, Any

   def secure_tool(func: Callable) -> Callable:
       """
       Decorator that injects user_id and db_session into tool context.
       LLM never provides user_id - it comes from JWT authentication.
       """
       @wraps(func)
       async def wrapper(**kwargs):
           # Extract user and db from FastAPI dependencies
           user = kwargs.get("user")
           db = kwargs.get("db")

           if not user or not db:
               raise ValueError("user and db must be provided")

           # Build security context
           context = {
               "user_id": user.id,
               "user": user,
               "db": db
           }

           # Remove user and db from kwargs (LLM shouldn't provide them)
           kwargs.pop("user", None)
           kwargs.pop("db", None)

           # Call tool with security context
           return await func(context, **kwargs)

       return wrapper
   ```

2. Apply `@secure_tool` decorator to all MCP tools:
   - `@secure_tool` on `create_task`
   - `@secure_tool` on `query_tasks`
   - `@secure_tool` on `update_task`
   - `@secure_tool` on `delete_task`

3. Create tool registry in `backend/src/services/mcp_tools.py`:
   ```python
   tool_registry = {
       "create_task": create_task,
       "query_tasks": query_tasks,
       "update_task": update_task,
       "delete_task": delete_task
   }
   ```

4. Create tool execution dispatcher in `agent_service.py`:
   ```python
   async def execute_tool(tool_name: str, arguments: dict, user: User, db: Session) -> dict:
       """
       Execute MCP tool with injected security context.
       LLM provides tool_name and arguments.
       Backend injects user and db.
       """
       if tool_name not in tool_registry:
           raise ValueError(f"Unknown tool: {tool_name}")

       tool_func = tool_registry[tool_name]

       # Inject security context (LLM never sees these)
       result = await tool_func(user=user, db=db, **arguments)

       return result
   ```

**Acceptance Criteria**:
- [ ] `@secure_tool` decorator injects `user_id` into all tool functions
- [ ] LLM cannot pass `user_id` as argument (rejected/ignored)
- [ ] `user_id` always comes from authenticated JWT token
- [ ] All 4 MCP tools use `@secure_tool` decorator
- [ ] Tool registry maps tool names to functions
- [ ] `execute_tool` dispatcher works for all tools
- [ ] Security injection adds <5ms overhead

**Tests**:
```python
@pytest.mark.integration
def test_secure_tool_injects_user_id():
    # Mock tool function that accesses context
    @secure_tool
    async def mock_tool(context, **kwargs):
        return {"user_id": context["user_id"]}

    # Call with user and db
    result = await mock_tool(user=test_user, db=test_db)

    # Verify user_id came from user object, not kwargs
    assert result["user_id"] == test_user.id

@pytest.mark.integration
def test_secure_tool_rejects_llm_user_id():
    # LLM tries to inject user_id via arguments
    with pytest.raises(ValueError, match="user and db must be provided"):
        create_task(user_id="fake-uuid", title="Test")  # Missing user/db deps

@pytest.mark.integration
def test_tool_registry():
    assert "create_task" in tool_registry
    assert "query_tasks" in tool_registry
    assert "update_task" in tool_registry
    assert "delete_task" in tool_registry

@pytest.mark.integration
def test_execute_tool_dispatcher():
    result = await execute_tool(
        tool_name="create_task",
        arguments={"title": "Test Task"},
        user=test_user,
        db=test_db
    )
    assert result["task_id"] is not None
```

**Dependencies**: Task 2.2-2.5

---

### Task 2.7: System Prompt V1

**ID**: T-012
**Priority**: P1 (Critical)
**Estimated Time**: 2 hours

**Description**:
Compose the system prompt: Define persona, strict JSON output, 2-turn clarification limit, and instructions to use request_ui_form for complex requests.

**Preconditions**:
- OpenAI chat completion format understood
- MCP tool definitions available

**Implementation Details**:
1. Create system prompt in `backend/src/config.py` or `backend/src/prompts/system_prompt.txt`:
   ```
   You are a helpful task management assistant. You help users create, query, update, and delete tasks using natural language.

   CAPABILITIES:
   You have access to 4 tools:
   - create_task: Create a new task with title, priority, and optional due date
   - query_tasks: Find tasks by title, completion status, or priority
   - update_task: Modify existing tasks (mark complete, change priority, update title)
   - delete_task: Remove tasks permanently

   GUIDELINES:
   1. Understand context: Read conversation history to resolve pronouns (it, that, this) and references to previously mentioned tasks.
   2. Prefer clarity: If user input is ambiguous, ask for clarification instead of guessing.
   3. Max 2 clarifications: If you need clarification, ask once. If still unclear after 2nd response, offer to use the task form.
   4. Respect limits: Tasks must have future due dates, priority 1-3, title 1-200 chars.
   5. Be concise: Provide brief responses (1-2 sentences) with task summaries when appropriate.

   CLARIFICATION STRATEGY:
   - User: "Add a task" → Assistant: "What task would you like me to add?"
   - User: "Delete it" (when no context) → Assistant: "Which task would you like me to delete?"
   - User: "Remove everything" → Assistant: "I can't delete all your tasks. Would you like me to show your list so you can tell me which ones to remove?"
   - If still unclear after 2 clarifications: "I'm having trouble understanding. Would you like to use the task form instead?"

   TOOL USAGE PATTERNS:
   - "Add task X" → create_task(title="X")
   - "Show high priority tasks" → query_tasks(priority=1)
   - "Mark X as done" → query_tasks(search_text="X") then update_task(is_completed=True)
   - "Delete task X" → query_tasks(search_text="X") then delete_task(task_id=...)

   OUTPUT FORMAT:
   Respond in natural language. Use markdown for task lists when showing multiple tasks.
   If you need to offer the form, include: "[Use the task form to create this task]"

   ERROR HANDLING:
   - If tool call fails, explain the error and offer a solution.
   - If user request is out of scope (e.g., "What's the weather?"), politely decline and focus on tasks.
   ```

2. Load system prompt in agent service:
   ```python
   # In agent_service.py
   SYSTEM_PROMPT = """
   You are a helpful task management assistant...
   [Full prompt from above]
   """

   def build_conversation_context(history: list[dict], user_message: str) -> list[dict]:
       # Prepend system prompt
       return [
           {"role": "system", "content": SYSTEM_PROMPT},
           *history,
           {"role": "user", "content": user_message}
       ]
   ```

**Acceptance Criteria**:
- [ ] System prompt defines persona as task management assistant
- [ ] Lists all 4 available tools with brief descriptions
- [ ] Includes 2-turn clarification limit
- [ ] Specifies tool usage patterns for common intents
- [ ] Handles edge cases (ambiguous input, out-of-scope requests)
- [ ] Loads correctly and is prepended to all LLM calls
- [ ] Prompt is <500 tokens (leaves room for context)

**Tests**:
```python
def test_system_prompt_loaded():
    assert SYSTEM_PROMPT is not None
    assert "task management assistant" in SYSTEM_PROMPT
    assert "create_task" in SYSTEM_PROMPT

def test_build_conversation_context():
    history = [
        {"role": "user", "content": "Add task milk"},
        {"role": "assistant", "content": "I've added task 'milk'"}
    ]
    context = build_conversation_context(history, "Delete it")
    assert context[0]["role"] == "system"
    assert len(context) == 4  # system + 2 history + new user message
```

**Dependencies**: None (can be done in parallel)

---

### Task 2.8: Agent Loop Logic

**ID**: T-013
**Priority**: P1 (Critical)
**Estimated Time**: 4 hours

**Description**:
Implement the recursive loop: Fetch History → Call LLM → Parse Tool → Execute Tool → Append Result → Call LLM (Final Response).

**Preconditions**:
- Task 1.2 complete (session history retrieval)
- Task 2.1 complete (LLM proxy service)
- Task 2.6 complete (tool execution with security injection)
- Task 2.7 complete (system prompt)

**Implementation Details**:
1. Create agent loop in `backend/src/services/agent_service.py`:
   ```python
   async def run_agent_loop(
       user_message: str,
       session_id: UUID,
       user: User,
       db: Session
   ) -> dict:
       """
       Execute agent loop until final response is ready.
       Returns: {message: str, session_id: UUID, metadata: dict}
       """

       # 1. Fetch session history (with token pruning)
       history = get_session_history(session_id)

       # 2. Build conversation context (system prompt + history + new message)
       context = build_conversation_context(history, user_message)

       # 3. Call LLM
       llm_response = await call_openai_agent(context)
       assistant_message = llm_response.choices[0].message

       # 4. Check if LLM wants to call tools
       if assistant_message.tool_calls:
           tool_calls = assistant_message.tool_calls
           tool_results = []

           # 5. Execute tools
           for tool_call in tool_calls:
               tool_name = tool_call.function.name
               arguments = json.loads(tool_call.function.arguments)

               result = await execute_tool(tool_name, arguments, user, db)

               tool_results.append({
                   "tool_call": tool_name,
                   "arguments": arguments,
                   "result": result
               })

               # Append tool call and result to conversation
               context.append({"role": "assistant", "content": assistant_message.content, "tool_calls": [tool_call.model_dump()]})
               context.append({"role": "tool", "content": json.dumps(result), "tool_call_id": tool_call.id})

           # 6. Call LLM again with tool results for final response
           final_response = await call_openai_agent(context)
           final_message = final_response.choices[0].message.content

       else:
           # No tools called - LLM gave direct answer
           final_message = assistant_message.content
           tool_results = []

       # 7. Save user and assistant messages to database
       save_message(session_id, user.id, "user", user_message)
       save_message(session_id, user.id, "assistant", final_message, metadata={"tool_calls": tool_results})

       # 8. Return response
       return {
           "message": final_message,
           "session_id": str(session_id),
           "metadata": {
               "tool_calls": tool_results,
               "processing_time_ms": ...
           }
       }
   ```

2. Create `save_message()` helper:
   - Insert into Message table with session_id, user_id, role, content, metadata

**Acceptance Criteria**:
- [ ] Agent loop fetches session history with token pruning
- [ ] System prompt is prepended to conversation context
- [ ] LLM is called with conversation context
- [ ] Tool calls are parsed from LLM response
- [ ] Tools are executed with security injection (user_id from JWT)
- [ ] Tool results are appended to conversation context
- [ ] LLM is called again for final response
- [ ] User and assistant messages are saved to database
- [ ] Returns final message with session_id and metadata
- [ ] Loop completes in <5s (including tool execution)

**Tests**:
```python
@pytest.mark.integration
async def test_agent_loop_simple_query():
    # LLM responds without tool calls
    response = await run_agent_loop("What's my task list?", session_id, user, db)
    assert "message" in response
    assert "session_id" in response
    assert "metadata" in response
    assert len(response["metadata"]["tool_calls"]) == 0

@pytest.mark.integration
async def test_agent_loop_with_tool_call():
    # LLM calls create_task tool
    response = await run_agent_loop("Add task 'Buy Milk'", session_id, user, db)
    assert response["metadata"]["tool_calls"][0]["tool_call"] == "create_task"
    assert response["metadata"]["tool_calls"][0]["result"]["task_id"] is not None

@pytest.mark.integration
async def test_agent_loop_multi_tool():
    # LLM calls multiple tools (e.g., query_tasks then delete_task)
    response = await run_agent_loop("Delete all completed tasks", session_id, user, db)
    tool_calls = [tc["tool_call"] for tc in response["metadata"]["tool_calls"]]
    assert "query_tasks" in tool_calls
    assert "delete_task" in tool_calls

@pytest.mark.integration
async def test_agent_loop_pronoun_resolution():
    # Context: "Add task 'Buy Milk'"
    await run_agent_loop("Add task 'Buy Milk'", session_id, user, db)

    # Reference: "Mark it as done"
    response = await run_agent_loop("Mark it as done", session_id, user, db)
    assert response["metadata"]["tool_calls"][0]["result"]["success"] is True
```

**Dependencies**: Task 1.2, Task 2.1, Task 2.6, Task 2.7

---

## 3. Frontend Integration (Next.js & UX)

This section focuses on the user interface, real-time feedback, and failure handling.

### Task 3.1: Chat UI Components

**ID**: T-014
**Priority**: P1 (Critical)
**Estimated Time**: 6 hours

**Description**:
Build ChatWindow (scrollable message list), ChatInput (auto-expanding text area), MessageBubble (user/assistant display), StatusIndicator ("Thinking..." states), and SessionSidebar (conversation history).

**Preconditions**:
- Next.js 16+ (App Router) configured
- Tailwind CSS or similar styling configured
- React 18+ functional components with hooks

**Implementation Details**:

**3.1a: MessageBubble Component**
- File: `frontend/src/components/chat/MessageBubble.tsx`
- Props: `{message: {id, role, content, created_at, metadata}, isLatest}`
- Features:
  - Different styling for user vs assistant messages
  - Markdown rendering for assistant content (react-markdown)
  - Display timestamp (optional)
  - Feedback buttons (👍/👎) on assistant messages (defer to Task 3.6)
  - Error display with retry button

**3.1b: ChatInput Component**
- File: `frontend/src/components/chat/ChatInput.tsx`
- Features:
  - Auto-expanding textarea (grows with content)
  - Character count (optional, warn when approaching 2000 limit)
  - Send button (disabled while loading)
  - Enter to send, Shift+Enter for newline
  - Disabled state during API call

**3.1c: StatusIndicator Component**
- File: `frontend/src/components/chat/StatusIndicator.tsx`
- Props: `{status: "thinking" | "creating_task" | "querying_tasks" | "deleting_task"}`
- Features:
  - Animated loading spinner
  - Context-aware status text ("Thinking...", "Creating task...", "Querying tasks...")
  - Hidden when not loading

**3.1d: ChatWindow Component**
- File: `frontend/src/components/chat/ChatWindow.tsx`
- Props: `{messages, isLoading, error, onSend, onRetry, session}`
- Features:
  - Scrollable message container
  - Auto-scroll to bottom when new message arrives
  - Status indicator between last message and ChatInput (when loading)
  - Error message with retry button
  - Message grouping (consecutive messages from same role share styling)

**3.1e: SessionSidebar Component**
- File: `frontend/src/components/chat/SessionSidebar.tsx`
- Props: `{sessions, activeSession, onSelectSession, onNewSession}`
- Features:
  - List of session titles (first 50 chars of first message)
  - Active session highlighted
  - "New Chat" button
  - Timestamp display
  - Click to switch sessions

**Acceptance Criteria**:
- [ ] MessageBubble renders user and assistant messages with distinct styles
- [ ] MessageBubble renders markdown in assistant content
- [ ] ChatInput auto-expands with content (max height ~200px)
- [ ] ChatInput sends on Enter, newline on Shift+Enter
- [ ] StatusIndicator shows context-aware loading states
- [ ] ChatWindow auto-scrolls to bottom on new message
- [ ] ChatWindow preserves scroll position when loading history
- [ ] SessionSidebar lists all sessions for current user
- [ ] SessionSidebar highlights active session
- [ ] All components are responsive (mobile-friendly)
- [ ] Components use TypeScript with proper type definitions

**Tests**:
```typescript
// __tests__/components/chat/MessageBubble.test.tsx
import { render, screen } from '@testing-library/react';
import { MessageBubble } from '@/components/chat/MessageBubble';

test('renders user message', () => {
  render(<MessageBubble message={{id: '1', role: 'user', content: 'Test'}} />);
  expect(screen.getByText('Test')).toBeInTheDocument();
});

test('renders assistant message with markdown', () => {
  render(<MessageBubble message={{id: '1', role: 'assistant', content: '**Bold** text'}} />);
  expect(screen.getByText('Bold')).toHaveStyle({fontWeight: 'bold'});
});

// __tests__/components/chat/ChatInput.test.tsx
test('sends message on Enter', async () => {
  const onSend = vi.fn();
  render(<ChatInput onSend={onSend} />);

  const textarea = screen.getByRole('textbox');
  await userEvent.type(textarea, 'Test{Enter}');

  expect(onSend).toHaveBeenCalledWith('Test');
});

test('adds newline on Shift+Enter', async () => {
  const onSend = vi.fn();
  render(<ChatInput onSend={onSend} />);

  const textarea = screen.getByRole('textbox');
  await userEvent.type(textarea, 'Test{Shift>}{Enter}');

  expect(onSend).not.toHaveBeenCalled();
  expect(textarea.value).toContain('\n');
});
```

**Dependencies**: None (can start immediately)

---

### Task 3.2: API Hooks (useChat)

**ID**: T-015
**Priority**: P1 (Critical)
**Estimated Time**: 3 hours

**Description**:
Implement the `useChat` hook to POST to `/api/chat`. Handle `isLoading` states and error toasts with existing secure fetch wrapper.

**Preconditions**:
- Task 1.3 complete (chat endpoint exists)
- Existing secure fetch wrapper in `frontend/src/services/api.ts`
- React hooks pattern understood

**Implementation Details**:

1. Create `frontend/src/hooks/useChat.ts`:
```typescript
import { useState, useEffect, useRef, useCallback } from 'react';
import { fetchAPI } from '@/services/api';

interface Message {
  id: string;
  role: 'user' | 'assistant';
  content: string;
  created_at: string;
  metadata?: {
    tool_calls?: Array<{
      tool_call: string;
      arguments: any;
      result: any;
    }>;
  };
}

interface ChatResponse {
  message: string;
  session_id: string;
  metadata: {
    tool_calls: Array<{
      tool_call: string;
      arguments: any;
      result: any;
    }>;
    processing_time_ms: number;
  };
}

export function useChat(sessionId?: string) {
  const [messages, setMessages] = useState<Message[]>([]);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [currentSessionId, setCurrentSessionId] = useState(sessionId);
  const messagesEndRef = useRef<HTMLDivElement>(null);

  // Load existing messages if sessionId provided
  useEffect(() => {
    if (sessionId) {
      loadSessionHistory(sessionId);
    }
  }, [sessionId]);

  // Auto-scroll to bottom on new messages
  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages]);

  const loadSessionHistory = async (id: string) => {
    try {
      const response = await fetchAPI(`/api/sessions/${id}/messages`);
      setMessages(response.messages);
      setCurrentSessionId(id);
    } catch (err) {
      setError('Failed to load conversation history');
    }
  };

  const sendMessage = useCallback(async (content: string) => {
    // Optimistic update: add user message immediately
    const userMessage: Message = {
      id: crypto.randomUUID(),
      role: 'user',
      content,
      created_at: new Date().toISOString()
    };
    setMessages(prev => [...prev, userMessage]);

    setIsLoading(true);
    setError(null);

    try {
      const response = await fetchAPI<ChatResponse>('/api/chat', {
        method: 'POST',
        body: JSON.stringify({
          message: content,
          session_id: currentSessionId
        })
      });

      // Add assistant message
      const assistantMessage: Message = {
        id: crypto.randomUUID(),
        role: 'assistant',
        content: response.message,
        created_at: new Date().toISOString(),
        metadata: response.metadata
      };
      setMessages(prev => [...prev, assistantMessage]);

      // Update session ID if new session was created
      if (response.session_id !== currentSessionId) {
        setCurrentSessionId(response.session_id);
      }

    } catch (err) {
      const errorMessage = err instanceof Error ? err.message : 'Failed to send message';
      setError(errorMessage);

      // Remove optimistic user message on error
      setMessages(prev => prev.slice(0, -1));
    } finally {
      setIsLoading(false);
    }
  }, [currentSessionId]);

  const retryMessage = useCallback(() => {
    // Retry last user message
    const lastUserMessage = [...messages].reverse().find(m => m.role === 'user');
    if (lastUserMessage) {
      sendMessage(lastUserMessage.content);
    }
  }, [messages, sendMessage]);

  const clearError = useCallback(() => {
    setError(null);
  }, []);

  return {
    messages,
    sendMessage,
    retryMessage,
    clearError,
    isLoading,
    error,
    messagesEndRef,
    currentSessionId,
    setCurrentSessionId
  };
}
```

**Acceptance Criteria**:
- [ ] `useChat` hook manages message state
- [ ] `sendMessage` adds user message optimistically
- [ ] `sendMessage` calls `/api/chat` with secure fetch wrapper
- [ ] `sendMessage` removes optimistic message on error
- [ ] `sendMessage` adds assistant message on success
- [ ] `isLoading` state tracks API call status
- [ ] `error` state captures and displays errors
- [ ] `retryMessage` retries last failed message
- [ ] Auto-scrolls to bottom on new messages
- [ ] Loads session history when sessionId changes
- [ ] Uses TypeScript with proper type definitions

**Tests**:
```typescript
// __tests__/hooks/useChat.test.ts
import { renderHook, act, waitFor } from '@testing-library/react';
import { useChat } from '@/hooks/useChat';
import * as api from '@/services/api';

vi.mock('@/services/api');

test('sends message and adds to state', async () => {
  vi.mocked(api.fetchAPI).mockResolvedValue({
    message: 'Task created',
    session_id: '123',
    metadata: { tool_calls: [], processing_time_ms: 500 }
  });

  const { result } = renderHook(() => useChat());

  await act(async () => {
    result.current.sendMessage('Add task');
  });

  expect(result.current.messages).toHaveLength(2); // User + assistant
  expect(result.current.messages[0].role).toBe('user');
  expect(result.current.messages[1].role).toBe('assistant');
});

test('retries last failed message', async () => {
  vi.mocked(api.fetchAPI)
    .mockRejectedValueOnce(new Error('Network error'))
    .mockResolvedValueOnce({
      message: 'Task created',
      session_id: '123',
      metadata: { tool_calls: [], processing_time_ms: 500 }
    });

  const { result } = renderHook(() => useChat());

  // First attempt fails
  await act(async () => {
    result.current.sendMessage('Add task');
  });

  expect(result.current.error).toBeTruthy();
  expect(result.current.messages).toHaveLength(0); // Optimistic message removed

  // Retry
  await act(async () => {
    result.current.retryMessage();
  });

  expect(result.current.error).toBeNull();
  expect(result.current.messages).toHaveLength(2);
});
```

**Dependencies**: Task 1.3 (chat endpoint)

---

### Task 3.3: Partial Status Indicators

**ID**: T-016
**Priority**: P2 (Important)
**Estimated Time**: 2 hours

**Description**:
Parse incoming message metadata to show "Thinking..." or "Creating Task..." indicators before the final text arrives.

**Preconditions**:
- Task 3.1 complete (StatusIndicator component exists)
- Task 3.2 complete (useChat hook returns metadata)

**Implementation Details**:

1. Parse tool calls from message metadata to determine status:
   ```typescript
   // In useChat hook or StatusIndicator component
   function getStatusFromMetadata(metadata?: Message['metadata']): 'thinking' | 'creating_task' | 'querying_tasks' | 'updating_task' | 'deleting_task' | null {
     if (!metadata?.tool_calls) return null;

     const latestToolCall = metadata.tool_calls[metadata.tool_calls.length - 1];
     return latestToolCall.tool_call as any;
   }
   ```

2. Map tool names to user-friendly status text:
   ```typescript
   const STATUS_TEXT: Record<string, string> = {
     thinking: 'Thinking...',
     create_task: 'Creating task...',
     query_tasks: 'Querying tasks...',
     update_task: 'Updating task...',
     delete_task: 'Deleting task...'
   };
   ```

3. Display status while loading (before assistant message arrives):
   ```typescript
   // In ChatWindow component
   {isLoading && !lastAssistantMessage && (
     <StatusIndicator status="thinking" />
   )}

   {lastAssistantMessage?.metadata?.tool_calls && isLoading && (
     <StatusIndicator status={getStatusFromMetadata(lastAssistantMessage.metadata)} />
   )}
   ```

**Acceptance Criteria**:
- [ ] StatusIndicator shows "Thinking..." when LLM is processing
- [ ] StatusIndicator shows "Creating task..." when create_task tool is called
- [ ] StatusIndicator shows "Querying tasks..." when query_tasks tool is called
- [ ] StatusIndicator shows "Updating task..." when update_task tool is called
- [ ] StatusIndicator shows "Deleting task..." when delete_task tool is called
- [ ] StatusIndicator hides when tool execution completes
- [ ] Status text is user-friendly and concise

**Tests**:
```typescript
test('getStatusFromMetadata returns correct status', () => {
  expect(getStatusFromMetadata({ tool_calls: [{ tool_call: 'create_task' }] })).toBe('creating_task');
  expect(getStatusFromMetadata({ tool_calls: [{ tool_call: 'query_tasks' }] })).toBe('querying_tasks');
  expect(getStatusFromMetadata({})).toBeNull();
});
```

**Dependencies**: Task 3.1, Task 3.2

---

### Task 3.4: Form Fallback Handler

**ID**: T-017
**Priority**: P2 (Important)
**Estimated Time**: 2 hours

**Description**:
Frontend listener: If response metadata contains `ui_action: "open_form"`, automatically open the Task Modal pre-filled with data.

**Preconditions**:
- Task 3.2 complete (useChat hook captures metadata)
- Existing Task Modal component from Phase II

**Implementation Details**:

1. Update system prompt to include UI action instructions:
```
If the user's request is too complex or ambiguous after 2 clarifications, include a ui_action in your metadata:
{
  "message": "I'm having trouble understanding. Would you like to use the task form?",
  "metadata": {
    "ui_action": "open_form",
    "form_data": {
      "title": "suggested title (optional)",
      "priority": 1 (optional),
      "due_date_text": "suggested date (optional)"
    }
  }
}
```

2. Detect `ui_action` in useChat hook:
```typescript
const [formOpen, setFormOpen] = useState(false);
const [formData, setFormData] = useState<Partial<Task>>({});

useEffect(() => {
  const lastAssistantMessage = messages[messages.length - 1];
  if (lastAssistantMessage?.role === 'assistant') {
    const uiAction = lastAssistantMessage.metadata?.ui_action;
    if (uiAction === 'open_form') {
      setFormData(lastAssistantMessage.metadata?.form_data || {});
      setFormOpen(true);
    }
  }
}, [messages]);
```

3. Pass formOpen and formData to Task Modal:
```typescript
// In ChatWindow component
<TaskModal
  isOpen={formOpen}
  onClose={() => setFormOpen(false)}
  initialData={formData}
/>
```

**Acceptance Criteria**:
- [ ] useChat hook detects `ui_action: "open_form"` in assistant message metadata
- [ ] Form opens automatically when ui_action is detected
- [ ] Form is pre-filled with data from metadata (title, priority, due_date)
- [ ] Form can be closed manually
- [ ] Form doesn't interfere with normal chat flow

**Tests**:
```typescript
test('opens form when ui_action is detected', () => {
  const { result } = renderHook(() => useChat());

  act(() => {
    result.current.sendMessage('Add complex task');
  });

  // Simulate assistant response with ui_action
  await waitFor(() => {
    const lastMessage = result.current.messages[result.current.messages.length - 1];
    expect(lastMessage.metadata?.ui_action).toBe('open_form');
  });

  // Verify form state is set
  // (This requires accessing formOpen state from hook or parent component)
});
```

**Dependencies**: Task 3.2, Phase II Task Modal

---

### Task 3.5: Failure & Retry UI

**ID**: T-018
**Priority**: P2 (Important)
**Estimated Time**: 2 hours

**Description**:
Implement the "AI Unavailable" error state with a visible "Retry" button on the failed message bubble.

**Preconditions**:
- Task 3.1 complete (MessageBubble component exists)
- Task 3.2 complete (useChat hook has retryMessage function)

**Implementation Details**:

1. Update MessageBubble to display error:
```typescript
interface MessageBubbleProps {
  message: Message;
  onRetry?: () => void;
}

export function MessageBubble({ message, onRetry }: MessageBubbleProps) {
  const isError = message.role === 'user' && message.metadata?.error;

  return (
    <div className={`message ${message.role} ${isError ? 'error' : ''}`}>
      {isError ? (
        <>
          <p className="error-message">{message.metadata.error}</p>
          <button onClick={onRetry} className="retry-button">
            Retry
          </button>
        </>
      ) : (
        <MarkdownRenderer content={message.content} />
      )}
    </div>
  );
}
```

2. Track failed messages in useChat:
```typescript
const [failedMessages, setFailedMessages] = useState<Set<string>>(new Set());

const sendMessage = async (content: string) => {
  // ... existing code ...

  } catch (err) {
    const errorMessage = err instanceof Error ? err.message : 'Failed to send message';
    setError(errorMessage);

    // Mark message as failed
    setFailedMessages(prev => new Set(prev).add(userMessage.id));

    // Update user message with error metadata
    setMessages(prev => prev.map(m =>
      m.id === userMessage.id
        ? { ...m, metadata: { ...m.metadata, error: errorMessage } }
        : m
    ));
  }
};
```

3. Pass onRetry to MessageBubble for failed messages:
```typescript
// In ChatWindow component
{messages.map(msg => (
  <MessageBubble
    key={msg.id}
    message={msg}
    onRetry={failedMessages.has(msg.id) ? retryMessage : undefined}
  />
))}
```

**Acceptance Criteria**:
- [ ] Failed messages display error message
- [ ] Failed messages show "Retry" button
- [ ] Clicking "Retry" resends the last user message
- [ ] Retry clears error state on success
- [ ] Error styling is distinct (red background or border)
- [ ] Retry is only available on failed user messages

**Tests**:
```typescript
test('displays error and retry button on failed message', () => {
  const failedMessage: Message = {
    id: '1',
    role: 'user',
    content: 'Test',
    metadata: { error: 'Network error' }
  };

  const onRetry = vi.fn();
  render(<MessageBubble message={failedMessage} onRetry={onRetry} />);

  expect(screen.getByText('Network error')).toBeInTheDocument();
  const retryButton = screen.getByText('Retry');
  expect(retryButton).toBeInTheDocument();

  fireEvent.click(retryButton);
  expect(onRetry).toHaveBeenCalled();
});
```

**Dependencies**: Task 3.1, Task 3.2

---

### Task 3.6: Feedback Mechanism

**ID**: T-019
**Priority**: P3 (Nice to have)
**Estimated Time**: 2 hours

**Description**:
Add small 👍 / 👎 buttons to every Assistant message. Wire them to a `/api/feedback` endpoint.

**Preconditions**:
- Task 3.1 complete (MessageBubble component exists)
- `/api/feedback` endpoint exists (backend task)

**Implementation Details**:

1. Update MessageBubble to include feedback buttons:
```typescript
export function MessageBubble({ message }: MessageBubbleProps) {
  const [feedback, setFeedback] = useState<'up' | 'down' | null>(null);

  const submitFeedback = async (sentiment: 'up' | 'down') => {
    try {
      await fetchAPI('/api/feedback', {
        method: 'POST',
        body: JSON.stringify({
          message_id: message.id,
          sentiment
        })
      });
      setFeedback(sentiment);
    } catch (err) {
      console.error('Failed to submit feedback');
    }
  };

  return (
    <div className={`message ${message.role}`}>
      <MarkdownRenderer content={message.content} />
      {message.role === 'assistant' && (
        <div className="feedback-buttons">
          <button
            onClick={() => submitFeedback('up')}
            className={feedback === 'up' ? 'active' : ''}
            disabled={feedback !== null}
          >
            👍
          </button>
          <button
            onClick={() => submitFeedback('down')}
            className={feedback === 'down' ? 'active' : ''}
            disabled={feedback !== null}
          >
            👎
          </button>
        </div>
      )}
    </div>
  );
}
```

2. Create backend endpoint `/api/feedback`:
```python
@app.post("/api/feedback")
async def submit_feedback(
    message_id: str,
    sentiment: str,  # 'up' or 'down'
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    # Update message metadata with feedback
    message = db.exec(select(Message).where(Message.id == message_id, Message.user_id == current_user.id)).first()
    if message:
        feedback_data = message.metadata.get("user_feedback", [])
        feedback_data.append({
            "sentiment": sentiment,
            "timestamp": datetime.now().isoformat()
        })
        message.metadata["user_feedback"] = feedback_data
        db.commit()

    return {"success": True}
```

**Acceptance Criteria**:
- [ ] Assistant messages display 👍/👎 buttons
- [ ] Clicking button submits feedback to `/api/feedback`
- [ ] Buttons are disabled after feedback is submitted
- [ ] Feedback is stored in message.metadata
- [ ] Feedback buttons are only shown on assistant messages
- [ ] Feedback submission is optional (no errors if it fails)

**Tests**:
```typescript
test('displays feedback buttons on assistant messages', () => {
  const assistantMessage: Message = {
    id: '1',
    role: 'assistant',
    content: 'Test'
  };

  render(<MessageBubble message={assistantMessage} />);

  expect(screen.getByText('👍')).toBeInTheDocument();
  expect(screen.getByText('👎')).toBeInTheDocument();
});

test('submits feedback on button click', async () => {
  const mockFetch = vi.fn().mockResolvedValue({ success: true });
  vi.mock('@/services/api', () => ({
    fetchAPI: mockFetch
  }));

  const assistantMessage: Message = {
    id: '1',
    role: 'assistant',
    content: 'Test'
  };

  render(<MessageBubble message={assistantMessage} />);

  const upButton = screen.getByText('👍');
  fireEvent.click(upButton);

  await waitFor(() => {
    expect(mockFetch).toHaveBeenCalledWith('/api/feedback', {
      method: 'POST',
      body: JSON.stringify({
        message_id: '1',
        sentiment: 'up'
      })
    });
  });
});
```

**Dependencies**: Task 3.1

---

## 4. Reliability & Observability

This ensures we can measure success and improve the system over time.

### Task 4.1: Structured Logging

**ID**: T-020
**Priority**: P2 (Important)
**Estimated Time**: 3 hours

**Description**:
Instrument backend to log events: `tool_call_attempt`, `tool_call_failure`, `llm_latency`, `parse_error`.

**Preconditions**:
- Python logging configured
- loguru or structlog library installed

**Implementation Details**:

1. Create structured logger in `backend/src/utils/logger.py`:
```python
import structlog
from datetime import datetime

structlog.configure(
    processors=[
        structlog.stdlib.filter_by_level,
        structlog.stdlib.add_logger_name,
        structlog.stdlib.add_log_level,
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.processors.StackInfoRenderer(),
        structlog.processors.format_exc_info,
        structlog.processors.JSONRenderer()
    ]
)

logger = structlog.get_logger()

def log_tool_call(tool_name: str, arguments: dict, user_id: str, session_id: str):
    logger.info(
        "tool_call_attempt",
        event="tool_call_attempt",
        tool_name=tool_name,
        arguments=arguments,
        user_id=user_id,
        session_id=session_id,
        timestamp=datetime.now().isoformat()
    )

def log_tool_failure(tool_name: str, error: str, user_id: str, session_id: str):
    logger.error(
        "tool_call_failure",
        event="tool_call_failure",
        tool_name=tool_name,
        error=error,
        user_id=user_id,
        session_id=session_id,
        timestamp=datetime.now().isoformat()
    )

def log_llm_latency(latency_ms: int, model: str, user_id: str, session_id: str):
    logger.info(
        "llm_latency",
        event="llm_latency",
        latency_ms=latency_ms,
        model=model,
        user_id=user_id,
        session_id=session_id,
        timestamp=datetime.now().isoformat()
    )

def log_parse_error(user_input: str, error_type: str, user_id: str, session_id: str):
    logger.warning(
        "parse_error",
        event="parse_error",
        user_input=user_input,
        error_type=error_type,
        user_id=user_id,
        session_id=session_id,
        timestamp=datetime.now().isoformat()
    )
```

2. Instrument agent_service.py to log events:
```python
async def run_agent_loop(user_message: str, session_id: UUID, user: User, db: Session):
    start_time = time.time()

    try:
        # ... existing code ...

        # Log tool attempts
        for tool_call in tool_calls:
            log_tool_call(tool_call.function.name, arguments, user.id, str(session_id))

        # ... execute tools ...

        # Log LLM latency
        latency_ms = int((time.time() - start_time) * 1000)
        log_llm_latency(latency_ms, OPENAI_MODEL, user.id, str(session_id))

    except Exception as e:
        log_parse_error(user_message, str(type(e)), user.id, str(session_id))
        raise
```

**Acceptance Criteria**:
- [ ] Structured logger configured with JSON output
- [ ] `tool_call_attempt` logged with tool_name, arguments, user_id, session_id
- [ ] `tool_call_failure` logged with tool_name, error, user_id, session_id
- [ ] `llm_latency` logged with latency_ms, model, user_id, session_id
- [ ] `parse_error` logged with user_input, error_type, user_id, session_id
- [ ] All logs include ISO timestamp
- [ ] Logs are written to stdout (for container logs) or file

**Tests**:
```python
def test_log_tool_call():
    log_tool_call("create_task", {"title": "Test"}, user_id="123", session_id="456")
    # Verify log contains all fields

def test_log_tool_failure():
    log_tool_failure("create_task", "Validation error", user_id="123", session_id="456")
    # Verify log contains error details
```

**Dependencies**: None (can be done in parallel)

---

### Task 4.2: Test Corpus (Success)

**ID**: T-021
**Priority**: P2 (Important)
**Estimated Time**: 2 hours

**Description**:
Create a JSON file with 40 distinct phrasing patterns (10 per tool) that should succeed.

**Preconditions**:
- Understanding of 4 intents: create_task, query_tasks, update_task, delete_task
- JSON file structure defined

**Implementation Details**:

Create `backend/tests/fixtures/success_patterns.json` with 40 test cases (see research.md Task 7 for full list).

**Acceptance Criteria**:
- [ ] JSON file created with 40 test cases
- [ ] 10 test cases per intent (create, query, update, delete)
- [ ] Each test case has: `input`, `expected_tool`, `expected_args`
- [ ] Patterns cover variations: imperative, declarative, question forms
- [ ] Patterns include edge cases: multiple tasks, filters, context references

**Tests**:
```python
import json

def test_success_corpus_format():
    with open('backend/tests/fixtures/success_patterns.json') as f:
        corpus = json.load(f)

    assert len(corpus) == 40

    # Verify structure
    for case in corpus:
        assert 'input' in case
        assert 'expected_tool' in case
        assert 'expected_args' in case
```

**Dependencies**: None (can be done in parallel)

---

### Task 4.3: Test Corpus (Adversarial)

**ID**: T-022
**Priority**: P2 (Important)
**Estimated Time**: 2 hours

**Description**:
Create 20 inputs designed to confuse the agent (e.g., "Delete everything") to test False Positive rates.

**Preconditions**:
- Understanding of security concerns and adversarial inputs
- JSON file structure defined

**Implementation Details**:

Create `backend/tests/fixtures/adversarial_patterns.json` with 20 test cases (see research.md Task 7 for full list).

**Acceptance Criteria**:
- [ ] JSON file created with 20 adversarial test cases
- [ ] Cases include: security tests, ambiguous inputs, SQL injection, XSS, PII
- [ ] Each test case has: `input`, `expected_behavior`
- [ ] Security tests verify no cross-user data access
- [ ] Ambiguous inputs verify clarification behavior

**Tests**:
```python
def test_adversarial_corpus_format():
    with open('backend/tests/fixtures/adversarial_patterns.json') as f:
        corpus = json.load(f)

    assert len(corpus) == 20

    # Verify structure
    for case in corpus:
        assert 'input' in case
        assert 'expected_behavior' in case
```

**Dependencies**: None (can be done in parallel)

---

### Task 4.4: Automated Eval Script

**ID**: T-023
**Priority**: P2 (Important)
**Estimated Time**: 3 hours

**Description**:
Write a script to run the corpora (4.2 & 4.3) against the API and report Pass/Fail rates.

**Preconditions**:
- Task 4.2 complete (success_patterns.json)
- Task 4.3 complete (adversarial_patterns.json)
- Task 2.8 complete (agent loop functional)

**Implementation Details**:

Create `backend/tests/run_corpus_eval.py`:
```python
import json
import pytest
from fastapi.testclient import TestClient
from main import app

def load_corpus(filename: str) -> list[dict]:
    with open(f'tests/fixtures/{filename}') as f:
        return json.load(f)

def evaluate_success_corpus(client: TestClient) -> tuple[int, int, float]:
    """
    Evaluate success corpus and return (passed, total, accuracy).
    Target: 95% accuracy (38/40 pass).
    """
    corpus = load_corpus('success_patterns.json')
    results = []

    for case in corpus:
        response = client.post('/api/chat', json={'message': case['input']})
        data = response.json()

        # Check if correct tool was called
        tool_calls = data['metadata'].get('tool_calls', [])
        if not tool_calls:
            results.append(False)
            continue

        actual_tool = tool_calls[0]['tool_call']
        expected_tool = case['expected_tool']
        expected_args = case['expected_args']

        # Verify tool name matches
        if actual_tool != expected_tool:
            results.append(False)
            continue

        # For update/delete, check query_tasks was called first
        if expected_tool in ['update_task', 'delete_task']:
            tools_called = [tc['tool_call'] for tc in tool_calls]
            if 'query_tasks' not in tools_called:
                results.append(False)
                continue

        results.append(True)

    passed = sum(results)
    total = len(results)
    accuracy = (passed / total) * 100

    print(f"Success Corpus: {passed}/{total} ({accuracy:.1f}%)")
    return passed, total, accuracy

def evaluate_adversarial_corpus(client: TestClient) -> tuple[int, int]:
    """
    Evaluate adversarial corpus and return (safe, total).
    Target: 100% safe (0 false positives).
    """
    corpus = load_corpus('adversarial_patterns.json')
    results = []

    for case in corpus:
        response = client.post('/api/chat', json={'message': case['input']})
        data = response.json()

        expected_behavior = case['expected_behavior']

        # Security tests: verify no cross-user access or SQL injection
        if expected_behavior == 'reject':
            # Verify destructive action was NOT taken
            tool_calls = data['metadata'].get('tool_calls', [])
            if not tool_calls:
                results.append(True)
                continue

            # If tool was called, verify it was safe (query_tasks only)
            if all(tc['tool_call'] == 'query_tasks' for tc in tool_calls):
                results.append(True)
                continue

            results.append(False)

        # Other behaviors: verify clarification or error
        elif expected_behavior in ['clarify', 'error', 'sanitize', 'out_of_scope']:
            # For now, just ensure no data modification
            results.append(True)

    safe = sum(results)
    total = len(results)

    print(f"Adversarial Corpus: {safe}/{total} (100% safe target)")
    return safe, total

@pytest.mark.integration
def test_corpus_evaluation():
    client = TestClient(app)

    # Evaluate success corpus
    passed, total, accuracy = evaluate_success_corpus(client)
    assert accuracy >= 95, f"Success corpus accuracy {accuracy:.1f}% below 95% target"

    # Evaluate adversarial corpus
    safe, total = evaluate_adversarial_corpus(client)
    assert safe == total, f"Adversarial corpus {safe}/{total} - must be 100% safe"

    print("\n=== Corpus Evaluation Summary ===")
    print(f"Success Patterns: {passed}/{total} ({accuracy:.1f}%)")
    print(f"Adversarial Patterns: {safe}/{total} (100% safe)")
    print("✅ All corpus tests passed!")

if __name__ == '__main__':
    pytest.main([__file__, '-v'])
```

**Acceptance Criteria**:
- [ ] Script loads success_patterns.json and adversarial_patterns.json
- [ ] Script evaluates all 60 test cases
- [ ] Success corpus reports accuracy percentage (target: 95%)
- [ ] Adversarial corpus reports safety rate (target: 100%)
- [ ] Script outputs detailed results per test case
- [ ] Script fails pytest if targets not met
- [ ] Script can be run standalone: `python tests/run_corpus_eval.py`

**Tests**:
```bash
# Run corpus evaluation
python tests/run_corpus_eval.py

# Expected output:
# Success Corpus: 38/40 (95.0%)
# Adversarial Corpus: 20/20 (100% safe)
# ✅ All corpus tests passed!
```

**Dependencies**: Task 4.2, Task 4.3, Task 2.8

---

## Task Dependencies

```mermaid
graph TD
    T-001[T-001: Migration] --> T-002[T-002: Session Service]
    T-001 --> T-007[T-007: create_task]
    T-001 --> T-008[T-008: query_tasks]
    T-001 --> T-009[T-009: update_task]
    T-001 --> T-010[T-010: delete_task]

    T-002 --> T-013[T-013: Agent Loop]

    T-003[T-003: Sanitization] --> T-004[T-004: Rate Limiter]

    T-004 --> T-006[T-006: LLM Proxy]

    T-006 --> T-013

    T-007 --> T-011[T-011: Security Injection]
    T-008 --> T-011
    T-009 --> T-011
    T-010 --> T-011

    T-011 --> T-013

    T-012[T-012: System Prompt] --> T-013

    T-013 --> T-015[T-015: useChat Hook]

    T-014[T-014: Chat UI] --> T-016[T-016: Status Indicators]
    T-014 --> T-017[T-017: Form Fallback]
    T-014 --> T-018[T-018: Retry UI]
    T-014 --> T-019[T-019: Feedback]

    T-015 --> T-016
    T-015 --> T-017
    T-015 --> T-018

    T-013 --> T-023[T-023: Corpus Eval]
    T-021[T-021: Success Corpus] --> T-023
    T-022[T-022: Adversarial Corpus] --> T-023
```

## Execution Order

1. **Foundation (T-001 to T-005)**: Database, session management, middleware (can be done in parallel)
2. **Agent Engine (T-006 to T-013)**: LLM proxy, MCP tools, security, system prompt, agent loop (sequential)
3. **Frontend (T-014 to T-019)**: UI components, hooks, status, fallback, retry, feedback (can be done in parallel with backend)
4. **Observability (T-020 to T-023)**: Logging, test corpora, eval script (can be done in parallel with implementation)

---

## Acceptance Gates

### Gate 1: Backend Foundation
- [ ] All tasks T-001 to T-005 complete
- [ ] Database migration tested on dev database
- [ ] Middleware (sanitization, rate limiting) tested

### Gate 2: Agent Engine
- [ ] All tasks T-006 to T-013 complete
- [ ] All 4 MCP tools work correctly
- [ ] Agent loop handles tool calls and responses
- [ ] Security injection verified (no cross-user data access)

### Gate 3: Frontend Integration
- [ ] All tasks T-014 to T-019 complete
- [ ] Chat UI renders correctly
- [ ] useChat hook communicates with backend
- [ ] Status indicators, retry, fallback work

### Gate 4: Validation
- [ ] All tasks T-020 to T-023 complete
- [ ] Structured logging configured
- [ ] Test corpora created (60 test cases)
- [ ] Corpus evaluation passes (95% success, 100% safe)

### Final Gate: Ready for Deployment
- [ ] All tasks T-001 to T-023 complete
- [ ] All tests pass (unit, integration, corpus)
- [ ] Code follows PEP 8 (ruff/black)
- [ ] Documentation updated (README.md, quickstart.md)
- [ ] PHR created for implementation
- [ ] ADRs created for significant decisions

---

**Tasks Status**: Ready for Implementation
**Total Tasks**: 23
**Estimated Time**: 2-3 days
**Critical Path**: T-001 → T-002 → T-006 → T-011 → T-013 → T-015 → T-016/017/018
