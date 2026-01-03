# ADR-003: Phase II Full-Stack Architecture

> **Scope**: Document decision clusters for Phase II evolution from CLI to secure, persistent Web Application. Groups three related architectural decisions: Identity Strategy, Authentication Storage, and Frontend-Backend Protocol.

- **Status:** Accepted
- **Date:** 2024-12-27
- **Deciders:** Project Architect, Claude Code AI
- **Feature:** 002-fullstack-web-app

<!-- Significance checklist (ALL must be true to justify this ADR)
     1) Impact: Long-term consequence for architecture/platform/security? YES - Affects all database schemas, API security, and client-server communication
     2) Alternatives: Multiple viable options considered with tradeoffs? YES - Integer IDs, LocalStorage, Server Actions were evaluated
     3) Scope: Cross-cutting concern (not an isolated detail)? YES - Impacts database design, auth flow, and frontend implementation
     If any are false, prefer capturing as a PHR note instead of an ADR. -->

## Context

Phase II evolves the application from a CLI tool to a full-stack web application with:
- **Persistence**: PostgreSQL database via Neon
- **Multi-tenancy**: Multiple users with isolated data
- **Authentication**: Better Auth with JWT tokens
- **Modern UI**: Next.js 16+ with Shadcn/UI

This evolution requires critical decisions about:
1. How entities are identified (ID strategy)
2. How authentication tokens are stored (security)
3. How frontend communicates with backend (architecture coupling)

These decisions are clustered because they collectively define the security posture and architectural boundaries of the system.

## Decision

### 1. Identity Strategy: UUID Primary Keys

All database entities (User, Task) will use **UUIDs** as primary keys instead of auto-incrementing integers.

```python
# SQLModel implementation
from uuid import UUID, uuid4

class User(SQLModel, table=True):
    id: UUID = Field(default_factory=uuid4, primary_key=True)

class Task(SQLModel, table=True):
    id: UUID = Field(default_factory=uuid4, primary_key=True)
    user_id: UUID = Field(foreign_key="user.id")
```

### 2. Authentication Storage: HTTP-Only Cookies

Session tokens (JWT) will be stored exclusively in **HTTP-Only Cookies** to prevent XSS attacks.

```python
# Backend cookie configuration
response.set_cookie(
    key="access_token",
    value=token,
    httponly=True,      # JavaScript cannot access
    secure=True,        # HTTPS only in production
    samesite="lax",     # CSRF protection
    max_age=3600,       # 1 hour expiration
)
```

```typescript
// Frontend: credentials always included
fetch(url, { credentials: 'include' })
```

### 3. Frontend-Backend Protocol: Strict REST API

The Next.js frontend will communicate with the FastAPI backend via **strict REST API calls** using the native `fetch` API, treating the backend as an independent microservice.

```typescript
// API Client pattern
const apiClient = {
  getTasks: () => fetch(`${API_URL}/tasks`, { credentials: 'include' }),
  createTask: (data) => fetch(`${API_URL}/tasks`, {
    method: 'POST',
    body: JSON.stringify(data),
    credentials: 'include',
  }),
};
```

## Consequences

### Positive

| Decision | Benefit |
|----------|---------|
| UUID IDs | Prevents ID enumeration attacks (cannot guess `/tasks/2` after `/tasks/1`) |
| UUID IDs | Globally unique across distributed systems, enables future horizontal scaling |
| UUID IDs | No information leakage about total task/user count |
| HTTP-Only Cookies | Tokens are inaccessible to JavaScript, eliminating XSS token theft |
| HTTP-Only Cookies | Automatic inclusion in requests, simpler frontend code |
| HTTP-Only Cookies | Server controls token lifecycle (expiration, invalidation) |
| REST Protocol | Backend remains a reusable, independent API service |
| REST Protocol | Clear API contract enables parallel frontend/backend development |
| REST Protocol | Backend can serve multiple clients (web, mobile, CLI) without changes |

### Negative

| Decision | Tradeoff |
|----------|----------|
| UUID IDs | Slightly larger storage (16 bytes vs 4-8 bytes for integers) |
| UUID IDs | Testing requires mocking UUIDs or using fixed test values |
| UUID IDs | URLs are longer and less memorable (debugging) |
| HTTP-Only Cookies | Requires CORS configuration with `credentials: true` |
| HTTP-Only Cookies | More complex than simple `localStorage.setItem()` |
| HTTP-Only Cookies | SameSite restrictions may complicate cross-origin scenarios |
| REST Protocol | Additional network hop compared to Server Actions |
| REST Protocol | Must maintain API versioning and backward compatibility |
| REST Protocol | Token refresh requires explicit handling |

## Alternatives Considered

### Identity Strategy

**Alternative A: Auto-Incrementing Integers**
```sql
id SERIAL PRIMARY KEY
```
- **Why Rejected:** Security risk - sequential IDs enable enumeration attacks, expose total record count, and are predictable

**Alternative B: Composite Keys (user_id + sequence)**
- **Why Rejected:** Complexity without benefit, still exposes sequence information

### Authentication Storage

**Alternative A: LocalStorage**
```javascript
localStorage.setItem('token', jwt)
```
- **Why Rejected:** XSS vulnerability - any malicious script can read and exfiltrate tokens

**Alternative B: SessionStorage**
- **Why Rejected:** Same XSS vulnerability as LocalStorage, plus lost on tab close

**Alternative C: In-Memory (React State)**
- **Why Rejected:** Token lost on page refresh, poor user experience

### Frontend-Backend Protocol

**Alternative A: Next.js Server Actions (Direct DB Access)**
```typescript
// server action
async function createTask(data) {
  await db.insert(tasks).values(data)
}
```
- **Why Rejected:** Tight coupling between frontend and database, backend cannot serve other clients, violates microservice architecture

**Alternative B: GraphQL**
- **Why Rejected:** Over-engineering for simple CRUD operations, additional complexity without clear benefit for this use case

**Alternative C: tRPC**
- **Why Rejected:** Type safety benefit reduced since we already have OpenAPI spec, adds dependency and learning curve

## References

- Feature Spec: [specs/002-fullstack-web-app/spec.md](../../specs/002-fullstack-web-app/spec.md)
- Implementation Plan: [specs/002-fullstack-web-app/plan.md](../../specs/002-fullstack-web-app/plan.md)
- Constitution: [.specify/memory/constitution.md](../../.specify/memory/constitution.md)
- Phase I ADRs:
  - [ADR-001: CLI Framework and Presentation Stack](001-cli-framework-and-presentation-stack.md)
  - [ADR-002: Layered Architecture Separation](002-layered-architecture-separation.md)
- OWASP Authentication Cheatsheet: https://cheatsheetseries.owasp.org/cheatsheets/Authentication_Cheat_Sheet.html
- OWASP Session Management: https://cheatsheetseries.owasp.org/cheatsheets/Session_Management_Cheat_Sheet.html
