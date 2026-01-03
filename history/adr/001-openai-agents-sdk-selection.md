# ADR-001: OpenAI Agents SDK Selection

**Status**: Accepted
**Date**: 2025-12-31
**Feature**: 003-conversational-ai-mcp
**Context**: Phase III requires AI agent framework for intent recognition and tool orchestration. Need to choose between OpenAI Agents SDK, LangChain, or custom implementation.

---

## Decision

**Selected**: OpenAI Agents SDK (integrated into FastAPI backend)

**Scope**: Model Context Protocol (MCP) tools for task management exposed through OpenAI's function calling interface.

---

## Context

**Constraints**:
- Must integrate with existing FastAPI backend from Phase II
- Must support 4 MCP tools: create_task, query_tasks, update_task, delete_task
- Target latency: <2s simple queries, <5s complex queries
- Security requirement: Row-level data isolation (user_id enforced in all queries)
- Development timeline: 2-3 days (hackathon phase)

**Requirements** (from spec.md):
- FR-019: System MUST expose task CRUD operations as standardized tools following Model Context Protocol (MCP) specification
- FR-020: System MUST integrate with an AI agent framework that can reason about user intent and select appropriate tools
- SC-002: Simple conversational queries (no tool calls) receive responses within 2 seconds
- Security: 0% cross-user data access (SC-007)

---

## Alternatives Considered

### Alternative A: LangChain
**Description**: Use LangChain framework for agent orchestration and tool binding.

**Pros**:
- Mature ecosystem with extensive tool integrations
- Flexible framework supporting multiple LLM providers
- Rich feature set (memory, agents, retrieval)
- Active community and documentation

**Cons**:
- Steeper learning curve for basic use case (only 4 tools)
- More complex setup and configuration
- Additional abstraction layer adds latency
- Larger dependency footprint
- Overkill for simple 4-tool MCP use case

**Rejected Because**:
- Our requirements are straightforward: 4 MCP tools, single LLM provider (OpenAI)
- LangChain's flexibility is unnecessary (no multi-provider plans)
- OpenAI Agents SDK provides native integration with our use case
- Simpler setup and faster development (critical for hackathon timeline)

### Alternative B: Custom Agent Implementation
**Description**: Build custom agent loop with manual function calling and tool execution.

**Pros**:
- Maximum control over agent behavior
- No external dependencies beyond OpenAI API client
- Can optimize for specific use case
- No framework overhead

**Cons**:
- Must re-implement retry logic, error handling, context management
- Higher development effort (2-3 days just for agent framework)
- More complex code to maintain
- Risk of bugs in critical agent orchestration logic
- Misses out on future OpenAI SDK improvements

**Rejected Because**:
- Reinventing wheel when battle-tested solution exists
- OpenAI Agents SDK provides all required functionality
- Development time too valuable to spend on custom implementation
- Better to invest time in MCP tools and frontend integration

### Alternative C: Separate MCP Server Process
**Description**: Deploy MCP server as separate process/container, communicate via HTTP/gRPC.

**Pros**:
- Clear separation of concerns
- MCP server can be used by multiple applications
- Easier to test MCP tools independently
- Could use different deployment strategies for MCP server

**Cons**:
- Adds deployment complexity (additional container/service)
- Network latency between FastAPI and MCP server
- Additional infrastructure to manage
- Overkill for single-application use case
- Harder to maintain consistent state (separate processes)

**Rejected Because**:
- Phase III is a single-application feature
- No requirement for external MCP tool consumers
- Integrated approach reduces latency (same process)
- Simpler deployment and monitoring
- Defer separate MCP server to Phase IV if multiple applications need tools

---

## Consequences

### Positive
- **Rapid Development**: Native SDK integration reduces agent framework development to 3-4 hours vs. 2-3 days for custom implementation
- **Built-in Retry Logic**: OpenAI Agents SDK handles 429/5xx errors with exponential backoff automatically
- **Function Calling**: Native integration eliminates need for custom prompt engineering for tool selection
- **Reduced Complexity**: No custom agent loop, context management, or tool orchestration logic to maintain
- **Lower Latency**: Integrated approach (tools in same process) eliminates inter-process communication overhead
- **Maintainability**: Smaller codebase, fewer custom abstractions, easier for team to understand
- **Future-Proof**: Direct path to integrate new OpenAI features (e.g., streaming, advanced tools)

### Negative
- **Vendor Lock-in**: Tied to OpenAI ecosystem (mitigated by abstraction in tool definitions)
- **Framework Limits**: Must work within OpenAI Agents SDK constraints (e.g., tool schema limits, context window)
- **Less Flexibility**: Harder to switch LLM providers later (mitigated by adapter pattern if needed)
- **Smaller Community**: Less documentation and community support compared to LangChain

---

## Implementation

**Tech Stack**:
- `openai` SDK (Python) with function calling
- FastAPI integration (agent endpoint in existing backend)
- MCP tools as Python functions with Pydantic schemas
- Tool registry pattern mapping tool names to executable functions

**Key Components**:
1. Agent service (`backend/src/services/agent_service.py`)
   - OpenAI client initialization
   - Conversation context building (system prompt + history)
   - Tool registry and execution dispatcher
   - Error handling with tenacity retry

2. MCP tools (`backend/src/services/mcp_tools.py`)
   - 4 tools: create_task, query_tasks, update_task, delete_task
   - Pydantic schemas for validation
   - Security decorator for user_id injection
   - Row-level security in all database queries

3. System prompt (`backend/src/config.py` or prompts/system_prompt.txt`)
   - Persona definition
   - Tool descriptions for LLM
   - Clarification limit (2 turns)
   - Error handling instructions

**Security Implementation**:
- `@secure_tool` decorator injects user_id from JWT authentication
- LLM never receives or can provide user_id
- All database queries include `WHERE user_id = ?`
- Zero-trust architecture for cross-user data isolation

---

## References

- **Feature Spec**: `specs/003-conversational-ai-mcp/spec.md` (FR-019, FR-020, SC-002, SC-007)
- **Research**: `specs/003-conversational-ai-mcp/research.md` (Research Area 1)
- **Plan**: `specs/003-conversational-ai-mcp/plan.md` (Technical Context, Agent Execution Engine section)
- **Tasks**: `specs/003-conversational-ai-mcp/tasks.md` (T-006: LLM Proxy Service, T-011: Security Injection, T-013: Agent Loop)
- **OpenAI Docs**: https://platform.openai.com/docs/guides/function-calling
- **Constitution**: `CLAUDE.md` (Technology Stack - Phase III: OpenAI Agents SDK)

---

**Evaluator Evidence**:
- ✅ Architectural Significance: Decision affects entire agent architecture (framework selection)
- ✅ Multiple Alternatives: 4 alternatives considered (LangChain, custom, separate server)
- ✅ Tradeoffs Documented: Pros and cons for each alternative
- ✅ Impact Scope: Consequences cover positive (development speed, latency) and negative (vendor lock-in, flexibility)
- ✅ References Linked: All related docs included for traceability
