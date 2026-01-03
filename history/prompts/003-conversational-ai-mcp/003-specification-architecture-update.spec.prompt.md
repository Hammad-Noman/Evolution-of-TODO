---
id: 003
title: Specification Architecture Update
stage: spec
date: 2025-12-31
surface: agent
model: claude-sonnet-4-5
feature: 003-conversational-ai-mcp
branch: 003-conversational-ai-mcp
user: Hammad-Noman
command: spec-update
labels: ["specification", "architecture", "implementation-details", "database-schema", "mcp-tools", "security"]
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

Update spec.md with these clarified architectural decisions

## Response snapshot

Successfully updated `specs/003-conversational-ai-mcp/spec.md` with comprehensive Technical Architecture section incorporating all 8 areas of clarification:

### Major Additions to Specification:

1. **AI Agent Framework Section**
   - Framework selection: OpenAI Agents SDK
   - Rationale for choice with key benefits
   - Integration approach with existing FastAPI backend

2. **MCP Tool Architecture**
   - Tool structure strategy (Registry, Schema, Context Injection)
   - Server location (integrated into FastAPI, not separate service)
   - Complete tool specifications with Pydantic schemas:
     - `create_task`: With temporal parsing support (`due_date_text`)
     - `query_tasks`: Critical "eyes of the agent" with filters
     - `update_task`: Flexible modification with optional fields
     - `delete_task`: Simple UUID-based deletion
   - Multi-step flow examples for complex operations

3. **Communication Architecture**
   - REST API as primary method (`POST /api/chat`)
   - Request/response payload formats
   - Rationale for REST-first (simplicity, security, latency)
   - Future enhancement path (WebSockets in Phase IV)

4. **Authentication Flow**
   - End-to-end security model documented
   - 5-step flow from frontend to database
   - Critical security implementation with code example
   - Row-level security guarantee (WHERE user_id = ?)

5. **Natural Language Processing Strategy**
   - Intent recognition via LLM (no separate NLP pipeline)
   - Temporal parsing with `dateparser` library
   - Parsing failure handling (max 2 clarifications)
   - Two-stage validation (Pydantic + business logic)

6. **Conversation Context Management**
   - Token-based sliding window with FIFO pruning
   - Context retrieval implementation (5-step process)
   - Pronoun resolution via LLM context
   - Updated ASMP-003: Token count limit (~4000 tokens)

7. **Database Schema**
   - Complete SQL for Message table with indexes
   - Complete SQL for Session table with indexes
   - Metadata column structure with examples
   - Session lifecycle with timeout-based ending
   - 4 critical performance indexes documented

8. **Security & Data Privacy**
   - Cross-user data access prevention strategy
   - Input sanitization (PII removal, length limiting, injection guardrails)
   - Encryption at rest (database-level recommended)
   - Two-layer rate limiting (user-level + application-level)

9. **Error Handling & Graceful Degradation**
   - Maximum 2 clarifying questions
   - Hybrid form fallback trigger
   - Three-layered resilience strategy for LLM API failures
   - Structured event logging for failed parsing

10. **Success Metrics Validation**
    - Test corpus requirements with sample patterns
    - Hybrid accuracy measurement (3 layers)
    - False positive rate target (<1%)
    - Analytics implementation with event types

### File Changes:
- **Status updated**: Draft → Implementation Ready
- **Updated date added**: 2025-12-31
- **Line count**: Expanded from 171 lines to 714 lines
- **New section added**: "Technical Architecture *(implementation details)*" with 10 comprehensive subsections

### Key Architectural Decisions Documented:

**Framework & Integration**:
- OpenAI Agents SDK with MCP tools
- Integrated into FastAPI backend (not separate service)
- REST-first communication (WebSockets deferred to Phase IV)

**Data Architecture**:
- Message table with JSONB metadata for tool tracking
- Session table with timeout-based lifecycle
- 4 critical composite indexes for performance
- Token-based context window (~4000 tokens)

**Security Model**:
- HTTP-Only Cookie → JWT → User Context → Row-Level Security
- Zero-trust architecture with user_id in every query
- Two-layer rate limiting (20/min user, OpenAI API limits)
- Encryption at rest for conversation history

**AI Strategy**:
- LLM-native intent recognition (no separate NLP)
- `dateparser` for temporal parsing
- Max 2 clarifications before form fallback
- Three-tier error handling (retry → fallback → fail gracefully)

**Validation & Testing**:
- Test corpus across 4 intent categories
- 3-layer accuracy measurement (automated + user feedback)
- Target: 95% accuracy, <1% false positive rate
- Structured event logging for all interactions

## Outcome

- ✅ Impact: Transformed 171-line draft spec into 714-line implementation-ready specification with complete technical architecture, database schemas, security model, and validation strategies
- 🧪 Tests: No tests executed (specification documentation task)
- 📁 Files: Updated specs/003-conversational-ai-mcp/spec.md (543 lines added)
- 🔁 Next prompts:
  1. Run `/sp.plan` to generate detailed implementation plan based on updated spec
  2. Create ADRs for significant architectural decisions:
     - ADR-001: OpenAI Agents SDK vs. LangChain vs. Custom Agent
     - ADR-002: REST-First Communication vs. WebSockets
     - ADR-003: MCP Tools Integration Pattern (Integrated vs. Separate Service)
     - ADR-004: Token-Based Context Window vs. Message-Count Window
  3. Run `/sp.tasks` to generate testable implementation tasks with acceptance criteria
  4. Begin Phase III implementation starting with database migrations
- 🧠 Reflection: The specification is now complete and implementation-ready. All 8 critical areas identified in the clarification session have been fully integrated into the spec document with concrete architectural decisions, exact schemas, code examples, and validation strategies. The spec provides:
  - **Clear technical direction**: No ambiguity in framework choices, communication patterns, or data models
  - **Complete data schemas**: SQL definitions with indexes for Message and Session tables
  - **Security guarantees**: Row-level security model with zero-trust architecture
  - **Error handling strategy**: Three-tier resilience with graceful degradation
  - **Validation framework**: Test corpus requirements and 3-layer accuracy measurement

  Status updated from "Draft" to "Implementation Ready" reflects that the spec is now sufficient for planning and implementation without further clarification needed.

## Evaluation notes (flywheel)

- Failure modes observed: Initial spec lacked implementation details, which would have caused decision paralysis during planning/implementation phases. Now all critical architectural decisions are documented with rationale.
- Graders run and results (PASS/FAIL): Manual review - PASS (specification is comprehensive and implementation-ready)
- Prompt variant (if applicable): spec-update-comprehensive-v1 (single-pass integration of all clarifications into cohesive Technical Architecture section)
- Next experiment (smallest change to try): Run `/sp.plan` to validate that the specification provides sufficient detail for generating an actionable implementation plan. If planning agent requests additional clarification, that indicates gaps in the spec that need addressing.
