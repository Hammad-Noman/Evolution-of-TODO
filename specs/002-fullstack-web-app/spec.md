# Feature Specification: Phase II Full-Stack Web Application

**Feature Branch**: `002-fullstack-web-app`
**Created**: 2024-12-26
**Status**: Draft
**Phase**: Phase II (150 points)
**Input**: Web App, REST API & Database specification

---

## Clarifications (Resolved)

| # | Point | Decision | Impact |
|---|-------|----------|--------|
| 1 | ID Strategy | **UUID** | Task IDs will be UUIDs. Prevents ID guessing and prepares for distributed scaling. |
| 2 | API Protocol | **REST/Fetch** | Next.js consumes FastAPI via standard REST calls. API contract is strict and reusable. |
| 3 | Auth Storage | **HTTP-Only Cookie** | Tokens stored in HTTP-Only cookies. Maximizes XSS protection per "Better Auth" mandate. |

---

## 1. System Architecture Overview

Phase II evolves from CLI to a **Client-Server Architecture**:

```
┌─────────────────┐     HTTP/JSON      ┌─────────────────┐     SQL      ┌─────────────────┐
│   Frontend      │ ◄───────────────► │    Backend      │ ◄──────────► │    Database     │
│   Next.js 16+   │                    │    FastAPI      │              │   Neon Postgres │
│   (App Router)  │                    │    (Python)     │              │                 │
└─────────────────┘                    └─────────────────┘              └─────────────────┘
        │                                      │
        │                              ┌───────┴───────┐
        │                              │  Better Auth  │
        │                              │  (JWT/Session)│
        └──────────────────────────────┴───────────────┘
```

### Technology Stack

| Layer | Technology | Version | Purpose |
|-------|------------|---------|---------|
| Frontend | Next.js | 16+ (App Router) | Server-rendered React UI |
| Styling | Tailwind CSS | 3.x | Utility-first CSS |
| UI Components | Shadcn/UI | Latest | Accessible component library |
| Backend | FastAPI | 0.109+ | High-performance Python API |
| ORM | SQLModel | 0.0.14+ | SQLAlchemy + Pydantic |
| Database | Neon PostgreSQL | Serverless | Cloud-native PostgreSQL |
| Auth | Better Auth | Latest | JWT/Session authentication |
| Validation | Pydantic | 2.x | Data validation & serialization |

---

## 2. User Scenarios & Acceptance Criteria

### Scenario A: User Registration & Authentication (Priority: P0)

**Goal**: Users can create accounts and authenticate to access their personal tasks.

**Why P0**: Authentication is foundational - without it, multi-tenancy is impossible.

**User Flow**:
```
User visits app → Clicks "Register" → Fills form → Account created → Redirected to login
User logs in → JWT token issued → Stored in httpOnly cookie → Dashboard accessible
```

**Acceptance Scenarios**:

1. **Given** user is on registration page, **When** user submits valid email and password (8+ chars), **Then** account is created and user sees success message.

2. **Given** user tries to register with existing email, **When** form is submitted, **Then** error message "Email already registered" appears.

3. **Given** registered user is on login page, **When** user submits correct credentials, **Then** JWT token is issued and user is redirected to dashboard.

4. **Given** user submits incorrect password, **When** login is attempted, **Then** error "Invalid credentials" appears (no hint about which field is wrong).

5. **Given** user is authenticated, **When** user clicks "Logout", **Then** token is invalidated and user is redirected to login.

---

### Scenario B: Persistent Task Management (Priority: P0)

**Goal**: Tasks persist in database and survive server restarts.

**Why P0**: Core value proposition of Phase II - persistence enables real-world usage.

**User Flow**:
```
User creates task → Task saved to PostgreSQL → Server restarts → User logs in → Tasks still visible
```

**Acceptance Scenarios**:

1. **Given** user creates 3 tasks, **When** server is restarted and user logs back in, **Then** all 3 tasks are still visible.

2. **Given** user updates task priority, **When** page is refreshed, **Then** updated priority persists.

3. **Given** user marks task complete, **When** database is queried directly, **Then** `is_complete` column is `true`.

---

### Scenario C: Multi-Tenant Data Isolation (Priority: P0)

**Goal**: Users can only see and modify their own tasks.

**Why P0**: Security requirement - data leakage between users is a critical vulnerability.

**Acceptance Scenarios**:

1. **Given** User A has 5 tasks and User B has 3 tasks, **When** User A views dashboard, **Then** only User A's 5 tasks are visible.

2. **Given** User A tries to access `/tasks/42` (belonging to User B), **When** API request is made, **Then** response is `403 Forbidden` or `404 Not Found`.

3. **Given** User A tries to delete Task ID 42 (belonging to User B), **When** DELETE request is made, **Then** request is rejected with appropriate error.

---

### Scenario D: Web-Based Task CRUD (Priority: P1)

**Goal**: All Phase I CLI operations available via web interface.

**Why P1**: Feature parity ensures web app fully replaces CLI for task management.

**Acceptance Scenarios**:

1. **Add Task**: **Given** user clicks "New Task", **When** form is submitted with title "Buy groceries" and priority "High", **Then** task appears in list immediately.

2. **List Tasks**: **Given** user has tasks, **When** dashboard loads, **Then** all tasks display in table/card format with ID, Status, Priority, Title.

3. **Complete Task**: **Given** task is pending, **When** user clicks checkbox, **Then** task shows strikethrough and status updates to complete.

4. **Update Task**: **Given** user clicks edit on task, **When** title or priority is changed and saved, **Then** changes reflect immediately.

5. **Delete Task**: **Given** user clicks delete, **When** confirmation is accepted, **Then** task is removed from list.

---

### Scenario E: Modern UX Patterns (Priority: P2)

**Goal**: Professional, responsive interface with modern interaction patterns.

**Acceptance Scenarios**:

1. **Dark Mode**: **Given** user's system is in dark mode, **When** app loads, **Then** dark theme is applied by default.

2. **Toast Notifications**: **Given** user performs any action, **When** action completes, **Then** toast notification appears (not alert dialog).

3. **Optimistic UI**: **Given** user adds task, **When** form is submitted, **Then** task appears in list immediately (before server confirmation).

4. **Loading States**: **Given** data is being fetched, **When** user views page, **Then** skeleton loaders are shown (not spinners).

5. **Empty State**: **Given** user has no tasks, **When** dashboard loads, **Then** friendly illustration and "Create your first task" CTA appears.

---

## 3. Data Model Specification

### Entity: User

```python
from uuid import UUID, uuid4

class User(SQLModel, table=True):
    """User account for authentication and task ownership."""

    id: UUID = Field(default_factory=uuid4, primary_key=True)
    email: str = Field(unique=True, index=True, max_length=255)
    password_hash: str = Field(max_length=255)  # Argon2/bcrypt hashed
    created_at: datetime = Field(default_factory=datetime.utcnow)

    # Relationships
    tasks: list["Task"] = Relationship(back_populates="user")
```

| Field | Type | Constraints | Description |
|-------|------|-------------|-------------|
| `id` | `UUID` | Primary Key, Auto-generated | Unique user identifier (uuid4) |
| `email` | `str` | Unique, Indexed, Max 255 | Login email address |
| `password_hash` | `str` | Not Null, Max 255 | Argon2id or bcrypt hash |
| `created_at` | `datetime` | Default=UTC Now | Account creation timestamp |

---

### Entity: Task (Extended from Phase I)

```python
class Task(SQLModel, table=True):
    """Todo task with user ownership."""

    id: UUID = Field(default_factory=uuid4, primary_key=True)
    title: str = Field(max_length=200)
    priority: int = Field(default=2, ge=1, le=3)
    is_complete: bool = Field(default=False)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime | None = Field(default=None)

    # Foreign Key (UUID reference to User)
    user_id: UUID = Field(foreign_key="user.id", index=True)

    # Relationships
    user: User = Relationship(back_populates="tasks")
```

| Field | Type | Constraints | Description |
|-------|------|-------------|-------------|
| `id` | `UUID` | Primary Key, Auto-generated | Unique task identifier (uuid4) - prevents ID guessing |
| `title` | `str` | Not Null, Max 200 | Task description |
| `priority` | `int` | Default=2, Range 1-3 | 1=High, 2=Medium, 3=Low |
| `is_complete` | `bool` | Default=False | Completion status |
| `created_at` | `datetime` | Default=UTC Now | Creation timestamp |
| `updated_at` | `datetime` | Nullable | Last modification timestamp |
| `user_id` | `UUID` | Foreign Key → User.id, Indexed | Owner reference |

**Cascade Behavior**: When User is deleted, all associated Tasks are cascade deleted.

**UUID Benefits** (per Clarification #1):
- Prevents enumeration attacks (can't guess `/tasks/2` after seeing `/tasks/1`)
- Globally unique across distributed systems
- No sequential ID leakage revealing task count

---

### Database Schema (PostgreSQL)

```sql
-- Enable UUID extension (Neon has this by default)
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- Users table
CREATE TABLE "user" (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    email VARCHAR(255) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

CREATE INDEX idx_user_email ON "user"(email);

-- Tasks table (UUID primary key per Clarification #1)
CREATE TABLE task (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    title VARCHAR(200) NOT NULL,
    priority INTEGER DEFAULT 2 CHECK (priority >= 1 AND priority <= 3),
    is_complete BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE,
    user_id UUID NOT NULL REFERENCES "user"(id) ON DELETE CASCADE
);

CREATE INDEX idx_task_user_id ON task(user_id);
```

---

## 4. API Contract Specification

### Base Configuration

- **Base URL**: `/api/v1`
- **Content-Type**: `application/json`
- **Authentication**: Bearer Token (JWT) in `Authorization` header
- **Error Format**: `{ "detail": "Error message" }`

---

### 4.1 Authentication Endpoints

#### POST `/api/v1/auth/register`

**Description**: Create a new user account.

**Request Body**:
```json
{
  "email": "user@example.com",
  "password": "securePassword123"
}
```

**Validation Rules**:
- `email`: Valid email format, max 255 chars
- `password`: Min 8 chars, max 128 chars

**Response** (201 Created):
```json
{
  "id": "550e8400-e29b-41d4-a716-446655440000",
  "email": "user@example.com",
  "created_at": "2024-12-26T10:00:00Z"
}
```

**Errors**:
| Status | Condition | Response |
|--------|-----------|----------|
| 400 | Invalid email format | `{"detail": "Invalid email format"}` |
| 400 | Password too short | `{"detail": "Password must be at least 8 characters"}` |
| 409 | Email exists | `{"detail": "Email already registered"}` |

---

#### POST `/api/v1/auth/login`

**Description**: Authenticate user and receive JWT token.

**Request Body**:
```json
{
  "email": "user@example.com",
  "password": "securePassword123"
}
```

**Response** (200 OK):
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIs...",
  "token_type": "bearer",
  "expires_in": 3600
}
```

**Errors**:
| Status | Condition | Response |
|--------|-----------|----------|
| 401 | Invalid credentials | `{"detail": "Invalid email or password"}` |

---

#### POST `/api/v1/auth/logout`

**Description**: Invalidate current session/token.

**Headers**: `Authorization: Bearer <token>`

**Response** (200 OK):
```json
{
  "message": "Successfully logged out"
}
```

---

### 4.2 Task Endpoints (Protected)

All task endpoints require `Authorization: Bearer <token>` header.

#### GET `/api/v1/tasks`

**Description**: List all tasks for authenticated user.

**Query Parameters**:
| Param | Type | Default | Description |
|-------|------|---------|-------------|
| `skip` | int | 0 | Pagination offset |
| `limit` | int | 100 | Max items to return |
| `completed` | bool | null | Filter by completion status |
| `priority` | int | null | Filter by priority (1, 2, 3) |

**Response** (200 OK):
```json
{
  "items": [
    {
      "id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
      "title": "Buy groceries",
      "priority": 2,
      "is_complete": false,
      "created_at": "2024-12-26T10:00:00Z",
      "updated_at": null
    }
  ],
  "total": 1,
  "skip": 0,
  "limit": 100
}
```

---

#### POST `/api/v1/tasks`

**Description**: Create a new task for authenticated user.

**Request Body**:
```json
{
  "title": "Buy groceries",
  "priority": 2
}
```

**Validation Rules**:
- `title`: Required, 1-200 chars, non-empty after trim
- `priority`: Optional, default=2, must be 1, 2, or 3

**Response** (201 Created):
```json
{
  "id": "b2c3d4e5-f6a7-8901-bcde-f12345678901",
  "title": "Buy groceries",
  "priority": 2,
  "is_complete": false,
  "created_at": "2024-12-26T10:00:00Z",
  "updated_at": null
}
```

**Errors**:
| Status | Condition | Response |
|--------|-----------|----------|
| 400 | Empty title | `{"detail": "Title cannot be empty"}` |
| 400 | Invalid priority | `{"detail": "Priority must be 1, 2, or 3"}` |
| 401 | No token | `{"detail": "Not authenticated"}` |

---

#### GET `/api/v1/tasks/{task_id}`

**Description**: Get single task by ID.

**Path Parameters**:
- `task_id`: UUID string (e.g., `a1b2c3d4-e5f6-7890-abcd-ef1234567890`)

**Response** (200 OK):
```json
{
  "id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
  "title": "Buy groceries",
  "priority": 2,
  "is_complete": false,
  "created_at": "2024-12-26T10:00:00Z",
  "updated_at": null
}
```

**Errors**:
| Status | Condition | Response |
|--------|-----------|----------|
| 404 | Task not found or not owned | `{"detail": "Task not found"}` |

---

#### PATCH `/api/v1/tasks/{task_id}`

**Description**: Partially update a task.

**Request Body** (all fields optional):
```json
{
  "title": "Updated title",
  "priority": 1,
  "is_complete": true
}
```

**Response** (200 OK):
```json
{
  "id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
  "title": "Updated title",
  "priority": 1,
  "is_complete": true,
  "created_at": "2024-12-26T10:00:00Z",
  "updated_at": "2024-12-26T11:00:00Z"
}
```

**Errors**:
| Status | Condition | Response |
|--------|-----------|----------|
| 400 | No fields provided | `{"detail": "No fields to update"}` |
| 404 | Task not found or not owned | `{"detail": "Task not found"}` |

---

#### DELETE `/api/v1/tasks/{task_id}`

**Description**: Delete a task.

**Response** (204 No Content): Empty body

**Errors**:
| Status | Condition | Response |
|--------|-----------|----------|
| 404 | Task not found or not owned | `{"detail": "Task not found"}` |

---

## 5. Frontend Specification

### 5.1 Project Structure

```
frontend/
├── app/
│   ├── (auth)/
│   │   ├── login/
│   │   │   └── page.tsx
│   │   ├── register/
│   │   │   └── page.tsx
│   │   └── layout.tsx
│   ├── (dashboard)/
│   │   ├── dashboard/
│   │   │   ├── page.tsx
│   │   │   └── loading.tsx
│   │   └── layout.tsx
│   ├── layout.tsx
│   ├── page.tsx
│   └── globals.css
├── components/
│   ├── ui/              # Shadcn components
│   ├── task-card.tsx
│   ├── task-table.tsx
│   ├── task-form.tsx
│   ├── theme-toggle.tsx
│   └── user-nav.tsx
├── lib/
│   ├── api-client.ts
│   ├── auth.ts
│   └── utils.ts
├── hooks/
│   ├── use-tasks.ts
│   └── use-auth.ts
└── middleware.ts
```

---

### 5.2 Page Specifications

#### Landing Page (`/`)

- **Layout**: Marketing page with hero section
- **CTA**: "Get Started" button → `/register`
- **Features**: Brief feature list highlighting task management

---

#### Authentication Pages (`/login`, `/register`)

**Layout**: Centered card on gradient background

**Components**:
- Card container with form
- Input fields with floating labels or placeholder
- Submit button with loading state (spinner + disabled)
- Link to alternate auth page ("Already have account?" / "Create account")

**Validation**:
- Client-side: Zod schema validation
- Real-time error display below inputs
- Disable submit until form is valid

---

#### Dashboard (`/dashboard`) - Protected

**Layout**: App shell with navigation

**Header/Nav**:
- Logo/Brand
- User avatar with dropdown (Profile, Settings, Logout)
- Theme toggle (light/dark)
- Command palette trigger (Ctrl+K) - optional

**Main Content Area**:

**Task Display Options**:
1. **Mobile**: Responsive grid of task cards
2. **Desktop**: Data table with sortable columns

**Task Card Components**:
```
┌─────────────────────────────────────┐
│ [x] Buy groceries                   │
│     ┌─────┐                         │
│     │ Med │ Priority Badge          │
│     └─────┘                         │
│     Created: Dec 26, 2024           │
│                        [Edit] [Del] │
└─────────────────────────────────────┘
```

**Add Task Interaction**:
- Trigger: FAB (mobile) or "New Task" button (desktop)
- Opens: Sheet (slide-over) or Dialog (modal)
- Form fields:
  - Title (text input, required)
  - Priority (select: High, Medium, Low)
- Submit: Creates task and closes modal

**Empty State**:
- Friendly illustration
- "No tasks yet" heading
- "Create your first task" button

---

### 5.3 State Management

**Auth State**:
- Token stored in httpOnly cookie (server-managed)
- User info in React context or Zustand store
- Middleware protects `/dashboard` routes

**Task State**:
- Server state managed via React Query or SWR
- Optimistic updates for mutations
- Automatic refetch on focus

---

### 5.4 API Client (REST/Fetch per Clarification #2)

The frontend communicates with the backend using standard REST calls via the native `fetch` API. This keeps the API contract strict, testable, and reusable.

```typescript
// lib/api-client.ts
const API_BASE = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000/api/v1';

// All task IDs are UUIDs (string format)
type UUID = string;

export const apiClient = {
  // Auth
  register: (data: RegisterData) => fetch(`${API_BASE}/auth/register`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(data),
    credentials: 'include',  // Include HTTP-Only cookies
  }),

  login: (data: LoginData) => fetch(`${API_BASE}/auth/login`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(data),
    credentials: 'include',
  }),

  logout: () => fetch(`${API_BASE}/auth/logout`, {
    method: 'POST',
    credentials: 'include',
  }),

  // Tasks (UUID-based IDs)
  getTasks: (params?: TaskParams) => fetch(`${API_BASE}/tasks?${new URLSearchParams(params)}`, {
    credentials: 'include',
  }),

  createTask: (data: CreateTaskData) => fetch(`${API_BASE}/tasks`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(data),
    credentials: 'include',
  }),

  updateTask: (id: UUID, data: UpdateTaskData) => fetch(`${API_BASE}/tasks/${id}`, {
    method: 'PATCH',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(data),
    credentials: 'include',
  }),

  deleteTask: (id: UUID) => fetch(`${API_BASE}/tasks/${id}`, {
    method: 'DELETE',
    credentials: 'include',
  }),
};
```

**Key Design Choices**:
- `credentials: 'include'` ensures HTTP-Only cookies are sent (per Clarification #3)
- No `Authorization` header needed - auth is cookie-based
- UUID strings for all entity IDs (per Clarification #1)

---

## 6. Non-Functional Requirements

### 6.1 Performance Requirements

| Metric | Target | Measurement |
|--------|--------|-------------|
| API Response (GET /tasks, 100 items) | < 200ms | p95 latency |
| Page Load (Dashboard) | < 2s | First Contentful Paint |
| Time to Interactive | < 3s | Lighthouse TTI |
| Database Query | < 50ms | PostgreSQL EXPLAIN ANALYZE |

---

### 6.2 Security Requirements

| Requirement | Implementation |
|-------------|----------------|
| Password Storage | Argon2id or bcrypt (cost factor 12+) |
| JWT Expiration | 1 hour access token, 7 day refresh |
| **Token Storage** | **HTTP-Only, Secure, SameSite=Strict cookies** (Clarification #3) |
| CORS | Whitelist frontend origin only, credentials: true |
| SQL Injection | Prevented via SQLModel/SQLAlchemy parameterization |
| XSS Protection | HTTP-Only cookies (JS cannot access tokens), React auto-escapes, CSP headers |
| Rate Limiting | 100 requests/minute per IP |
| ID Security | UUIDs prevent enumeration attacks (Clarification #1) |

**HTTP-Only Cookie Strategy** (per Clarification #3):
- Tokens are **never** exposed to JavaScript (mitigates XSS token theft)
- Cookie attributes: `HttpOnly=true`, `Secure=true` (HTTPS only), `SameSite=Strict`
- Backend sets cookie on login response, browser auto-includes on subsequent requests
- Frontend uses `credentials: 'include'` in fetch calls

---

### 6.3 Reliability Requirements

| Metric | Target |
|--------|--------|
| API Uptime | 99.9% |
| Error Rate | < 0.1% |
| Data Durability | 99.999999999% (Neon guarantee) |

---

## 7. SMART Success Evaluations

| ID | Evaluation | Pass Metric | Verification Method |
|----|------------|-------------|---------------------|
| SE-P2-01 | Database Persistence | Tasks survive server restart | 1. Create tasks 2. Restart FastAPI 3. Verify tasks exist |
| SE-P2-02 | Auth Security | Unauthenticated requests rejected | `curl /api/v1/tasks` returns 401 |
| SE-P2-03 | Data Isolation | Users cannot see others' tasks | Create 2 users, verify list separation |
| SE-P2-04 | API Performance | GET /tasks (100 items) < 200ms | Benchmark with `wrk` or `ab` |
| SE-P2-05 | UI Feature Parity | All 5 operations work via UI | Manual test: Add, List, Update, Complete, Delete |
| SE-P2-06 | Password Security | Passwords are hashed | Query DB: `password_hash` column not plaintext |
| SE-P2-07 | Frontend Loads | Dashboard renders without errors | Lighthouse audit passes |
| SE-P2-08 | CRUD Operations | All API endpoints work | Pytest API tests pass |

---

## 8. Implementation Verification Framework

### 8.1 Backend Checklist (FastAPI + SQLModel)

#### Database Setup
- [ ] Configure asyncpg driver for Neon PostgreSQL
- [ ] Create database connection pool with async session
- [ ] Define `User` SQLModel class with all fields
- [ ] Define `Task` SQLModel class with foreign key to User
- [ ] Create database migration scripts (Alembic optional)
- [ ] Implement cascade delete for User → Tasks

#### Authentication Module
- [ ] Implement password hashing (Argon2id or bcrypt)
- [ ] Implement JWT token creation with expiration
- [ ] Create `AuthDeps` dependency for token verification
- [ ] Implement `/auth/register` endpoint
- [ ] Implement `/auth/login` endpoint
- [ ] Implement `/auth/logout` endpoint
- [ ] Add rate limiting to auth endpoints

#### Task Module (CRUD Service)
- [ ] Implement `TaskService.create(user_id, data)`
- [ ] Implement `TaskService.get_all(user_id, filters)`
- [ ] Implement `TaskService.get_by_id(user_id, task_id)`
- [ ] Implement `TaskService.update(user_id, task_id, data)`
- [ ] Implement `TaskService.delete(user_id, task_id)`
- [ ] Ensure all methods filter by `user_id` (data isolation)

#### API Routes
- [ ] Create `/api/v1/auth/*` router
- [ ] Create `/api/v1/tasks/*` router with auth dependency
- [ ] Implement pagination for GET /tasks
- [ ] Add input validation via Pydantic schemas
- [ ] Implement proper HTTP status codes
- [ ] Add OpenAPI documentation

#### Testing
- [ ] Setup test database (SQLite or test PostgreSQL)
- [ ] Test auth endpoints (register, login, logout)
- [ ] Test task CRUD with authenticated user
- [ ] Test data isolation (User A cannot access User B's tasks)
- [ ] Test error cases (invalid input, not found, unauthorized)
- [ ] Performance test: 100 tasks in < 200ms

---

### 8.2 Frontend Checklist (Next.js 16+)

#### Project Setup
- [ ] Initialize Next.js 16 with App Router
- [ ] Configure Tailwind CSS
- [ ] Install and configure Shadcn/UI
- [ ] Setup environment variables for API URL
- [ ] Configure TypeScript strict mode

#### Authentication
- [ ] Build Login page with form validation
- [ ] Build Register page with form validation
- [ ] Implement auth state management (context/store)
- [ ] Create middleware for route protection
- [ ] Implement logout functionality
- [ ] Handle token refresh (if applicable)

#### Dashboard
- [ ] Build dashboard layout with navigation
- [ ] Implement task list display (table/cards)
- [ ] Build task creation form (modal/sheet)
- [ ] Implement task editing
- [ ] Implement task completion toggle
- [ ] Implement task deletion with confirmation
- [ ] Handle empty state
- [ ] Add loading skeletons

#### UX Enhancements
- [ ] Implement dark/light mode toggle
- [ ] Add toast notifications for actions
- [ ] Implement optimistic updates (optional)
- [ ] Add responsive design for mobile
- [ ] Test accessibility (keyboard navigation, ARIA)

---

## 9. Out of Scope (Phase II)

The following are explicitly **NOT** included in Phase II:

- AI chatbot interface
- MCP server integration
- Advanced features (tags, categories, search, filters beyond basic)
- Due dates and reminders
- Recurring tasks
- Kubernetes deployment
- Kafka event streaming
- Mobile native app

---

## 10. Dependencies & Risks

### External Dependencies

| Dependency | Owner | Risk Level |
|------------|-------|------------|
| Neon PostgreSQL | Neon Inc. | Low - established service |
| Better Auth | Community | Medium - verify maintenance |
| Shadcn/UI | Community | Low - copy components locally |

### Technical Risks

| Risk | Impact | Mitigation |
|------|--------|------------|
| Neon cold starts | Slow first query | Connection pooling, keep-alive |
| JWT token theft | Account compromise | httpOnly cookies, short expiry |
| CORS misconfiguration | API blocked | Test cross-origin early |

---

## 11. Phase Traceability

| Phase II Requirement | Phase I Origin | Change Description |
|---------------------|----------------|-------------------|
| Task CRUD | FR-001 to FR-025 | Same operations via REST API (Clarification #2: REST/Fetch) |
| Priority 1-3 | Phase I Clarification #1 | Unchanged |
| ID Generation | Phase I Clarification #2 | Changed from auto-increment to **UUID** (Phase II Clarification #1) |
| Tabular Output | Phase I Clarification #3 | Rich table → HTML/React table |
| <100ms performance | PR-001, PR-002 | Relaxed to <200ms for API |
| Token Storage | N/A (new) | **HTTP-Only cookies** (Phase II Clarification #3) |

---

**Phase Reference**: Phase II (150 points) - Full-Stack Web Application
**Constitution Reference**: FastAPI, SQLModel, Neon PostgreSQL, Better Auth, Next.js 16+, <200ms API performance

---

*Specification Version: 1.1.0 | Created: 2024-12-26 | Clarified: 2024-12-27 | Status: Clarified*
