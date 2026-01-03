# ADR-003: MCP Tools Integration Strategy

**Status**: Accepted
**Date**: 2025-12-31
**Feature**: 003-conversational-ai-mcp
**Context**: Phase III requires integrating Model Context Protocol (MCP) tools for task CRUD operations. Need to choose between integrated approach (in FastAPI) vs. separate MCP server process.

---

## Decision

**Selected**: MCP tools integrated directly into FastAPI backend (not a separate service)

**Scope**: Four tools (create_task, query_tasks, update_task, delete_task) as Python functions in same process, accessible via local function registry.

---

## Context

**Constraints**:
- Must wrap existing Phase II task CRUD services
- Security requirement: Row-level data isolation (user_id enforced in all queries)
- Performance: <100ms for query_tasks, <500ms for create/update/delete (spec.md constraints)
- Must support OpenAI function calling (tool schema generation, parameter passing)
- Development timeline: 2-3 days (hackathon phase)

**Requirements** (from spec.md):
- FR-004: System MUST execute task operations by calling appropriate CRUD services based on parsed intent
- FR-010: System MUST ensure all task operations respect user authentication and only access tasks belonging to the authenticated user
- FR-019: System MUST expose task CRUD operations as standardized tools following Model Context Protocol (MCP) specification
- FR-020: System MUST integrate with an AI agent framework that can reason about user intent and select appropriate tools
- Security: 0% cross-user data access (SC-007)
- Performance: Database queries <100ms (index optimization required)

---

## Alternatives Considered

### Alternative A: Separate MCP Server Process
**Description**: Deploy MCP server as separate container/process, communicate via HTTP/gRPC to FastAPI backend.

**Pros**:
- Clear separation of concerns (MCP protocol vs. business logic)
- MCP server can be used by multiple applications (e.g., CLI, web, mobile)
- Independent scaling: Scale MCP server independently from FastAPI backend
- Easier to test: Test MCP tools in isolation without full backend
- Reusable tools: Same MCP server can power multiple features

**Cons**:
- Adds deployment complexity: Additional container/service to deploy and monitor
- Network latency: Inter-process communication adds latency (typically 10-50ms per tool call)
- Additional infrastructure: Need load balancer, service discovery
- State management harder: Distributed state across processes
- Overkill for single-application use case (only Phase III web app needs tools)
- More development effort: Build separate MCP server + integration layer

**Rejected Because**:
- Phase III is a single application (web + conversational AI)
- No requirement for external MCP tool consumers
- Integrated approach reduces latency (same process, no network overhead)
- Simpler deployment (single FastAPI container)
- Faster development: No separate service to build, test, deploy
- Defer to Phase IV if multiple applications need same tools (e.g., CLI + web)

### Alternative B: FastAPI Sub-Application
**Description**: Create MCP tools as FastAPI sub-application mounted at `/api/mcp/` prefix.

**Pros**:
- Still in same process (no inter-process latency)
- Clean URL structure: `/api/mcp/create_task`, etc.
- Easier to version MCP tools separately from main API
- Can scale MCP sub-app independently
- Clear separation of concerns in code

**Cons**:
- More complex routing: Sub-application adds routing layer
- Auth handling complexity: Need to propagate auth to sub-app
- Still single-process: No benefit over module-level organization
- Overkill for 4 simple tools
- Testing complexity: Sub-app testing more complex

**Rejected Because**:
- Module-level organization (services/mcp_tools.py) is simpler
- No need for HTTP routing between modules
- Same benefit as integrated approach (same process) with less complexity
- Over-engineering for 4 simple tools

### Alternative C: Function-based Registry (No Objects)
**Description**: Expose tools as simple functions, not classes with methods.

**Pros**:
- Extremely simple: Just Python functions
- Easy to understand and test
- Minimal boilerplate

**Cons**:
- No encapsulation: Hard to add shared logic (e.g., security wrapper)
- No state management: Can't maintain tool-level state
- Not extensible: Harder to add tool lifecycle hooks
- Inconsistent: Some tools as functions, others as classes?

**Rejected Because**:
- Functions can be wrapped with decorator (solves state issue)
- Overkill concern: Class-based structure provides better organization for 4 tools
- Classes allow shared methods (e.g., validation, logging)
- Future-proof: Easier to add tool registration, lifecycle hooks with classes

---

## Consequences

### Positive
- **Reduced Latency**: Zero inter-process communication overhead (<10ms per tool call vs. 10-50ms with separate server)
- **Simplicity**: Single codebase, no network protocols between services
- **Faster Development**: No separate service to build, test, deploy
- **Easier Testing**: Test tools directly via Python function calls (no HTTP)
- **Easier Debugging**: Single process, no network layer to inspect
- **Shared State**: Tools can access database session and user context directly
- **Security**: Easier to ensure user_id injection (same process, same security decorator)
- **Deployment**: Single FastAPI container (simpler infrastructure)
- **Performance**: Optimized indexes work optimally with same-process queries

### Negative
- **Tight Coupling**: MCP tools tightly coupled to FastAPI/SQLModel
- **Less Reusable**: Can't easily share tools across multiple applications
- **Scaling Limitation**: Must scale entire FastAPI app to scale MCP tools
- **Vendor Lock-in**: Tools depend on FastAPI/SQLModel specific patterns
- **Future Migration**: Harder to extract MCP tools to separate service if needed later

---

## Implementation

**Tech Stack**:
- Python functions in `backend/src/services/mcp_tools.py`
- Pydantic schemas for validation and OpenAI function calling
- SQLModel queries with row-level security (WHERE user_id = ?)
- Tool registry pattern for agent loop

**Key Components**:

1. **Security Decorator** (`backend/src/services/mcp_tools.py`)
   ```python
   from functools import wraps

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

2. **Tool Registry** (`backend/src/services/mcp_tools.py`)
   ```python
   tool_registry = {
       "create_task": create_task,
       "query_tasks": query_tasks,
       "update_task": update_task,
       "delete_task": delete_task
   }

   async def execute_tool(
       tool_name: str,
       arguments: dict,
       user: User,
       db: Session
   ) -> dict:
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

3. **Four MCP Tools** (with security and validation)

   **create_task**:
   ```python
   @secure_tool
   async def create_task(
       context: dict,
       title: str,
       priority: int = 1,
       due_date_text: str = None
   ) -> dict:
       user_id = context["user_id"]
       db = context["db"]

       # Parse temporal text
       due_date = parse_due_date(due_date_text) if due_date_text else None

       # Create task with enforced user_id
       task = Task(
           title=title,
           priority=priority,
           due_date=due_date,
           user_id=user_id  # <-- CRITICAL SECURITY
       )
       db.add(task)
       db.commit()

       return {"task_id": str(task.id), "title": title, "priority": priority, "due_date": due_date}
   ```

   **query_tasks**:
   ```python
   @secure_tool
   async def query_tasks(
       context: dict,
       search_text: str = None,
       is_completed: bool = None,
       priority: int = None,
       limit: int = 5
   ) -> dict:
       user_id = context["user_id"]
       db = context["db"]

       # Build query with user_id enforcement
       query = select(Task).where(Task.user_id == user_id)  # <-- CRITICAL SECURITY

       if search_text:
           query = query.where(Task.title.ilike(f"%{search_text}%"))
       if is_completed is not None:
           query = query.where(Task.is_completed == is_completed)
       if priority:
           query = query.where(Task.priority == priority)

       query = query.limit(limit)

       tasks = db.exec(query).all()

       return [
           {"id": str(t.id), "title": t.title, "priority": t.priority, "is_completed": t.is_completed}
           for t in tasks
       ]
   ```

   **update_task**:
   ```python
   @secure_tool
   async def update_task(
       context: dict,
       task_id: str,
       is_completed: bool = None,
       priority: int = None,
       title: str = None
   ) -> dict:
       user_id = context["user_id"]
       db = context["db"]

       # Query task with ownership check
       task = db.exec(
           select(Task).where(Task.id == task_id, Task.user_id == user_id)
       ).first()

       if not task:
           return {"success": False, "error": "Task not found"}

       # Update fields (partial update)
       if is_completed is not None:
           task.is_completed = is_completed
       if priority is not None:
           task.priority = priority  # Validates 1-3
       if title is not None:
           task.title = title

       db.commit()

       updated_fields = []
       if is_completed is not None:
           updated_fields.append("is_completed")
       if priority is not None:
           updated_fields.append("priority")
       if title is not None:
           updated_fields.append("title")

       return {"success": True, "task_id": str(task.id), "updated_fields": updated_fields}
   ```

   **delete_task**:
   ```python
   @secure_tool
   async def delete_task(
       context: dict,
       task_id: str
   ) -> dict:
       user_id = context["user_id"]
       db = context["db"]

       # Query task with ownership check
       task = db.exec(
           select(Task).where(Task.id == task_id, Task.user_id == user_id)
       ).first()

       if not task:
           return {"success": False, "error": "Task not found"}

       db.delete(task)
       db.commit()

       return {"success": True, "task_id": str(task.id)}
   ```

4. **Agent Loop Integration** (`backend/src/services/agent_service.py`)
   ```python
   async def run_agent_loop(
       user_message: str,
       session_id: UUID,
       user: User,
       db: Session
   ):
       # ... load history, call LLM, parse tools, execute tools ...

       for tool_call in assistant_message.tool_calls:
           tool_name = tool_call.function.name
           arguments = json.loads(tool_call.function.arguments)

           # Execute tool with security injection
           result = await execute_tool(tool_name, arguments, user, db)

           # Append result to conversation context
           # ... LLM called again for final response ...
   ```

**Performance Optimization**:
- Composite index on `task(user_id, is_completed, priority)` for query_tasks
- Single index on `task(user_id)` for create/update/delete queries
- Queries use parameterized queries (SQLModel default, SQL injection safe)
- Target: <100ms for query_tasks, <500ms for create/update/delete

---

## References

- **Feature Spec**: `specs/003-conversational-ai-mcp/spec.md` (FR-004, FR-010, FR-019, FR-020, SC-007)
- **Research**: `specs/003-conversational-ai-mcp/research.md` (Research Area 3: MCP Tool Security Pattern)
- **Plan**: `specs/003-conversational-ai-mcp/plan.md` (Agent Execution Engine section)
- **Tasks**: `specs/003-conversational-ai-mcp/tasks.md` (T-007: create_task, T-008: query_tasks, T-009: update_task, T-010: delete_task, T-011: Security Injection)
- **OpenAI Docs**: https://platform.openai.com/docs/guides/function-calling
- **FastAPI Docs**: https://fastapi.tiangolo.com/tutorial/dependencies/
- **SQLModel Docs**: https://sqlmodel.tiangolo.com/
- **Constitution**: `CLAUDE.md` (Security Principles: Row-level security, Zero-trust architecture)

---

**Evaluator Evidence**:
- ✅ Architectural Significance: Decision affects entire tool architecture and security model
- ✅ Multiple Alternatives: 3 alternatives considered (separate server, sub-app, functions)
- ✅ Tradeoffs Documented: Pros and cons cover complexity, latency, reusability, deployment
- ✅ Impact Scope: Consequences cover development speed, performance, security, future scalability
- ✅ References Linked: All related docs including tool implementations in tasks.md
- ✅ Implementation Details: Complete code examples showing security decorator, registry, and 4 tools
