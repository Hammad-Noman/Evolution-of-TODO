# Phase II Implementation Plan: Full-Stack Web Application

**Feature Branch**: `002-fullstack-web-app`
**Created**: 2024-12-27
**Status**: Planning
**Spec Reference**: `specs/002-fullstack-web-app/spec.md` v1.1.0

---

## 1. Executive Summary

Phase II transforms the Phase I CLI application into a full-stack web application with:
- **Persistent storage** via Neon PostgreSQL
- **User authentication** via Better Auth (HTTP-Only cookies)
- **Modern web UI** via Next.js 16+ with Shadcn/UI
- **RESTful API** via FastAPI with SQLModel ORM

### Two-Track Development Strategy

| Track | Focus | Deliverables |
|-------|-------|--------------|
| **Track 1: Backend Core** | FastAPI + SQLModel + Neon | Authenticated REST API with persistent storage |
| **Track 2: Frontend Experience** | Next.js + Shadcn/UI | Modern, responsive web interface |

---

## 2. Constitution Compliance Check

| Principle | Compliance | Implementation |
|-----------|------------|----------------|
| Spec-Driven Development | ✅ | All code generated from spec.md |
| PEP 8 Compliance | ✅ | Ruff + Black for Python backend |
| Clean Code (SOLID) | ✅ | Layered architecture, DI patterns |
| Test Coverage | ✅ | Pytest (backend) + Jest/Vitest (frontend) |
| Phase II Stack | ✅ | FastAPI, SQLModel, Neon, Better Auth, Next.js 16+ |
| Performance (<200ms) | ✅ | Async endpoints, connection pooling |

---

## 3. Project Structure

### 3.1 Monorepo Layout

```
todo-app/
├── backend/                    # Track 1: FastAPI Backend
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py            # FastAPI app entry point
│   │   ├── config.py          # Settings & environment
│   │   ├── database.py        # Neon connection & sessions
│   │   ├── models/
│   │   │   ├── __init__.py
│   │   │   ├── user.py        # User SQLModel
│   │   │   └── task.py        # Task SQLModel
│   │   ├── schemas/
│   │   │   ├── __init__.py
│   │   │   ├── auth.py        # Auth request/response schemas
│   │   │   └── task.py        # Task request/response schemas
│   │   ├── services/
│   │   │   ├── __init__.py
│   │   │   ├── auth.py        # Auth business logic
│   │   │   └── task.py        # Task CRUD operations
│   │   ├── routers/
│   │   │   ├── __init__.py
│   │   │   ├── auth.py        # /api/v1/auth/* endpoints
│   │   │   └── tasks.py       # /api/v1/tasks/* endpoints
│   │   ├── dependencies/
│   │   │   ├── __init__.py
│   │   │   └── auth.py        # get_current_user dependency
│   │   └── utils/
│   │       ├── __init__.py
│   │       └── security.py    # Password hashing, JWT utils
│   ├── tests/
│   │   ├── __init__.py
│   │   ├── conftest.py        # Pytest fixtures
│   │   ├── unit/
│   │   │   ├── test_services.py
│   │   │   └── test_utils.py
│   │   └── integration/
│   │       ├── test_auth.py
│   │       └── test_tasks.py
│   ├── pyproject.toml
│   ├── .env.example
│   └── README.md
│
├── frontend/                   # Track 2: Next.js Frontend
│   ├── app/
│   │   ├── (auth)/
│   │   │   ├── login/
│   │   │   │   └── page.tsx
│   │   │   ├── register/
│   │   │   │   └── page.tsx
│   │   │   └── layout.tsx
│   │   ├── (dashboard)/
│   │   │   ├── dashboard/
│   │   │   │   ├── page.tsx
│   │   │   │   └── loading.tsx
│   │   │   └── layout.tsx
│   │   ├── layout.tsx
│   │   ├── page.tsx
│   │   └── globals.css
│   ├── components/
│   │   ├── ui/                # Shadcn components
│   │   ├── tasks/
│   │   │   ├── task-card.tsx
│   │   │   ├── task-list.tsx
│   │   │   ├── task-form.tsx
│   │   │   └── task-empty.tsx
│   │   ├── auth/
│   │   │   ├── login-form.tsx
│   │   │   └── register-form.tsx
│   │   └── layout/
│   │       ├── header.tsx
│   │       ├── user-nav.tsx
│   │       └── theme-toggle.tsx
│   ├── lib/
│   │   ├── api-client.ts      # REST API client
│   │   ├── auth.ts            # Auth utilities
│   │   └── utils.ts           # Helper functions
│   ├── hooks/
│   │   ├── use-tasks.ts       # Task state management
│   │   └── use-auth.ts        # Auth state management
│   ├── types/
│   │   └── index.ts           # TypeScript types
│   ├── middleware.ts          # Route protection
│   ├── package.json
│   ├── tailwind.config.ts
│   ├── tsconfig.json
│   └── .env.local.example
│
├── specs/                      # Specification documents
│   └── 002-fullstack-web-app/
│       ├── spec.md
│       ├── plan.md            # This file
│       └── tasks.md
│
└── docker-compose.yml         # Local development (optional)
```

---

## 4. Research Decisions

### RD-001: Database Driver Selection

**Question**: Which PostgreSQL driver for async FastAPI with Neon?

| Option | Pros | Cons |
|--------|------|------|
| **asyncpg** | Fastest async driver, native PostgreSQL | Requires async setup |
| psycopg3 | Sync + async, familiar API | Slightly slower |
| databases | High-level async, simple | Less control |

**Decision**: `asyncpg` via SQLModel/SQLAlchemy async engine

**Rationale**:
- Best performance for <200ms target
- Native async fits FastAPI's async-first design
- SQLModel handles the abstraction layer

---

### RD-002: Password Hashing Algorithm

**Question**: Which password hashing for Better Auth compliance?

| Option | Pros | Cons |
|--------|------|------|
| **Argon2id** | Winner of PHC, memory-hard | Requires argon2-cffi |
| bcrypt | Battle-tested, widely used | CPU-bound only |
| scrypt | Memory-hard | Less common |

**Decision**: `Argon2id` via `argon2-cffi`

**Rationale**:
- Recommended by OWASP 2024
- Memory-hard prevents GPU attacks
- Better Auth compatibility

---

### RD-003: JWT Library Selection

**Question**: Which JWT library for Python?

| Option | Pros | Cons |
|--------|------|------|
| **python-jose** | FastAPI recommended, JWK support | Larger dependency |
| PyJWT | Minimal, popular | No JWK support |
| authlib | Full OAuth support | Overkill for this phase |

**Decision**: `python-jose[cryptography]`

**Rationale**:
- FastAPI ecosystem standard
- Supports RS256 if needed later
- Well-maintained

---

### RD-004: Frontend State Management

**Question**: How to manage server state in Next.js?

| Option | Pros | Cons |
|--------|------|------|
| **TanStack Query** | Caching, optimistic updates, devtools | Learning curve |
| SWR | Simple, Vercel-backed | Less features |
| Zustand + fetch | Full control | Manual caching |

**Decision**: `TanStack Query (React Query)` v5

**Rationale**:
- Built-in optimistic updates (spec requirement)
- Automatic cache invalidation
- Perfect for REST API consumption

---

### RD-005: Form Validation Library

**Question**: Which form validation for Next.js?

| Option | Pros | Cons |
|--------|------|------|
| **React Hook Form + Zod** | Performance, type-safe | Two libraries |
| Formik + Yup | Mature, popular | Heavier, older |
| Native HTML5 | Zero deps | Limited validation |

**Decision**: `React Hook Form` + `Zod`

**Rationale**:
- Minimal re-renders
- Zod schemas reusable for API types
- Shadcn/UI form components use this stack

---

### RD-006: HTTP-Only Cookie Implementation

**Question**: How to implement cookie-based auth with CORS?

**Decision**: Server-side cookie management

**Implementation**:
```python
# Backend sets cookie on login
response.set_cookie(
    key="access_token",
    value=token,
    httponly=True,
    secure=True,  # HTTPS only in production
    samesite="lax",  # Allow same-site navigation
    max_age=3600,  # 1 hour
    path="/",
)

# CORS config
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,  # Required for cookies
    allow_methods=["*"],
    allow_headers=["*"],
)
```

**Frontend**:
```typescript
// All requests include credentials
fetch(url, { credentials: 'include' })
```

---

## 5. Architecture Design

### 5.1 Backend Architecture (Layered)

```
┌─────────────────────────────────────────────────────────────┐
│                     Routers Layer                           │
│  (HTTP handling, request/response, status codes)            │
│  routers/auth.py, routers/tasks.py                          │
├─────────────────────────────────────────────────────────────┤
│                     Services Layer                          │
│  (Business logic, validation, orchestration)                │
│  services/auth.py, services/task.py                         │
├─────────────────────────────────────────────────────────────┤
│                     Models Layer                            │
│  (SQLModel entities, database schemas)                      │
│  models/user.py, models/task.py                             │
├─────────────────────────────────────────────────────────────┤
│                     Database Layer                          │
│  (Async engine, session management, connection pool)        │
│  database.py                                                │
└─────────────────────────────────────────────────────────────┘
```

### 5.2 Frontend Architecture (Feature-Based)

```
┌─────────────────────────────────────────────────────────────┐
│                     Pages (App Router)                      │
│  (Route handling, layouts, loading states)                  │
│  app/(auth)/*, app/(dashboard)/*                            │
├─────────────────────────────────────────────────────────────┤
│                     Components Layer                        │
│  (Reusable UI components, presentational)                   │
│  components/tasks/*, components/auth/*                      │
├─────────────────────────────────────────────────────────────┤
│                     Hooks Layer                             │
│  (Data fetching, state management, side effects)            │
│  hooks/use-tasks.ts, hooks/use-auth.ts                      │
├─────────────────────────────────────────────────────────────┤
│                     API Client Layer                        │
│  (HTTP requests, error handling, type safety)               │
│  lib/api-client.ts                                          │
└─────────────────────────────────────────────────────────────┘
```

---

## 6. API Contract Summary

### 6.1 Authentication Endpoints

| Method | Endpoint | Description | Auth |
|--------|----------|-------------|------|
| POST | `/api/v1/auth/register` | Create user account | No |
| POST | `/api/v1/auth/login` | Authenticate, set cookie | No |
| POST | `/api/v1/auth/logout` | Clear auth cookie | Yes |
| GET | `/api/v1/auth/me` | Get current user | Yes |

### 6.2 Task Endpoints

| Method | Endpoint | Description | Auth |
|--------|----------|-------------|------|
| GET | `/api/v1/tasks` | List user's tasks | Yes |
| POST | `/api/v1/tasks` | Create new task | Yes |
| GET | `/api/v1/tasks/{id}` | Get single task | Yes |
| PATCH | `/api/v1/tasks/{id}` | Update task | Yes |
| DELETE | `/api/v1/tasks/{id}` | Delete task | Yes |

**Note**: All task endpoints filter by authenticated user's ID (data isolation).

---

## 7. Implementation Stages

### Stage 1: Backend Foundation (Track 1)

**Goal**: Establish database connection and models

| Task | Description | Dependencies |
|------|-------------|--------------|
| 1.1 | Initialize backend project with UV | None |
| 1.2 | Configure Neon PostgreSQL connection | 1.1 |
| 1.3 | Create User SQLModel with UUID | 1.2 |
| 1.4 | Create Task SQLModel with UUID + FK | 1.3 |
| 1.5 | Set up database session management | 1.2 |
| 1.6 | Create tables in Neon | 1.4, 1.5 |

**Deliverable**: Models created, database connected

---

### Stage 2: Authentication System (Track 1)

**Goal**: Implement secure user registration and login

| Task | Description | Dependencies |
|------|-------------|--------------|
| 2.1 | Implement Argon2id password hashing | Stage 1 |
| 2.2 | Implement JWT token creation | 2.1 |
| 2.3 | Create auth schemas (Pydantic) | Stage 1 |
| 2.4 | Implement AuthService (register, login, verify) | 2.1, 2.2 |
| 2.5 | Create auth router with cookie handling | 2.4 |
| 2.6 | Implement get_current_user dependency | 2.2 |
| 2.7 | Write auth integration tests | 2.5 |

**Deliverable**: Working auth endpoints with HTTP-Only cookies

---

### Stage 3: Task CRUD API (Track 1)

**Goal**: Implement full task management API

| Task | Description | Dependencies |
|------|-------------|--------------|
| 3.1 | Create task schemas (Pydantic) | Stage 1 |
| 3.2 | Implement TaskService CRUD operations | 3.1 |
| 3.3 | Create tasks router with auth dependency | 3.2, Stage 2 |
| 3.4 | Implement pagination for GET /tasks | 3.3 |
| 3.5 | Implement data isolation (user_id filter) | 3.3 |
| 3.6 | Write task integration tests | 3.3 |
| 3.7 | Write data isolation tests | 3.5 |

**Deliverable**: Complete REST API with authentication

---

### Stage 4: Frontend Foundation (Track 2)

**Goal**: Set up Next.js project with Shadcn/UI

| Task | Description | Dependencies |
|------|-------------|--------------|
| 4.1 | Initialize Next.js 16 with App Router | None |
| 4.2 | Configure Tailwind CSS | 4.1 |
| 4.3 | Initialize Shadcn/UI | 4.2 |
| 4.4 | Install required Shadcn components | 4.3 |
| 4.5 | Set up TypeScript types | 4.1 |
| 4.6 | Create API client with credentials | 4.5 |
| 4.7 | Configure environment variables | 4.1 |

**Deliverable**: Configured Next.js project ready for development

---

### Stage 5: Authentication UI (Track 2)

**Goal**: Build login and registration pages

| Task | Description | Dependencies |
|------|-------------|--------------|
| 5.1 | Create auth layout (centered card) | Stage 4 |
| 5.2 | Build login form with validation | 5.1 |
| 5.3 | Build register form with validation | 5.1 |
| 5.4 | Implement useAuth hook | Stage 4 |
| 5.5 | Create auth middleware (route protection) | 5.4 |
| 5.6 | Implement logout functionality | 5.4 |
| 5.7 | Add toast notifications | Stage 4 |

**Deliverable**: Working authentication flow in UI

---

### Stage 6: Dashboard & Task UI (Track 2)

**Goal**: Build task management interface

| Task | Description | Dependencies |
|------|-------------|--------------|
| 6.1 | Create dashboard layout (app shell) | Stage 5 |
| 6.2 | Build header with user nav | 6.1 |
| 6.3 | Implement useTasks hook (TanStack Query) | Stage 4 |
| 6.4 | Build task list component | 6.3 |
| 6.5 | Build task card component | 6.4 |
| 6.6 | Build empty state component | 6.4 |
| 6.7 | Build task creation form (modal/sheet) | 6.3 |
| 6.8 | Implement task completion toggle | 6.3 |
| 6.9 | Implement task edit functionality | 6.3 |
| 6.10 | Implement task delete with confirmation | 6.3 |
| 6.11 | Add loading skeletons | 6.4 |

**Deliverable**: Complete task management UI

---

### Stage 7: Polish & Integration (Both Tracks)

**Goal**: Final integration and UX enhancements

| Task | Description | Dependencies |
|------|-------------|--------------|
| 7.1 | Implement dark/light mode toggle | Stage 6 |
| 7.2 | Add optimistic updates | Stage 6 |
| 7.3 | Implement responsive design | Stage 6 |
| 7.4 | End-to-end testing | Stage 3, Stage 6 |
| 7.5 | Performance testing (<200ms API) | Stage 3 |
| 7.6 | Security audit (CORS, cookies) | Stage 3 |
| 7.7 | Documentation update | All |

**Deliverable**: Production-ready Phase II application

---

## 8. Dependency Graph

```
Stage 1 (Backend Foundation)
    │
    ├──► Stage 2 (Auth System) ──► Stage 3 (Task CRUD)
    │                                    │
    │                                    ▼
    │                              Stage 7 (Polish)
    │                                    ▲
    │                                    │
    └──► Stage 4 (Frontend Foundation)   │
              │                          │
              ├──► Stage 5 (Auth UI) ────┤
              │                          │
              └──► Stage 6 (Task UI) ────┘
```

**Critical Path**: Stage 1 → Stage 2 → Stage 3 → Stage 7

**Parallel Work**: Stages 4-6 can proceed while Stage 3 is in progress (using mock API)

---

## 9. Environment Configuration

### 9.1 Backend Environment Variables

```env
# .env.example (backend)

# Database (Neon)
DATABASE_URL=postgresql+asyncpg://user:pass@host/dbname?sslmode=require

# JWT Configuration
JWT_SECRET_KEY=your-256-bit-secret-key-here
JWT_ALGORITHM=HS256
JWT_ACCESS_TOKEN_EXPIRE_MINUTES=60

# CORS
FRONTEND_URL=http://localhost:3000

# Environment
ENVIRONMENT=development
```

### 9.2 Frontend Environment Variables

```env
# .env.local.example (frontend)

# API Configuration
NEXT_PUBLIC_API_URL=http://localhost:8000/api/v1
```

---

## 10. Testing Strategy

### 10.1 Backend Testing

| Type | Tool | Coverage Target |
|------|------|-----------------|
| Unit Tests | pytest | Services, Utils |
| Integration Tests | pytest + httpx | All API endpoints |
| Database Tests | pytest + test DB | Models, queries |

**Key Test Cases**:
- Auth: Register, login, logout, invalid credentials
- Tasks: CRUD operations, data isolation, pagination
- Security: Unauthenticated access returns 401

### 10.2 Frontend Testing

| Type | Tool | Coverage Target |
|------|------|-----------------|
| Unit Tests | Vitest | Hooks, utilities |
| Component Tests | Testing Library | UI components |
| E2E Tests | Playwright (optional) | Critical flows |

---

## 11. Risk Mitigation

| Risk | Impact | Mitigation |
|------|--------|------------|
| Neon cold starts | Slow first query | Connection pooling, keep-alive |
| CORS issues | API blocked | Test early, verify credentials |
| Cookie not sent | Auth fails | Verify SameSite, Secure flags |
| UUID performance | Slower queries | Index on user_id, task.id |

---

## 12. Success Criteria Mapping

| SMART Eval | Stage | Verification |
|------------|-------|--------------|
| SE-P2-01 (Persistence) | Stage 1, 3 | Restart server, verify data |
| SE-P2-02 (Auth Security) | Stage 2 | curl without token → 401 |
| SE-P2-03 (Data Isolation) | Stage 3 | Two users, separate lists |
| SE-P2-04 (Performance) | Stage 7 | Benchmark GET /tasks |
| SE-P2-05 (UI Parity) | Stage 6 | All 5 operations work |
| SE-P2-06 (Password Hash) | Stage 2 | Query DB, verify hash |
| SE-P2-07 (Frontend Loads) | Stage 6 | Lighthouse audit |
| SE-P2-08 (API Tests) | Stage 3 | pytest passes |

---

## 13. ADR Candidates

The following decisions may warrant Architecture Decision Records:

1. **UUID vs Auto-increment IDs** - Already decided in clarifications
2. **HTTP-Only Cookies vs LocalStorage** - Already decided in clarifications
3. **Monorepo vs Polyrepo** - Monorepo chosen for hackathon simplicity
4. **TanStack Query vs SWR** - TanStack chosen for optimistic updates

---

**Plan Version**: 1.0.0 | **Created**: 2024-12-27 | **Status**: Ready for Tasks

---

*Next Step*: Run `/sp.tasks` to generate atomic implementation tasks from this plan.
