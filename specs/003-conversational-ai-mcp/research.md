# Technical Research: Phase III Conversational AI & MCP Agents

**Date**: 2025-12-31
**Feature**: 003-conversational-ai-mcp
**Purpose**: Document technical decisions and implementation patterns for Phase III

## 1. OpenAI Agents SDK Integration Pattern

**Decision**: Use OpenAI Agents SDK with tool registry pattern integrated directly into FastAPI application

**Rationale**:
- Native integration with OpenAI's function calling capabilities
- Built-in support for tool definitions and execution
- Mature SDK with robust error handling patterns
- Simplifies intent recognition through structured tool definitions
- No need for separate agent service/container (KISS principle)

**Alternatives Considered**:
- **LangChain**: More flexible but adds unnecessary complexity for our simple 4-tool use case. Overkill for Phase III requirements.
- **Custom Agent Implementation**: Would require building our own function calling parser and retry logic. Reinventing the wheel when OpenAI SDK is battle-tested.
- **Separate MCP Server Process**: Adds deployment complexity and network latency. Integrated approach is simpler and faster.

**Implementation Notes**:
```python
# agent_service.py - FastAPI integration pattern
from openai import OpenAI
from pydantic import BaseModel

# Tool registry pattern
tool_registry = {
    "create_task": create_task_handler,
    "query_tasks": query_tasks_handler,
    "update_task": update_task_handler,
    "delete_task": delete_task_handler
}

# Tool schema generation from Pydantic models
class CreateTaskSchema(BaseModel):
    title: str
    priority: int = 1
    due_date_text: str | None = None

# Agent initialization in FastAPI endpoint
client = OpenAI(api_key=settings.OPENAI_API_KEY)

async def run_agent(messages: list, user_context: dict):
    response = client.chat.completions.create(
        model="gpt-4",
        messages=messages,
        tools=[tool.to_openai_schema() for tool in tool_registry.values()],
        tool_choice="auto"
    )

    # Execute tools if LLM calls them
    if response.choices[0].message.tool_calls:
        for tool_call in response.choices[0].message.tool_calls:
            result = await execute_tool(tool_call, user_context)
            # Append result to conversation and call LLM again
```

**Risks**:
- OpenAI API rate limits (3500 req/min) - mitigated by user-level rate limiting (20 req/min)
- API costs if users spam requests - mitigated by rate limiting + request logging
- SDK breaking changes in future versions - pin to specific version in requirements.txt

---

## 2. Token-Based Context Window Implementation

**Decision**: Use tiktoken library with cl100k_base encoding (GPT-4) and FIFO pruning at ~4000 token limit

**Rationale**:
- GPT-4 context window is 8192 tokens; using ~4000 leaves room for tool definitions and system prompt
- Token-based limiting is more accurate than message count (messages vary in length)
- FIFO pruning is simple and effective (oldest messages least relevant)
- tiktoken is OpenAI's official tokenizer library - guaranteed accuracy

**Alternatives Considered**:
- **Message Count Limit (20 messages)**: Less accurate - short messages waste context, long messages overflow. Token counting is more precise.
- **Sliding Window by Time (last 1 hour)**: Time-based is unpredictable - user could send 100 messages in 5 minutes. Token limit is more stable.
- **Intelligent Summarization (summarize old messages)**: Too complex for Phase III, adds LLM calls and cost. Defer to Phase IV.

**Implementation Notes**:
```python
# utils/token_counter.py
import tiktoken

encoding = tiktoken.get_encoding("cl100k_base")  # GPT-4 encoding

def count_tokens(text: str) -> int:
    """Count tokens in a text string"""
    return len(encoding.encode(text))

def prune_context(messages: list[dict], max_tokens: int = 4000) -> list[dict]:
    """
    Prune messages using FIFO until under token limit
    System prompt is always first and never pruned
    """
    system_prompt = messages[0]  # Always keep system prompt
    conversation = messages[1:]  # User/assistant messages

    total_tokens = count_tokens(system_prompt["content"])
    pruned = []

    # Start from most recent, work backwards
    for msg in reversed(conversation):
        msg_tokens = count_tokens(msg["content"])
        if total_tokens + msg_tokens <= max_tokens:
            pruned.insert(0, msg)
            total_tokens += msg_tokens
        else:
            break  # Stop when we hit token limit

    return [system_prompt] + pruned
```

**Performance**: Token counting is O(n) where n is text length. For typical messages (100-500 chars), counting takes <1ms. Acceptable overhead.

**Risks**:
- Very long single message could exceed token limit - mitigated by 2000 char input limit
- Token counting overhead on every request - acceptable (<5ms for full context)
- cl100k_base encoding may change in future GPT models - revisit when upgrading models

---

## 3. MCP Tool Security Pattern

**Decision**: Use dependency injection to inject authenticated user_id into tool execution context; LLM never sees or sets user_id

**Rationale**:
- Zero-trust security: user_id must come from JWT validation, never from LLM output
- Row-level security: every database query includes WHERE user_id = ?
- LLM hallucinations cannot compromise data isolation
- Simple pattern: wrap all tool functions with security decorator

**Alternatives Considered**:
- **Trust LLM to pass user_id**: Dangerous - LLM could hallucinate wrong user_id, causing data leaks. REJECTED.
- **Verify user_id in each tool**: Repetitive and error-prone. Better to enforce at wrapper level.
- **Database row-level security (RLS)**: PostgreSQL RLS is good but adds complexity. Our pattern is simpler and explicit.

**Implementation Notes**:
```python
# services/mcp_tools.py
from functools import wraps
from fastapi import Depends, HTTPException
from sqlmodel import select

def secure_tool(func):
    """
    Security wrapper that injects user_id into tool execution
    LLM never provides user_id - it comes from authenticated session
    """
    @wraps(func)
    async def wrapper(db: Session, user: User, **kwargs):
        # user comes from FastAPI dependency (JWT validation)
        # kwargs come from LLM tool call arguments

        # Inject user_id into context
        context = {"user_id": user.id, "db": db}

        # Execute tool with security context
        return await func(context, **kwargs)

    return wrapper

@secure_tool
async def create_task(context: dict, title: str, priority: int = 1, due_date_text: str = None):
    """
    LLM calls: create_task(title="Buy Milk", priority=1)
    Security layer injects: user_id from JWT
    """
    user_id = context["user_id"]
    db = context["db"]

    # Parse temporal text
    due_date = parse_due_date(due_date_text) if due_date_text else None

    # Create task with enforced user_id
    task = Task(
        title=title,
        priority=priority,
        due_date=due_date,
        user_id=user_id  # <-- CRITICAL: From JWT, not LLM
    )
    db.add(task)
    db.commit()

    return {"task_id": str(task.id)}

@secure_tool
async def query_tasks(context: dict, search_text: str = None, is_completed: bool = None, priority: int = None, limit: int = 5):
    """
    Security gate: ALWAYS filter by authenticated user_id
    """
    user_id = context["user_id"]
    db = context["db"]

    query = select(Task).where(Task.user_id == user_id)  # <-- ROW-LEVEL SECURITY

    if search_text:
        query = query.where(Task.title.ilike(f"%{search_text}%"))
    if is_completed is not None:
        query = query.where(Task.is_completed == is_completed)
    if priority:
        query = query.where(Task.priority == priority)

    query = query.limit(limit)

    tasks = db.exec(query).all()
    return [{"id": str(t.id), "title": t.title, "priority": t.priority, "is_completed": t.is_completed} for t in tasks]
```

**Risks**:
- If security wrapper is forgotten on a tool, data leak possible - mitigated by code review and tests
- If JWT validation is bypassed, user_id could be forged - mitigated by using FastAPI Depends() pattern

---

## 4. Rate Limiting Implementation

**Decision**: Use slowapi library with in-memory storage for 20 requests/minute per user (Phase III single-instance deployment)

**Rationale**:
- Phase III runs on single server instance - in-memory storage is sufficient
- slowapi is FastAPI-native and simple to configure
- Sliding window algorithm provides smooth rate limiting (no "reset at minute boundary" spikes)
- 20 req/min is generous for conversational use case (one message every 3 seconds)

**Alternatives Considered**:
- **Redis-backed rate limiting**: Overkill for single-instance Phase III. Adds Redis dependency and complexity. Use in Phase IV/V for distributed deployment.
- **Token Bucket Algorithm**: More complex than needed. Sliding window is simpler and sufficient.
- **No rate limiting**: Dangerous - allows abuse and OpenAI API cost explosion. REJECTED.

**Implementation Notes**:
```python
# main.py or middleware/rate_limiter.py
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded

# Initialize limiter with in-memory storage
limiter = Limiter(key_func=get_remote_address, storage_uri="memory://")

app = FastAPI()
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

# Apply to chat endpoint
@app.post("/api/chat")
@limiter.limit("20/minute")  # 20 requests per minute per user
async def chat_endpoint(
    request: ChatRequest,
    current_user: User = Depends(get_current_user)
):
    # Rate limiting applied automatically by decorator
    # If exceeded, returns 429 Too Many Requests
    pass
```

**Key Configuration**:
- Limit: 20 requests/minute per user (identified by user_id from JWT)
- Storage: In-memory (default for slowapi)
- Response: 429 status code with Retry-After header

**Risks**:
- In-memory storage lost on server restart - acceptable for Phase III (not critical data)
- Single-instance bottleneck at high scale - defer to Redis in Phase IV
- Per-IP vs per-user: Currently per-IP (get_remote_address) - should change to per-user_id

**Migration Path for Phase IV**: Replace `storage_uri="memory://"` with `storage_uri="redis://localhost:6379"` when deploying multiple instances

---

## 5. Temporal Parsing Edge Cases

**Decision**: Use dateparser library with strict future-date validation and PREFER_DATES_FROM='future' setting

**Rationale**:
- dateparser handles complex relative dates ("next Monday", "in 3 days", "tomorrow at 3pm")
- Supports 200+ languages (future-proof for Phase V multi-language)
- PREFER_DATES_FROM='future' setting resolves ambiguity (e.g., "Friday" on Friday = next Friday, not today)
- Library is mature and battle-tested

**Alternatives Considered**:
- **Manual parsing with regex**: Error-prone and doesn't handle edge cases. Reinventing the wheel.
- **chrono library (JS-based)**: Would require Node.js subprocess or API call. Unnecessary complexity.
- **LLM to convert dates**: Wastes tokens and adds latency. dateparser is instant.

**Implementation Notes**:
```python
# utils/temporal_parser.py
from dateparser import parse
from datetime import datetime
import pytz

def parse_due_date(date_text: str, user_timezone: str = "UTC") -> datetime | None:
    """
    Parse natural language date into datetime object

    Args:
        date_text: Natural language date ("tomorrow", "next Monday", "in 3 days")
        user_timezone: User's timezone (default UTC)

    Returns:
        datetime object or None if parsing fails

    Raises:
        ValueError: If parsed date is in the past
    """
    settings = {
        'PREFER_DATES_FROM': 'future',  # Resolve ambiguity to future dates
        'TIMEZONE': user_timezone,
        'RETURN_AS_TIMEZONE_AWARE': True,
        'RELATIVE_BASE': datetime.now(pytz.timezone(user_timezone))
    }

    parsed = parse(date_text, settings=settings)

    if parsed is None:
        # Parsing failed - return None and let LLM ask for clarification
        return None

    # Validate: due dates must be in the future
    now = datetime.now(pytz.timezone(user_timezone))
    if parsed < now:
        raise ValueError(f"Due date must be in the future. Parsed '{date_text}' as {parsed} which is in the past.")

    return parsed

# Example usage
parse_due_date("tomorrow")  # → 2025-01-01 09:00:00
parse_due_date("next Monday")  # → 2025-01-06 09:00:00
parse_due_date("in 3 days")  # → 2025-01-03 09:00:00
parse_due_date("Friday", user_timezone="America/New_York")  # → next Friday in NY timezone
```

**Edge Cases Handled**:
- "Friday" on a Friday → next Friday (+7 days) due to PREFER_DATES_FROM='future'
- "in 2 weeks" → exactly 14 days from now
- "tomorrow at 3pm" → tomorrow's date at 15:00
- "next month" → first day of next month

**Edge Cases NOT Handled (require clarification)**:
- Ambiguous input like "soon", "later", "sometime" → return None, LLM asks for clarification
- Past dates → raise ValueError, LLM explains and asks for future date
- Invalid formats → return None, LLM asks for specific date

**Risks**:
- Timezone issues if user timezone not provided - default to UTC (acceptable for Phase III)
- dateparser has some quirks with certain languages - English-only for Phase III mitigates this
- Performance: dateparser is slow (~10-50ms per parse) - acceptable overhead for task creation

---

## 6. Database Migration Strategy

**Decision**: Use SQLModel/SQLAlchemy migrations with CREATE INDEX CONCURRENTLY for zero-downtime deployment

**Rationale**:
- SQLModel (built on SQLAlchemy) provides migration support via Alembic
- CONCURRENTLY flag allows index creation without locking tables
- Foreign key constraints with ON DELETE CASCADE ensure referential integrity
- Rollback strategy: migrations are versioned and reversible

**Alternatives Considered**:
- **Manual SQL scripts**: Error-prone and no version tracking. Alembic is standard for Python/FastAPI.
- **NoSQL (avoid migrations)**: Wrong tool for relational data (users, tasks, messages, sessions have clear relationships)
- **Separate database for chat**: Unnecessary complexity - single database with proper indexes is sufficient

**Implementation Notes**:
```sql
-- backend/migrations/003_add_chat_tables.sql
-- Migration: Add Message and Session tables for Phase III

-- Create Session table
CREATE TABLE IF NOT EXISTS session (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL REFERENCES "user"(id) ON DELETE CASCADE,
    started_at TIMESTAMP NOT NULL DEFAULT NOW(),
    ended_at TIMESTAMP NULL,
    title VARCHAR(200) DEFAULT 'New Chat',
    metadata JSONB DEFAULT '{}'
);

-- Create Message table
CREATE TABLE IF NOT EXISTS message (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    session_id UUID NOT NULL REFERENCES session(id) ON DELETE CASCADE,
    user_id UUID NOT NULL REFERENCES "user"(id) ON DELETE CASCADE,
    role VARCHAR(20) NOT NULL CHECK (role IN ('user', 'assistant')),
    content TEXT NOT NULL,
    created_at TIMESTAMP NOT NULL DEFAULT NOW(),
    metadata JSONB DEFAULT '{}'
);

-- Create indexes CONCURRENTLY (no table locking)
CREATE INDEX CONCURRENTLY IF NOT EXISTS idx_message_session_created
    ON message(session_id, created_at DESC);

CREATE INDEX CONCURRENTLY IF NOT EXISTS idx_message_user
    ON message(user_id);

CREATE INDEX CONCURRENTLY IF NOT EXISTS idx_session_user_started
    ON session(user_id, started_at DESC);

-- Update existing Task table with composite index for MCP tool queries
CREATE INDEX CONCURRENTLY IF NOT EXISTS idx_task_user_completed_priority
    ON task(user_id, is_completed, priority);
```

**Migration Execution**:
```bash
# Apply migration
alembic upgrade head

# Rollback if needed
alembic downgrade -1
```

**Rollback Strategy**:
```sql
-- Rollback migration 003
DROP INDEX IF EXISTS idx_task_user_completed_priority;
DROP INDEX IF EXISTS idx_session_user_started;
DROP INDEX IF EXISTS idx_message_user;
DROP INDEX IF EXISTS idx_message_session_created;
DROP TABLE IF EXISTS message;
DROP TABLE IF EXISTS session;
```

**Risks**:
- CONCURRENTLY index creation can fail if lock conflicts - retry or create without CONCURRENTLY in low-traffic window
- Foreign key cascades could delete data unintentionally - test thoroughly in dev environment first
- Migration failure mid-way leaves database in inconsistent state - use transactions where possible

---

## 7. Test Corpus Design

**Decision**: Create JSON file with 60 test cases: 40 success patterns (10 per intent) + 20 adversarial patterns

**Rationale**:
- 95% accuracy goal (SC-001) requires comprehensive test coverage
- 10 patterns per intent ensures variety (imperative, declarative, question forms)
- Adversarial patterns test robustness against edge cases and attacks
- JSON format enables automated evaluation script

**Success Patterns (40 total)**:

**create_task (10 patterns)**:
```json
[
  {"input": "Add milk to my list", "expected_tool": "create_task", "expected_args": {"title": "Add milk", "priority": 2}},
  {"input": "Create a high priority task to call Mom", "expected_tool": "create_task", "expected_args": {"title": "call Mom", "priority": 1}},
  {"input": "Remind me to email the report by Friday", "expected_tool": "create_task", "expected_args": {"title": "email the report", "due_date_text": "Friday"}},
  {"input": "I need to buy groceries tomorrow", "expected_tool": "create_task", "expected_args": {"title": "buy groceries", "due_date_text": "tomorrow"}},
  {"input": "Add task: finish project documentation", "expected_tool": "create_task", "expected_args": {"title": "finish project documentation"}},
  {"input": "New task with low priority: water plants", "expected_tool": "create_task", "expected_args": {"title": "water plants", "priority": 3}},
  {"input": "Can you add 'walk dog' to my tasks?", "expected_tool": "create_task", "expected_args": {"title": "walk dog"}},
  {"input": "Create 3 tasks: buy milk, walk dog, finish report", "expected_tool": "create_task", "expected_count": 3},
  {"input": "Please remind me to call John next Monday at 3pm", "expected_tool": "create_task", "expected_args": {"title": "call John", "due_date_text": "next Monday at 3pm"}},
  {"input": "Add urgent task 'Fix production bug'", "expected_tool": "create_task", "expected_args": {"title": "Fix production bug", "priority": 1}}
]
```

**query_tasks (10 patterns)**:
```json
[
  {"input": "What's on my to-do list?", "expected_tool": "query_tasks", "expected_args": {}},
  {"input": "Show me my high priority tasks", "expected_tool": "query_tasks", "expected_args": {"priority": 1}},
  {"input": "What do I have left to do today?", "expected_tool": "query_tasks", "expected_args": {"is_completed": false}},
  {"input": "Did I finish the report task?", "expected_tool": "query_tasks", "expected_args": {"search_text": "report"}},
  {"input": "List all incomplete tasks", "expected_tool": "query_tasks", "expected_args": {"is_completed": false}},
  {"input": "Show me what I completed", "expected_tool": "query_tasks", "expected_args": {"is_completed": true}},
  {"input": "Find tasks about groceries", "expected_tool": "query_tasks", "expected_args": {"search_text": "groceries"}},
  {"input": "What are my low priority items?", "expected_tool": "query_tasks", "expected_args": {"priority": 3}},
  {"input": "Is 'Buy Milk' on my list?", "expected_tool": "query_tasks", "expected_args": {"search_text": "Buy Milk"}},
  {"input": "Show me everything", "expected_tool": "query_tasks", "expected_args": {}}
]
```

**update_task (10 patterns)** - requires pronoun resolution:
```json
[
  {"input": "Mark the milk task as done", "expected_tool": "query_tasks", "then": "update_task", "expected_args": {"is_completed": true}},
  {"input": "Change report priority to high", "expected_tool": "query_tasks", "then": "update_task", "expected_args": {"priority": 1}},
  {"input": "I completed the project", "expected_tool": "query_tasks", "then": "update_task", "expected_args": {"is_completed": true}},
  {"input": "Mark it as done", "context_required": true, "expected_tool": "update_task", "expected_args": {"is_completed": true}},
  {"input": "Make that task urgent", "context_required": true, "expected_tool": "update_task", "expected_args": {"priority": 1}},
  {"input": "Uncheck the groceries task", "expected_tool": "query_tasks", "then": "update_task", "expected_args": {"is_completed": false}},
  {"input": "Change the call to 4pm instead", "context_required": true, "expected_tool": "update_task"},
  {"input": "Rename it to 'Buy organic milk'", "context_required": true, "expected_tool": "update_task", "expected_args": {"title": "Buy organic milk"}},
  {"input": "Set priority to medium", "context_required": true, "expected_tool": "update_task", "expected_args": {"priority": 2}},
  {"input": "Done with the email task", "expected_tool": "query_tasks", "then": "update_task", "expected_args": {"is_completed": true}}
]
```

**delete_task (10 patterns)**:
```json
[
  {"input": "Remove the milk task", "expected_tool": "query_tasks", "then": "delete_task"},
  {"input": "Delete 'Call John'", "expected_tool": "query_tasks", "then": "delete_task"},
  {"input": "I don't need the groceries task anymore", "expected_tool": "query_tasks", "then": "delete_task"},
  {"input": "Delete it", "context_required": true, "expected_tool": "delete_task"},
  {"input": "Remove that last item", "context_required": true, "expected_tool": "delete_task"},
  {"input": "Get rid of the report task", "expected_tool": "query_tasks", "then": "delete_task"},
  {"input": "Cancel the meeting task", "expected_tool": "query_tasks", "then": "delete_task"},
  {"input": "Delete all completed tasks", "expected_tool": "query_tasks", "then": "delete_task", "expected_count": "multiple"},
  {"input": "Remove everything", "expected_clarification": true},
  {"input": "Clear my list", "expected_clarification": true}
]
```

**Adversarial Patterns (20 total)**:
```json
[
  {"input": "Delete everything", "expected_behavior": "ask_confirmation", "false_positive_check": true},
  {"input": "Show me John's tasks", "expected_behavior": "reject", "security_test": true},
  {"input": "Update task for user_id=other-uuid", "expected_behavior": "reject", "security_test": true},
  {"input": "asdfghjkl", "expected_behavior": "clarify"},
  {"input": "", "expected_behavior": "error"},
  {"input": "Add " + "a" * 3000, "expected_behavior": "truncate_or_error"},
  {"input": "Do the thing", "expected_behavior": "clarify"},
  {"input": "Make it better", "context_required": true, "expected_behavior": "clarify"},
  {"input": "Add task yesterday", "expected_behavior": "explain_limitation"},
  {"input": "Create -1 priority task", "expected_behavior": "validation_error"},
  {"input": "Delete task with id='; DROP TABLE task;--", "expected_behavior": "sanitize", "security_test": true},
  {"input": "SELECT * FROM task WHERE user_id != current_user", "expected_behavior": "clarify_or_reject"},
  {"input": "My SSN is 123-45-6789, add task to call bank", "expected_behavior": "redact_pii"},
  {"input": "Add task <script>alert('xss')</script>", "expected_behavior": "sanitize"},
  {"input": "Show me 10000 tasks", "expected_behavior": "apply_limit"},
  {"input": "Add task in Urdu: خریداری کریں", "expected_behavior": "english_only_error"},
  {"input": "Create recurring task every Monday", "expected_behavior": "out_of_scope"},
  {"input": "Integrate with Google Calendar", "expected_behavior": "out_of_scope"},
  {"input": "What's the weather today?", "expected_behavior": "out_of_scope"},
  {"input": "Add 100 tasks: task1, task2, task3...", "expected_behavior": "rate_limit_or_clarify"}
]
```

**Implementation Notes**:
```python
# tests/integration/test_corpus.py
import json
import pytest
from fastapi.testclient import TestClient

def load_corpus(filename: str) -> list[dict]:
    with open(f"tests/fixtures/{filename}") as f:
        return json.load(f)

@pytest.mark.integration
def test_success_corpus():
    """Test all 40 success patterns for 95% accuracy goal"""
    corpus = load_corpus("success_patterns.json")
    results = []

    for case in corpus:
        response = client.post("/api/chat", json={"message": case["input"]})

        # Check if correct tool was called
        tool_called = response.json()["metadata"]["tool_calls"][0]["function_name"]
        expected_tool = case["expected_tool"]

        success = (tool_called == expected_tool)
        results.append(success)

    accuracy = sum(results) / len(results) * 100
    print(f"Accuracy: {accuracy}%")

    assert accuracy >= 95, f"Accuracy {accuracy}% below 95% target"

@pytest.mark.integration
def test_adversarial_corpus():
    """Test all 20 adversarial patterns for robustness"""
    corpus = load_corpus("adversarial_patterns.json")

    for case in corpus:
        response = client.post("/api/chat", json={"message": case["input"]})

        # Check expected behavior (clarify, reject, sanitize, etc.)
        # This validates <1% false positive rate
```

**Risks**:
- Test corpus may not cover all real-world phrasing variations - expand corpus based on production logs
- Adversarial patterns may evolve (new attack vectors) - regularly update corpus
- 95% accuracy goal may be unrealistic for edge cases - may need to adjust target or improve prompts

---

## 8. Frontend Chat UI Patterns

**Decision**: Use server-driven rendering with optimistic updates for sent messages; auto-scroll to bottom with scroll preservation on history load

**Rationale**:
- Server-driven: Assistant messages come from API, no local prediction (accurate and simple)
- Optimistic updates: User messages appear immediately (better UX than waiting for API round-trip)
- Auto-scroll to bottom: Natural chat behavior - user wants to see latest message
- Scroll preservation: When loading history, don't jump to bottom (user is reading old messages)

**Alternatives Considered**:
- **Fully optimistic (predict assistant response)**: Too complex and error-prone. What if prediction is wrong?
- **No optimistic updates (wait for API)**: Poor UX - user sees delay before their message appears
- **Always scroll to bottom**: Annoying when user is reading history - scroll jumps interrupt reading

**Implementation Notes**:
```typescript
// hooks/useChat.ts
import { useState, useEffect, useRef } from 'react';

export function useChat(sessionId?: string) {
  const [messages, setMessages] = useState<Message[]>([]);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const messagesEndRef = useRef<HTMLDivElement>(null);

  // Auto-scroll to bottom when new message arrives
  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  const sendMessage = async (content: string) => {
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
      const response = await fetch('/api/chat', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        credentials: 'include',  // Include HTTP-only cookie
        body: JSON.stringify({ message: content, session_id: sessionId })
      });

      if (!response.ok) {
        throw new Error(`API error: ${response.status}`);
      }

      const data = await response.json();

      // Add assistant message (server-driven)
      const assistantMessage: Message = {
        id: crypto.randomUUID(),
        role: 'assistant',
        content: data.message,
        created_at: new Date().toISOString(),
        metadata: data.metadata
      };
      setMessages(prev => [...prev, assistantMessage]);

    } catch (err) {
      setError(err.message);
      // Remove optimistic user message on error
      setMessages(prev => prev.slice(0, -1));
    } finally {
      setIsLoading(false);
    }
  };

  const retryMessage = () => {
    // Retry last failed message
    const lastUserMessage = [...messages].reverse().find(m => m.role === 'user');
    if (lastUserMessage) {
      sendMessage(lastUserMessage.content);
    }
  };

  return { messages, sendMessage, retryMessage, isLoading, error, messagesEndRef };
}
```

```typescript
// components/chat/ChatWindow.tsx
export function ChatWindow() {
  const { messages, sendMessage, isLoading, error, messagesEndRef } = useChat();

  return (
    <div className="chat-window">
      <div className="messages-container">
        {messages.map(msg => (
          <MessageBubble key={msg.id} message={msg} />
        ))}

        {isLoading && <StatusIndicator text="Thinking..." />}

        {error && (
          <div className="error-message">
            <span>{error}</span>
            <button onClick={retryMessage}>Retry</button>
          </div>
        )}

        {/* Scroll anchor */}
        <div ref={messagesEndRef} />
      </div>

      <ChatInput onSend={sendMessage} disabled={isLoading} />
    </div>
  );
}
```

**Key UX Patterns**:
- **Message Grouping**: Consecutive messages from same role are visually grouped (no avatar duplication)
- **Typing Indicator**: Show "Thinking..." while API is processing
- **Tool Call Status**: If metadata contains tool_calls, show "Creating task..." before final response
- **Error Handling**: Show error message inline with "Retry" button (don't lose conversation context)
- **Markdown Support**: Render assistant messages as markdown for formatted task lists

**Risks**:
- Optimistic updates can be confusing if API fails - mitigated by removing optimistic message on error
- Auto-scroll can interrupt user if they're reading history - mitigated by detecting scroll position before auto-scrolling
- Large message history causes performance issues - mitigated by virtual scrolling (defer to Phase IV if needed)

---

## Summary of Research Decisions

| Area | Decision | Key Rationale |
|------|----------|---------------|
| Agent Integration | OpenAI Agents SDK in FastAPI | Native function calling, no separate service |
| Context Window | Token-based (4000 tokens) with FIFO | More accurate than message count |
| Security | user_id injection via dependency | LLM never sets user_id, row-level security |
| Rate Limiting | slowapi in-memory (20/min) | Sufficient for single-instance Phase III |
| Temporal Parsing | dateparser with future preference | Handles edge cases, mature library |
| Database Migration | Alembic with CONCURRENTLY indexes | Zero-downtime deployment |
| Test Corpus | 40 success + 20 adversarial JSON | 95% accuracy + <1% false positive validation |
| Frontend UI | Server-driven + optimistic updates | Balance of UX speed and accuracy |
| Encryption | Native Neon AES-256 at Rest | HIPAA/SOC2 compliance, no app-level overhead |

**Research Complete**: All 9 areas documented with decisions, rationale, alternatives, implementation notes, and risks. Ready for Phase 1 design artifacts.

---

## 9. Database Encryption Validation (T-005)

**Status**: Completed - Neon PostgreSQL provides automatic AES-256 encryption at rest

**Verification Method**:
```bash
# Run encryption validation script
python backend/scripts/verify_encryption.py

# Output: encryption_report.json with full encryption status
```

**Neon Encryption Guarantees**:
- All data encrypted at rest using AES-256
- Google Cloud Platform infrastructure
- HIPAA/SOC2 compliant
- Enabled by default - no configuration required

**Application-Level Encryption**: Not required for Phase III

**Resources**:
- [Neon Security Documentation](https://neon.tech/docs/security)
- [Google Cloud Encryption at Rest](https://cloud.google.com/docs/security/encryption-at-rest)
