# Data Model: Conversational AI & MCP Agents

**Feature**: 003-conversational-ai-mcp
**Date**: 2025-12-31
**Spec**: [spec.md](./spec.md) | **Plan**: [plan.md](./plan.md)

## Overview

Phase III extends the Phase II data model with two new entities (`Message` and `Session`) for persistent conversation history. The existing `Task` and `User` entities remain unchanged, with new relationships to Message and Session.

## Entity Definitions

### 1. Message (NEW)

**Purpose**: Represents a single message in a conversation between the user and AI assistant.

**Table**: `message`

**Fields**:

| Field | Type | Constraints | Default | Description |
|-------|------|-------------|---------|-------------|
| `id` | UUID | PRIMARY KEY | `gen_random_uuid()` | Unique identifier for the message |
| `session_id` | UUID | NOT NULL, FOREIGN KEY | - | Groups messages into a specific conversation thread |
| `user_id` | UUID | NOT NULL, FOREIGN KEY | - | Links the message to the authenticated user |
| `role` | VARCHAR(20) | NOT NULL, CHECK (role IN ('user', 'assistant')) | - | Identifies the speaker: 'user' or 'assistant' |
| `content` | TEXT | NOT NULL | - | The text body of the message (actual conversation content) |
| `created_at` | TIMESTAMP | NOT NULL | `NOW()` | Used for chronological sorting and context window pruning |
| `metadata` | JSONB | DEFAULT '{}' | `{'tool_calls': [], 'tool_results': [], 'token_count': int}` | Stores technical details (tool calls, results, token counts) - not shown to end-user |

**Relationships**:
- `belongs_to`: `Session` (many-to-one: many messages → one session)
- `belongs_to`: `User` (many-to-one: many messages → one user)

**Validation Rules**:
- `role` must be exactly 'user' or 'assistant'
- `content` cannot be empty or whitespace-only
- `session_id` must reference an existing Session
- `user_id` must reference an existing User

**Immutability**: Messages are immutable once created (no UPDATE operations allowed on Message table).

---

### 2. Session (NEW)

**Purpose**: Represents a conversation thread grouping related messages for context management.

**Table**: `session`

**Fields**:

| Field | Type | Constraints | Default | Description |
|-------|------|-------------|---------|-------------|
| `id` | UUID | PRIMARY KEY | `gen_random_uuid()` | Unique identifier for the session |
| `user_id` | UUID | NOT NULL, FOREIGN KEY | - | Links the session to the authenticated user |
| `started_at` | TIMESTAMP | NOT NULL | `NOW()` | The time the first message in the session was sent |
| `ended_at` | TIMESTAMP | NULL | NULL | Can be used to mark sessions closed (optional, primarily for analytics) |
| `title` | VARCHAR(200) | NOT NULL | First 50 chars of first message | Human-readable summary of the conversation (e.g., "Tasks for next week") |
| `metadata` | JSONB | DEFAULT '{}' | `{'model_version': 'gpt-4-turbo-preview', 'turn_count': 5}` | Stores advanced configuration and analytics data |

**Relationships**:
- `has_many`: `Message` (one-to-many: one session → many messages)
- `belongs_to`: `User` (many-to-one: many sessions → one user)

**State Transitions**:
- **Created**: Session is initialized when first message is received
- **Active**: Session is active if latest message < 24 hours ago (determined at retrieval time, not stored in `ended_at`)
- **Ended (Optional)**: Can be marked as ended via `ended_at` timestamp, but primary end mechanism is timeout

**Session Lifecycle**:
1. User sends first message → New Session created with `title` = first 50 chars of message
2. User continues conversation → Messages added to Session
3. User navigates away → Session persists in database
4. User returns (after > 24 hours) → Session considered "ended" by timeout logic
5. User clicks "Start New Chat" → New Session created, old sessions remain accessible in history

---

### 3. Task (EXISTING from Phase II)

**Purpose**: Represents a user's to-do item. Now accessible through conversational interface via MCP tools.

**Table**: `task` (unchanged from Phase II)

**Fields** (existing, no changes):

| Field | Type | Constraints | Default | Description |
|-------|------|-------------|---------|-------------|
| `id` | UUID | PRIMARY KEY | - | Unique identifier |
| `user_id` | UUID | NOT NULL, FOREIGN KEY | - | User who owns the task (security critical) |
| `title` | VARCHAR(200) | NOT NULL | - | Task title |
| `description` | TEXT | NULL | NULL | Optional description |
| `priority` | INTEGER | NOT NULL, CHECK (priority IN (1, 2, 3)) | 2 | 1=High, 2=Medium, 3=Low |
| `is_completed` | BOOLEAN | NOT NULL | FALSE | Task completion status |
| `created_at` | TIMESTAMP | NOT NULL | NOW() | Task creation time |
| `updated_at` | TIMESTAMP | NULL | NULL | Last update time |
| `due_date` | TIMESTAMP | NULL | NULL | Optional due date (parsed from natural language) |

**Relationships**:
- `belongs_to`: `User` (many-to-one: many tasks → one user)

**Validation Rules** (existing):
- `priority` must be 1, 2, or 3
- `title` cannot be empty
- `user_id` must reference existing User

**Access Pattern**:
- **Phase II**: Accessed via REST API endpoints (GET/POST/PUT/DELETE /api/tasks)
- **Phase III**: Accessed via MCP tools (`create_task`, `query_tasks`, `update_task`, `delete_task`)
- **Security**: All queries include `WHERE user_id = ?` for row-level data isolation

---

### 4. User (EXISTING from Phase II)

**Purpose**: Represents an authenticated user. Now has relationships to Messages and Sessions.

**Table**: `user` (unchanged from Phase II)

**Fields** (existing, no changes):

| Field | Type | Constraints | Default | Description |
|-------|------|-------------|---------|-------------|
| `id` | UUID | PRIMARY KEY | - | Unique identifier |
| `email` | VARCHAR(255) | NOT NULL, UNIQUE | - | User's email address |
| `password_hash` | VARCHAR(255) | NOT NULL | - | Bcrypt hashed password |
| `created_at` | TIMESTAMP | NOT NULL | NOW() | Account creation time |

**Relationships**:
- `has_many`: `Task` (one-to-many: one user → many tasks)
- `has_many`: `Message` (one-to-many: one user → many messages) - NEW in Phase III
- `has_many`: `Session` (one-to-many: one user → many sessions) - NEW in Phase III

---

## Entity Relationship Diagram

```mermaid
erDiagram
    User ||--o{ Task : "owns"
    User ||--o{ Message : "sends"
    User ||--o{ Session : "starts"
    Session ||--|{ Message : "contains"

    User {
        UUID id PK
        VARCHAR(255) email UNIQUE
        VARCHAR(255) password_hash
        TIMESTAMP created_at
    }

    Task {
        UUID id PK
        UUID user_id FK
        VARCHAR(200) title
        TEXT description
        INT priority CHECK(1-3)
        BOOLEAN is_completed
        TIMESTAMP created_at
        TIMESTAMP updated_at
        TIMESTAMP due_date
    }

    Session {
        UUID id PK
        UUID user_id FK
        TIMESTAMP started_at
        TIMESTAMP ended_at NULL
        VARCHAR(200) title
        JSONB metadata
    }

    Message {
        UUID id PK
        UUID session_id FK
        UUID user_id FK
        VARCHAR(20) role CHECK('user','assistant')
        TEXT content
        TIMESTAMP created_at
        JSONB metadata
    }
```

## Database Schema

### SQL Definitions

**Session Table**:
```sql
CREATE TABLE IF NOT EXISTS session (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL REFERENCES "user"(id) ON DELETE CASCADE,
    started_at TIMESTAMP NOT NULL DEFAULT NOW(),
    ended_at TIMESTAMP NULL,
    title VARCHAR(200) NOT NULL DEFAULT 'New Chat',
    metadata JSONB DEFAULT '{}'
);
```

**Message Table**:
```sql
CREATE TABLE IF NOT EXISTS message (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    session_id UUID NOT NULL REFERENCES session(id) ON DELETE CASCADE,
    user_id UUID NOT NULL REFERENCES "user"(id) ON DELETE CASCADE,
    role VARCHAR(20) NOT NULL CHECK (role IN ('user', 'assistant')),
    content TEXT NOT NULL,
    created_at TIMESTAMP NOT NULL DEFAULT NOW(),
    metadata JSONB DEFAULT '{}'
);
```

**Foreign Key Constraints**:
- `session.user_id` → `user.id` with `ON DELETE CASCADE`
- `message.session_id` → `session.id` with `ON DELETE CASCADE`
- `message.user_id` → `user.id` with `ON DELETE CASCADE`

**Cascading Behavior**:
- When User is deleted: All Sessions, Messages, and Tasks are automatically deleted
- When Session is deleted: All Messages in that session are automatically deleted

---

## Performance Indexes

### Critical Indexes for Phase III

**1. Context Retrieval (Most Critical)**:
```sql
CREATE INDEX CONCURRENTLY IF NOT EXISTS idx_message_session_created
    ON message(session_id, created_at DESC);
```
- **Purpose**: Optimize fetching last N messages for context window
- **Query**: `SELECT * FROM message WHERE session_id = ? ORDER BY created_at DESC LIMIT 20`
- **Expected Performance**: <50ms

**2. Security & Multi-User Isolation**:
```sql
CREATE INDEX CONCURRENTLY IF NOT EXISTS idx_session_user_started
    ON session(user_id, started_at DESC);
```
- **Purpose**: Optimize fetching recent sessions for history sidebar
- **Query**: `SELECT * FROM session WHERE user_id = ? ORDER BY started_at DESC LIMIT 10`
- **Expected Performance**: <30ms

**3. Foreign Key Performance**:
```sql
CREATE INDEX CONCURRENTLY IF NOT EXISTS idx_message_user
    ON message(user_id);
```
- **Purpose**: Optimize user-specific message searches
- **Query**: `SELECT * FROM message WHERE user_id = ?`
- **Expected Performance**: <20ms

```sql
CREATE INDEX CONCURRENTLY IF NOT EXISTS idx_task_user
    ON task(user_id);
```
- **Purpose**: Optimize user-specific task queries
- **Query**: `SELECT * FROM task WHERE user_id = ?`
- **Expected Performance**: <20ms

**4. MCP Tool Optimization**:
```sql
CREATE INDEX CONCURRENTLY IF NOT EXISTS idx_task_user_completed_priority
    ON task(user_id, is_completed, priority);
```
- **Purpose**: Optimize `query_tasks` MCP tool with common filters
- **Query**: `SELECT * FROM task WHERE user_id = ? AND is_completed = ? ORDER BY priority`
- **Expected Performance**: <40ms

### Index Strategy Rationale

- **CONCURRENTLY**: Allows index creation without locking tables (zero downtime deployment)
- **Composite indexes**: (user_id, created_at) cover most common query patterns
- **Foreign key indexes**: Improve join performance for cascading deletes

---

## Data Access Patterns

### MCP Tool Access (New in Phase III)

**Row-Level Security**: All MCP tool queries include `WHERE user_id = ?`

```python
# Example: query_tasks tool implementation
query = select(Task).where(Task.user_id == user_id)  # ALWAYS filter by user_id
if search_text:
    query = query.where(Task.title.ilike(f"%{search_text}%"))
if is_completed is not None:
    query = query.where(Task.is_completed == is_completed)
if priority:
    query = query.where(Task.priority == priority)

tasks = db.exec(query).all()
```

**Security Guarantee**: Zero-trust architecture where `user_id` is injected by backend dependencies (JWT validation), never provided by LLM.

---

## Migration Strategy

**Alembic Migration** (Task T-001 in tasks.md):

1. Create new tables (Session, Message)
2. Create new indexes
3. Add composite index to existing Task table (`idx_task_user_completed_priority`)
4. Test migration on development database
5. Rollback script available if migration fails

**Zero Downtime**:
- Use `CREATE INDEX CONCURRENTLY` for index creation
- New tables don't affect existing queries
- Composite indexes added after tables are created

---

## Data Integrity

### Constraints

**Foreign Keys**:
- All relationships enforced at database level
- `ON DELETE CASCADE` for automatic cleanup

**Check Constraints**:
- `message.role`: Must be 'user' or 'assistant'
- `task.priority`: Must be 1, 2, or 3

**Referential Integrity**:
- Cannot create Message with non-existent Session
- Cannot create Message with non-existent User
- Cannot create Session with non-existent User

### Cascade Behavior

- **User deleted**: All Sessions, Messages, and Tasks deleted automatically
- **Session deleted**: All Messages in that session deleted automatically

---

## Summary

**New Entities**: 2 (Message, Session)
**Existing Entities**: 2 (Task, User) - unchanged
**New Relationships**: 4 (User→Message, User→Session, Session→Message, existing User→Task)
**New Indexes**: 5 composite indexes optimized for Phase III queries
**Security**: Row-level data isolation via `user_id` injection in all MCP tools
**Performance**: All indexes tuned for <100ms query latency

**Status**: Ready for Implementation
