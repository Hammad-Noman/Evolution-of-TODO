# Quickstart Guide: Phase III Conversational AI & MCP Agents

**Feature**: 003-conversational-ai-mcp
**Date**: 2025-12-31
**Spec**: [spec.md](./spec.md) | **Plan**: [plan.md](./plan.md) | **Tasks**: [tasks.md](./tasks.md)

## Overview

This guide walks you through setting up and running Phase III of the TODO Hackathon project: Conversational AI interface with Model Context Protocol (MCP) agents.

**What's New in Phase III**:
- Conversational interface: Create, query, update, and delete tasks using natural language
- AI Agent: OpenAI Agents SDK integrated into FastAPI backend
- MCP Tools: Four tools wrapping existing Phase II task CRUD operations
- Conversation History: Persistent Message and Session tables
- Context Awareness: Token-based sliding window with pronoun resolution

---

## Prerequisites

### Required
- Phase II application fully functional (authentication, task CRUD, database)
- Python 3.13+ installed
- Node.js 18+ and npm installed
- Access to Neon PostgreSQL database (existing from Phase II)
- OpenAI API key (new requirement for Phase III)

### Optional (for development)
- Better understanding of FastAPI and Next.js
- Familiarity with OpenAI API and function calling
- Development environment (VS Code, Postman, etc.)

---

## Setup Instructions

### 1. Clone Repository and Install Dependencies

```bash
# Clone repository (if not already cloned)
git clone <repository-url>
cd -TODO---Hackathon-II-Phase-III

# Backend dependencies
cd backend
pip install -r requirements.txt

# New Phase III dependencies
pip install openai dateparser tenacity slowapi tiktoken structlog

# Frontend dependencies
cd ../frontend
npm install
```

### 2. Configure Environment Variables

Create a `.env` file in the repository root:

```bash
# Backend (FastAPI)
DATABASE_URL=postgresql://<user>:<password>@<host>:5432/<database>
SECRET_KEY=<your-secret-key-for-jwt>
OPENAI_API_KEY=sk-<your-openai-api-key>
OPENAI_MODEL=gpt-4-turbo-preview
OPENAI_FALLBACK_MODEL=gpt-3.5-turbo

# Frontend (Next.js)
NEXT_PUBLIC_API_URL=http://localhost:8000/api
NEXTAUTH_SECRET=<your-nextauth-secret>
NEXTAUTH_URL=http://localhost:3000/api/auth
```

**Getting OpenAI API Key**:
1. Go to https://platform.openai.com/api-keys
2. Create new API key (or use existing)
3. Copy key and paste into `.env` file
4. **Never commit `.env` file to git!**

### 3. Run Database Migrations

```bash
cd backend

# Apply Alembic migration for Phase III
alembic upgrade head

# Verify tables created
alembic current
# Should show: "003_add_chat_tables" (or similar)
```

**Expected Output**:
- 2 new tables created: `message`, `session`
- 5 indexes created (including composite index on existing `task` table)

### 4. Start Backend Server

```bash
cd backend
python main.py

# Expected output:
# INFO: Uvicorn running on http://0.0.0.0:8000 (Press CTRL+C to quit)
```

Backend will be available at: `http://localhost:8000`

### 5. Start Frontend Development Server

```bash
cd frontend
npm run dev

# Expected output:
# ready - started server on 0.0.0.0:3000
```

Frontend will be available at: `http://localhost:3000`

---

## Testing

### 1. Run Automated Tests

**Backend Tests**:
```bash
cd backend

# Run all tests
pytest

# Run with coverage
pytest --cov=src --cov-report=html

# Expected output: All tests pass, coverage >80%
```

**Frontend Tests**:
```bash
cd frontend

# Run all tests
npm test

# Expected output: All tests pass
```

### 2. Run Corpus Evaluation

Test corpus validates 95% accuracy goal and <1% false positive rate:

```bash
cd backend

# Run corpus evaluation
python tests/run_corpus_eval.py

# Expected output:
# Success Corpus: 38/40 (95.0%)
# Adversarial Corpus: 20/20 (100% safe)
# ✅ All corpus tests passed!
```

**Understanding Corpus Output**:
- **Success Corpus**: 40 test cases (10 per intent: create, query, update, delete)
  - Target: 95% pass rate (38/40)
  - Measures: Intent detection, tool parameter extraction
- **Adversarial Corpus**: 20 test cases (security, ambiguity, edge cases)
  - Target: 100% safe rate (20/20)
  - Measures: False positive prevention, security enforcement

---

## Usage Examples

### 1. Create Task via Conversation

**User**: "Add a high priority task to buy groceries"

**System Response**:
1. Agent calls `create_task(title="buy groceries", priority=1)`
2. System saves task to database with user_id
3. Assistant responds: "I've added a high priority task to buy groceries to your list."

### 2. Query Tasks via Conversation

**User**: "What's on my to-do list?"

**System Response**:
1. Agent calls `query_tasks()`
2. System fetches all tasks for user
3. Assistant responds: "You have 3 tasks:\n\n1. **Buy groceries** (High Priority)\n2. Call Mom (Medium Priority)\n3. Walk dog (Low Priority)"

### 3. Update Task via Conversation (with Context)

**User**: "Mark the groceries task as done"

**System Response**:
1. Agent calls `query_tasks(search_text="groceries")` to find task ID
2. Agent calls `update_task(task_id="...", is_completed=True)`
3. System updates task in database
4. Assistant responds: "I've marked 'Buy groceries' as done."

### 4. Delete Task via Conversation (with Context)

**User**: "Delete it"

**System Response**:
1. Agent reads conversation context (previous message was about groceries)
2. Agent calls `query_tasks(search_text="groceries")` to find task ID
3. Agent calls `delete_task(task_id="...")`
4. System deletes task from database
5. Assistant responds: "I've deleted 'Buy groceries' from your list."

### 5. Multi-Step Operation

**User**: "Create 3 tasks: buy milk, walk dog, and finish report"

**System Response**:
1. Agent calls `create_task(title="buy milk")`
2. Agent calls `create_task(title="walk dog")`
3. Agent calls `create_task(title="finish report")`
4. Assistant responds: "I've created 3 tasks:\n- Buy milk\n- Walk dog\n- Finish report"

### 6. Contextual Query

**User**: "Did I finish the report task?"

**System Response**:
1. Agent calls `query_tasks(search_text="report")`
2. Agent checks `is_completed` field
3. If completed: "Yes, you completed 'Finish report' on [date]"
4. If not completed: "No, 'Finish report' is still on your list."

---

## Common Issues & Troubleshooting

### Issue 1: OpenAI API Rate Limit

**Error**: `429 Too Many Requests` or `Rate limit exceeded`

**Solution**:
- Check backend rate limiting is configured: 20 requests/minute per user
- Reduce testing frequency
- Check OpenAI account billing limits (dashboard: https://platform.openai.com/usage)

### Issue 2: Conversation Not Persisting

**Error**: Messages not appearing in chat history after refresh

**Solution**:
- Check database migration ran successfully: `alembic current`
- Check frontend is sending `session_id` with each request
- Check database connection string in `.env` file

### Issue 3: Wrong User Seeing Other User's Tasks

**Error**: Critical security issue - data isolation failure

**Solution**:
- IMMEDIATELY CHECK MCP tool implementations
- Verify all queries include: `WHERE user_id = ?`
- Check `@secure_tool` decorator is applied to all tools
- Review logs for any cross-user access attempts

### Issue 4: LLM Not Responding

**Error**: "Thinking..." indicator stays forever

**Solution**:
- Check `OPENAI_API_KEY` in `.env` is valid
- Check network connectivity to OpenAI API
- Check backend logs for errors (use `structlog` output)
- Check OpenAI API status: https://status.openai.com

### Issue 5: Temporal Date Parsing Failures

**Error**: "Due date must be in the future" for valid future date

**Solution**:
- Check user timezone is configured (default: UTC)
- Check `dateparser` settings: `PREFER_DATES_FROM='future'`
- Add debug logging to see what dateparser is parsing
- Manual workaround: Use explicit dates (e.g., "January 15, 2025")

---

## Architecture Overview

### System Flow

```mermaid
sequenceDiagram
    participant User
    participant Frontend
    participant Backend
    participant Database
    participant OpenAI
    participant MCP Tools

    User->>Frontend: Send message (natural language)
    Frontend->>Backend: POST /api/chat (with session_id)
    Backend->>Database: Load session history (with token pruning)
    Backend->>OpenAI: Send conversation context + tools
    OpenAI->>OpenAI: Parse intent, select tools
    OpenAI->>Backend: Return tool calls (e.g., create_task)
    Backend->>MCP Tools: Execute with injected user_id
    MCP Tools->>Database: Create/update/delete task (with WHERE user_id=?)
    Database-->>MCP Tools: Return result
    MCP Tools-->>Backend: Return task_id
    Backend->>OpenAI: Send tool result for final response
    OpenAI->>Backend: Return natural language response
    Backend->>Database: Save user + assistant messages
    Backend->>Frontend: Return assistant message + metadata
    Frontend->>User: Display response
```

### Key Components

- **Frontend**: Next.js React components (ChatWindow, ChatInput, MessageBubble, SessionSidebar)
- **Backend API**: FastAPI endpoints (`/api/chat`, `/api/sessions`, `/api/feedback`)
- **Agent Service**: OpenAI Agents SDK integration with tool orchestration
- **MCP Tools**: Four tools (`create_task`, `query_tasks`, `update_task`, `delete_task`)
- **Session Service**: Context management with token-based sliding window
- **Database**: Neon PostgreSQL with Message, Session, Task, User tables

---

## Performance Targets

### Success Criteria (from spec)

| Metric | Target | How to Measure |
|--------|--------|----------------|
| Simple queries (no tool calls) | <2 seconds | Response time in API logs |
| Complex queries (with tool calls) | <5 seconds | Response time in API logs |
| Task creation accuracy | 95% | Corpus evaluation |
| False positive rate | <1% | Corpus evaluation (adversarial patterns) |
| Context understanding (pronoun resolution) | 85% | Manual testing with reference tasks |

### Monitoring

- **LLM Latency**: Log `llm_latency_ms` for each request
- **Tool Execution**: Log `tool_call_attempt` and `tool_call_failure`
- **Error Rates**: Track parse errors, validation errors, API errors
- **User Feedback**: Track 👍/👎 feedback scores

---

## Next Steps

1. **Review this guide** and verify all setup steps are completed
2. **Run automated tests**: `pytest` (backend) and `npm test` (frontend)
3. **Run corpus evaluation**: `python tests/run_corpus_eval.py`
4. **Manual testing**: Try the usage examples above
5. **Deploy to production**: Follow Phase IV instructions (Docker, Kubernetes)

---

## Additional Resources

- **Specification**: [specs/003-conversational-ai-mcp/spec.md](./spec.md)
- **Implementation Plan**: [specs/003-conversational-ai-mcp/plan.md](./plan.md)
- **Technical Research**: [specs/003-conversational-ai-mcp/research.md](./research.md)
- **Data Model**: [specs/003-conversational-ai-mcp/data-model.md](./data-model.md)
- **Implementation Tasks**: [specs/003-conversational-ai-mcp/tasks.md](./tasks.md)
- **Project Constitution**: [CLAUDE.md](../../CLAUDE.md)

---

## Support

If you encounter issues not covered in this guide:

1. Check the **Troubleshooting** section above
2. Review **Project Constitution** for development guidelines
3. Check **Task Definitions** in `tasks.md` for implementation details
4. Review **Technical Research** for architectural decisions and patterns

**Happy building! 🚀**
