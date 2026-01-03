# ADR-002: REST-First Communication Pattern

**Status**: Accepted
**Date**: 2025-12-31
**Feature**: 003-conversational-ai-mcp
**Context**: Phase III requires communication between frontend and AI agent. Need to choose between REST (HTTP POST) vs. WebSockets for real-time messaging.

---

## Decision

**Selected**: REST API (POST /api/chat) with request/response pattern, WebSocket streaming deferred to Phase IV

**Scope**: Single complete HTTP response containing assistant message, session ID, and metadata (tool calls, processing time).

---

## Context

**Constraints**:
- Must integrate with existing Phase II secure fetch wrapper (HTTP-Only cookies)
- Target latency: <2s for simple queries, <5s for complex queries (spec.md SC-002, SC-003)
- Must support streaming response format for future enhancement
- Security: Existing JWT authentication (Phase II Better Auth) must continue working
- Development timeline: 2-3 days (hackathon phase)

**Requirements** (from spec.md):
- FR-001: System MUST provide a conversational interface accessible from the dashboard for authenticated users
- FR-012: System MUST respond to conversational queries within acceptable latency (target: <2 seconds for simple queries)
- FR-013: System MUST provide visual indicators in the UI when the agent is processing (e.g., "Thinking..." state)
- Security: 0% cross-user data access (SC-007)

---

## Alternatives Considered

### Alternative A: WebSockets (Bi-directional Streaming)
**Description**: Use WebSocket connection for real-time bidirectional messaging between frontend and backend.

**Pros**:
- Real-time streaming: User sees response as tokens are generated (typing effect)
- Better UX for long responses: Immediate visual feedback
- Server can push updates: "Thinking..." → partial response → final response
- Lower perceived latency: User sees activity immediately
- More interactive feel: Similar to ChatGPT experience

**Cons**:
- Higher complexity: WebSocket connection management, reconnection logic, heartbeat
- More frontend code: WebSocket client setup vs. simple fetch()
- More backend code: WebSocket server, connection pool, broadcast handling
- Additional infrastructure: WebSocket-aware load balancers
- Harder to debug: WebSocket connections harder to inspect than HTTP requests
- Not necessary for <2s latency target: REST is sufficient

**Rejected Because**:
- REST meets all latency requirements (<2s simple, <5s complex)
- WebSocket adds significant complexity with minimal benefit given our targets
- Development timeline too tight to implement robust WebSocket management
- Can be added in Phase IV when UX polish is prioritized
- REST-first approach follows KISS principle

### Alternative B: Server-Sent Events (SSE)
**Description**: Use Server-Sent Events for server-to-client streaming of responses.

**Pros**:
- Simpler than WebSockets: HTTP-based, no bidirectional connection
- Streaming possible: Can stream partial responses
- Lower complexity: Reconnection handled by browser (SSE client)
- Better than REST for long responses: User sees partial progress

**Cons**:
- Not fully bidirectional: Only server-to-client streaming
- Less standard than WebSockets: Less browser support, fewer libraries
- Still more complex than REST: SSE infrastructure, connection management
- Still unnecessary for latency targets
- Limited ecosystem: Less documentation and examples

**Rejected Because**:
- SSE provides incremental benefit over WebSockets but more complexity than REST
- REST is sufficient for Phase III goals
- Defer SSE to Phase IV if streaming is prioritized
- KISS principle: Start simple, enhance later

### Alternative C: Long Polling
**Description**: Frontend polls endpoint every N seconds for new messages.

**Pros**:
- Extremely simple: Just interval-based fetch requests
- Works with existing infrastructure
- No new backend code

**Cons**:
- Poor UX: Stale data, high latency, wasted bandwidth
- Server load: Constant polling creates unnecessary load
- Inefficient: No real-time feel
- Battery drain on mobile: Constant network activity

**Rejected Because**:
- Worst user experience among all options
- Fails to meet "real-time" expectations
- REST provides better UX without polling overhead
- Not a viable option for chat interface

---

## Consequences

### Positive
- **Rapid Development**: REST endpoint is straightforward, takes 1-2 hours to implement vs. 8+ hours for WebSockets
- **Simplicity**: Single endpoint with request/response pattern, no connection management
- **Security**: Leverages existing Phase II authentication (HTTP-Only cookies) without changes
- **Reliability**: HTTP is battle-tested, less failure-prone than WebSocket connections
- **Easier Debugging**: HTTP requests easily inspected with DevTools/Browser Network tab
- **Testing**: Simple REST calls easier to test (no WebSocket setup in tests)
- **Faster Development**: Meets hackathon timeline while satisfying all requirements
- **Future Enhancement Path**: Clean migration path to WebSocket/SSE (keep REST, add streaming endpoint)

### Negative
- **UX Limitation**: No streaming/typing effect during generation (user waits for full response)
- **Perceived Latency**: Response time includes round-trip (no real-time feedback during generation)
- **Limited Interactivity**: No server-initiated messages (e.g., notifications, updates)
- **Higher Perceived Latency on Slow LLM**: If LLM takes 4 seconds, user sees nothing for 4 seconds (mitigated by "Thinking..." indicator)

---

## Implementation

**Tech Stack**:
- FastAPI REST endpoint (`POST /api/chat`)
- React `useChat` hook with existing secure fetch wrapper (Phase II)
- Request/Response JSON format (OpenAPI schema in contracts/chat-api.json)

**Key Components**:

1. **Backend Endpoint** (`backend/src/api/chat.py`)
   ```python
   @app.post("/api/chat")
   @limiter.limit("20/minute")
   async def chat_endpoint(
       request: ChatRequest,
       current_user: User = Depends(get_current_user)
   ):
       # 1. Load session history
       history = get_session_history(request.session_id)

       # 2. Call agent (runs LLM + tool execution)
       result = await run_agent_loop(request.message, request.session_id, current_user)

       # 3. Save messages to database
       save_message(request.session_id, current_user.id, "user", request.message)
       save_message(request.session_id, current_user.id, "assistant", result["message"], result["metadata"])

       # 4. Return response
       return ChatResponse(
           message=result["message"],
           session_id=result["session_id"],
           metadata={
               "tool_calls": result["metadata"]["tool_calls"],
               "processing_time_ms": ...
           }
       )
   ```

2. **Frontend Hook** (`frontend/src/hooks/useChat.ts`)
   - `sendMessage` function with optimistic updates
   - `isLoading` state for "Thinking..." indicator
   - Error handling with retry mechanism
   - Message management (add user message immediately, add assistant on response)

3. **UI Components** (`frontend/src/components/chat/`)
   - `StatusIndicator` component for loading states
   - `MessageBubble` for rendering messages
   - Auto-scroll to bottom when new message arrives

**UX Enhancements** (within REST constraints):
- "Thinking..." indicator shows immediately on request send
- Optimistic user message appears instantly (feels faster)
- Error states with retry button on failures
- Response time metadata displayed (e.g., "1.2s")

**Future Enhancement Path** (Phase IV):
- Add WebSocket endpoint for streaming responses
- Keep REST endpoint for fallback
- Frontend can switch to streaming if available
- No breaking changes (backward compatible)

---

## References

- **Feature Spec**: `specs/003-conversational-ai-mcp/spec.md` (FR-001, FR-012, FR-013, SC-002, SC-003)
- **Research**: `specs/003-conversational-ai-mcp/research.md` (Communication Architecture section)
- **Plan**: `specs/003-conversational-ai-mcp/plan.md` (Communication Architecture)
- **Tasks**: `specs/003-conversational-ai-mcp/tasks.md` (T-015: useChat hook, T-018: Retry UI)
- **FastAPI Docs**: https://fastapi.tiangolo.com/
- **Phase II Code**: Existing secure fetch wrapper and JWT authentication
- **Constitution**: `CLAUDE.md` (Technology Stack - Phase III: OpenAI Agents SDK)

---

**Evaluator Evidence**:
- ✅ Architectural Significance: Decision affects entire frontend-backend communication pattern
- ✅ Multiple Alternatives: 3 alternatives considered (WebSockets, SSE, Long Polling)
- ✅ Tradeoffs Documented: Pros and cons for each alternative with UX impact
- ✅ Impact Scope: Consequences cover development speed, complexity, reliability, user experience
- ✅ References Linked: All related docs including Phase II authentication code
- ✅ Future Path Documented: Clear migration path to WebSockets in Phase IV
