# Phase II Implementation Tasks: Full-Stack Web Application

**Feature Branch**: `002-fullstack-web-app`
**Created**: 2024-12-27
**Status**: Ready for Implementation
**Spec Reference**: [spec.md](spec.md) v1.1.0
**Plan Reference**: [plan.md](plan.md) v1.0.0

---

## Task Organization Strategy

Tasks are organized by **User Scenario** (from spec.md) to enable independent, testable increments:

| Phase | Scenario | Priority | Goal |
|-------|----------|----------|------|
| Phase 1 | Setup | N/A | Project initialization |
| Phase 2 | Foundation | N/A | Blocking prerequisites |
| Phase 3 | Scenario A | P0 | User Authentication |
| Phase 4 | Scenario B+C | P0 | Persistent Task Storage + Data Isolation |
| Phase 5 | Scenario D | P1 | Web-Based Task CRUD |
| Phase 6 | Scenario E | P2 | Modern UX Patterns |
| Phase 7 | Polish | N/A | Cross-cutting concerns |

**MVP Scope**: Phase 1-5 (Auth + Task Management)

---

## Phase 1: Project Setup & Configuration

**Goal**: Initialize monorepo structure with backend and frontend projects

**Independent Test**: Project builds without errors, dependencies installed

### Backend Setup Tasks

- [x] T001 Create `backend/` directory structure
  - Create: `backend/app/`, `backend/tests/`, `backend/app/models/`, `backend/app/schemas/`, `backend/app/services/`, `backend/app/routers/`, `backend/app/dependencies/`, `backend/app/utils/`

- [x] T002 Initialize backend project with UV
  - Create: `backend/pyproject.toml`
  - Dependencies: `fastapi>=0.109.0`, `uvicorn[standard]>=0.27.0`, `sqlmodel>=0.0.14`, `asyncpg>=0.29.0`, `pydantic-settings>=2.1.0`, `python-jose[cryptography]>=3.3.0`, `passlib[bcrypt]>=1.7.4`, `argon2-cffi>=23.1.0`
  - Dev dependencies: `pytest>=7.4.0`, `pytest-asyncio>=0.21.0`, `httpx>=0.25.0`, `pytest-cov>=4.1.0`, `ruff>=0.1.0`, `black>=23.0.0`

- [x] T003 [P] Create backend environment configuration
  - Create: `backend/app/config.py`
  - Implement: `Settings` class using `pydantic-settings` for `DATABASE_URL`, `JWT_SECRET_KEY`, `JWT_ALGORITHM`, `ACCESS_TOKEN_EXPIRE_MINUTES`, `FRONTEND_URL`, `ENVIRONMENT`
  - Create: `backend/.env.example` with template values

- [x] T004 [P] Create backend README with setup instructions
  - Create: `backend/README.md`
  - Document: Installation, environment setup, running dev server, running tests

### Frontend Setup Tasks

- [x] T005 Initialize Next.js 16 project with App Router
  - Run: `npx create-next-app@latest frontend --typescript --tailwind --app --no-src-dir --import-alias @/*`
  - Clean up: Remove default boilerplate from `frontend/app/page.tsx`

- [x] T006 [P] Configure Shadcn/UI
  - Run: `npx shadcn-ui@latest init` in `frontend/`
  - Install components: `button`, `input`, `card`, `dialog`, `sonner`, `dropdown-menu`, `skeleton`, `form`, `label`, `badge`, `checkbox`

- [x] T007 [P] Install frontend dependencies
  - Install: `@tanstack/react-query@^5.0.0`, `zod@^3.22.0`, `react-hook-form@^7.49.0`, `date-fns@^3.0.0`
  - Update: `frontend/package.json`

- [x] T008 [P] Create frontend environment configuration
  - Create: `frontend/.env.local.example`
  - Add: `NEXT_PUBLIC_API_URL=http://localhost:8000/api/v1`

- [x] T009 [P] Create frontend README with setup instructions
  - Create: `frontend/README.md`
  - Document: Installation, environment setup, running dev server, building for production

---

## Phase 2: Foundational Infrastructure (Blocking)

**Goal**: Database connection, models, and security utilities

**Independent Test**: Database connects, models create tables, auth utilities work in isolation

### Database & Models

- [x] T010 Configure Neon database connection
  - Create: `backend/app/database.py`
  - Implement: Async SQLAlchemy engine with `asyncpg`, connection pooling, `get_session` dependency
  - Reference: ADR-003 (UUID strategy)

- [x] T011 [P] Create User model with UUID
  - Create: `backend/app/models/user.py`
  - Implement: `User(SQLModel, table=True)` with `id: UUID`, `email: str`, `password_hash: str`, `created_at: datetime`
  - Constraints: Email unique, indexed

- [x] T012 [P] Create Task model with UUID
  - Create: `backend/app/models/task.py`
  - Implement: `Task(SQLModel, table=True)` with `id: UUID`, `title: str`, `priority: int`, `is_complete: bool`, `created_at: datetime`, `updated_at: datetime`, `user_id: UUID` (FK)
  - Relationships: `user: User = Relationship(back_populates="tasks")`
  - Reference: ADR-003 (UUID strategy), Spec clarification #1

- [x] T013 Create database table initialization script
  - Create: `backend/app/main.py` (FastAPI app)
  - Implement: `lifespan` context manager to create tables on startup
  - Add: CORS middleware with `allow_credentials=True`, `allow_origins=[FRONTEND_URL]`

### Security Utilities

- [x] T014 [P] Implement password hashing utilities
  - Create: `backend/app/utils/security.py`
  - Implement: `hash_password(password: str) -> str` using Argon2id
  - Implement: `verify_password(plain: str, hashed: str) -> bool`
  - Reference: ADR-003, RD-002 from plan.md

- [x] T015 [P] Implement JWT token utilities
  - Update: `backend/app/utils/security.py`
  - Implement: `create_access_token(data: dict, expires_delta: timedelta) -> str`
  - Implement: `decode_access_token(token: str) -> dict` with exception handling
  - Reference: ADR-003 (HTTP-Only cookies), RD-003 from plan.md

---

## Phase 3: Scenario A - User Authentication (P0)

**Goal**: Users can register, login, and logout with secure JWT cookies

**Independent Test**:
- ✅ User can register with valid email/password
- ✅ User can login and receive HTTP-Only cookie
- ✅ User can logout and cookie is cleared
- ✅ Invalid credentials return 401
- ✅ Duplicate email returns 409

### Pydantic Schemas

- [x] T016 [P] [US-A] Create authentication request/response schemas
  - Create: `backend/app/schemas/auth.py`
  - Implement: `UserRegister(email, password)`, `UserLogin(email, password)`, `UserResponse(id, email, created_at)`, `Token(access_token, token_type)`

### Business Logic

- [x] T017 [US-A] Implement AuthService
  - Create: `backend/app/services/auth.py`
  - Implement: `register_user(session, email, password) -> User` - check duplicate, hash password, create user
  - Implement: `authenticate_user(session, email, password) -> User | None` - verify credentials
  - Depends on: T010, T011, T014

### API Endpoints

- [x] T018 [US-A] Implement registration endpoint
  - Create: `backend/app/routers/auth.py`
  - Endpoint: `POST /api/v1/auth/register`
  - Returns: `201 Created` with `UserResponse`, or `409 Conflict` if email exists
  - Depends on: T016, T017

- [x] T019 [US-A] Implement login endpoint with HTTP-Only cookie
  - Update: `backend/app/routers/auth.py`
  - Endpoint: `POST /api/v1/auth/login`
  - Action: Authenticate user, create JWT, set HTTP-Only cookie in response
  - Cookie settings: `httponly=True`, `secure=True` (prod), `samesite='lax'`, `max_age=3600`
  - Returns: `200 OK` with `Token`, or `401 Unauthorized`
  - Reference: ADR-003 (HTTP-Only cookies), Spec clarification #3
  - Depends on: T015, T017

- [x] T020 [P] [US-A] Implement logout endpoint
  - Update: `backend/app/routers/auth.py`
  - Endpoint: `POST /api/v1/auth/logout`
  - Action: Clear cookie by setting `max_age=0`
  - Returns: `200 OK`

- [x] T021 [US-A] Create auth dependency for protected routes
  - Create: `backend/app/dependencies/auth.py`
  - Implement: `get_current_user(cookie: str = Cookie(alias="access_token"))` dependency
  - Validates JWT from cookie, fetches user from DB, raises `401` if invalid
  - Returns: `User` object
  - Depends on: T015, T011

- [x] T022 [US-A] Register auth router in main app
  - Update: `backend/app/main.py`
  - Add: `app.include_router(auth_router, prefix="/api/v1/auth", tags=["auth"])`
  - Depends on: T018-T020

### Frontend Auth UI

- [x] T023 [P] [US-A] Create TypeScript types for auth
  - Create: `frontend/types/index.ts`
  - Define: `User`, `LoginCredentials`, `RegisterCredentials`, `AuthResponse`

- [x] T024 [P] [US-A] Create API client with credentials
  - Create: `frontend/lib/api-client.ts`
  - Implement: Base fetch wrapper with `credentials: 'include'`
  - Implement: `authApi.register()`, `authApi.login()`, `authApi.logout()`
  - Reference: ADR-003 (REST protocol), Spec clarification #2

- [x] T025 [P] [US-A] Create useAuth hook
  - Create: `frontend/hooks/use-auth.ts`
  - Implement: Auth state management (user, loading, error)
  - Implement: `login()`, `logout()`, `register()` functions
  - Use: TanStack Query for server state

- [x] T026 [US-A] Create auth layout component
  - Create: `frontend/app/(auth)/layout.tsx`
  - Design: Centered card on gradient background

- [x] T027 [US-A] Build login page
  - Create: `frontend/app/(auth)/login/page.tsx`
  - Components: Login form with email/password inputs, React Hook Form + Zod validation
  - Action: Call `login()` from useAuth, redirect to `/dashboard` on success
  - Depends on: T024, T025, T026

- [x] T028 [P] [US-A] Build register page
  - Create: `frontend/app/(auth)/register/page.tsx`
  - Components: Register form with email/password (8+ chars) inputs, validation
  - Action: Call `register()`, show success toast, redirect to `/login`
  - Depends on: T024, T025, T026

- [x] T029 [US-A] Create route protection middleware
  - Create: `frontend/middleware.ts`
  - Implement: Check for auth cookie, redirect to `/login` if missing on protected routes
  - Protected paths: `/dashboard/*`

---

## Phase 4: Scenario B+C - Persistent Tasks + Data Isolation (P0)

**Goal**: Tasks persist in database, isolated per user

**Independent Test**:
- ✅ User can create task, task saves to DB
- ✅ Server restart preserves tasks
- ✅ User A cannot see/modify User B's tasks
- ✅ All task endpoints enforce user_id filtering

### Pydantic Schemas

- [x] T030 [P] [US-BC] Create task request/response schemas
  - Create: `backend/app/schemas/task.py`
  - Implement: `TaskCreate(title, priority)`, `TaskUpdate(title?, priority?, is_complete?)`, `TaskResponse(id, title, priority, is_complete, created_at, updated_at)`, `TaskListResponse(items, total, skip, limit)`

### Business Logic

- [x] T031 [US-BC] Implement TaskService with data isolation
  - Create: `backend/app/services/task.py`
  - Implement: `create_task(session, user_id, data) -> Task`
  - Implement: `get_tasks(session, user_id, skip, limit, filters) -> list[Task]` - MUST filter by `user_id`
  - Implement: `get_task_by_id(session, user_id, task_id) -> Task | None` - MUST filter by `user_id`
  - Implement: `update_task(session, user_id, task_id, data) -> Task` - MUST filter by `user_id`, raise 404 if not found/not owned
  - Implement: `delete_task(session, user_id, task_id) -> bool` - MUST filter by `user_id`, raise 404 if not found/not owned
  - Reference: Spec Scenario C (data isolation)
  - Depends on: T012, T030

### API Endpoints

- [x] T032 [P] [US-BC] Implement GET /tasks endpoint
  - Create: `backend/app/routers/tasks.py`
  - Endpoint: `GET /api/v1/tasks` (protected)
  - Query params: `skip: int = 0`, `limit: int = 100`, `completed: bool | None = None`, `priority: int | None = None`
  - Returns: `TaskListResponse` with pagination
  - Depends on: T021, T031

- [x] T033 [P] [US-BC] Implement POST /tasks endpoint
  - Update: `backend/app/routers/tasks.py`
  - Endpoint: `POST /api/v1/tasks` (protected)
  - Body: `TaskCreate`
  - Returns: `201 Created` with `TaskResponse`
  - Depends on: T021, T031

- [x] T034 [P] [US-BC] Implement GET /tasks/{id} endpoint
  - Update: `backend/app/routers/tasks.py`
  - Endpoint: `GET /api/v1/tasks/{task_id}` (protected)
  - Returns: `TaskResponse` or `404`
  - Enforces: User ownership check
  - Depends on: T021, T031

- [x] T035 [P] [US-BC] Implement PATCH /tasks/{id} endpoint
  - Update: `backend/app/routers/tasks.py`
  - Endpoint: `PATCH /api/v1/tasks/{task_id}` (protected)
  - Body: `TaskUpdate`
  - Returns: `200 OK` with `TaskResponse`, or `404`
  - Enforces: User ownership check
  - Depends on: T021, T031

- [x] T036 [P] [US-BC] Implement DELETE /tasks/{id} endpoint
  - Update: `backend/app/routers/tasks.py`
  - Endpoint: `DELETE /api/v1/tasks/{task_id}` (protected)
  - Returns: `204 No Content`, or `404`
  - Enforces: User ownership check
  - Depends on: T021, T031

- [x] T037 [US-BC] Register tasks router in main app
  - Update: `backend/app/main.py`
  - Add: `app.include_router(tasks_router, prefix="/api/v1/tasks", tags=["tasks"])`
  - Depends on: T032-T036

### Backend Testing

- [x] T038 [P] [US-BC] Create pytest fixtures for testing
  - Create: `backend/tests/conftest.py`
  - Fixtures: `async_session` (test DB), `test_client` (FastAPI TestClient), `test_user` (authenticated user)

- [x] T039 [P] [US-BC] Write auth integration tests
  - Create: `backend/tests/integration/test_auth.py`
  - Tests: Register success, register duplicate email (409), login success, login invalid credentials (401), logout
  - Depends on: T038

- [x] T040 [P] [US-BC] Write task CRUD integration tests
  - Create: `backend/tests/integration/test_tasks.py`
  - Tests: Create task, get tasks, get task by ID, update task, delete task, 401 without auth
  - Depends on: T038

- [x] T041 [P] [US-BC] Write data isolation tests
  - Update: `backend/tests/integration/test_tasks.py`
  - Tests: User A cannot access User B's tasks (404), User A cannot modify User B's tasks (404)
  - Reference: Spec Scenario C (data isolation)
  - Depends on: T038, T040

---

## Phase 5: Scenario D - Web-Based Task CRUD (P1)

**Goal**: All CLI operations available via modern web UI

**Independent Test**:
- ✅ User can add task via UI
- ✅ User can view all tasks in table/card format
- ✅ User can mark task complete
- ✅ User can edit task
- ✅ User can delete task

### Frontend API Integration

- [ ] T042 [P] [US-D] Create task TypeScript types
  - Update: `frontend/types/index.ts`
  - Define: `Task`, `TaskCreate`, `TaskUpdate`, `TaskFilters`, `TaskListResponse`

- [ ] T043 [P] [US-D] Implement task API client functions
  - Update: `frontend/lib/api-client.ts`
  - Implement: `tasksApi.getAll()`, `tasksApi.create()`, `tasksApi.update()`, `tasksApi.delete()`, `tasksApi.getById()`
  - All requests: `credentials: 'include'`

- [ ] T044 [P] [US-D] Create useTasks hook with TanStack Query
  - Create: `frontend/hooks/use-tasks.ts`
  - Implement: `useTasksQuery()` (list), `useCreateTask()`, `useUpdateTask()`, `useDeleteTask()`
  - Configure: Cache invalidation on mutations
  - Depends on: T043

### Dashboard Layout

- [ ] T045 [US-D] Create dashboard layout (app shell)
  - Create: `frontend/app/(dashboard)/layout.tsx`
  - Components: Header, sidebar skeleton, main content area

- [ ] T046 [P] [US-D] Build header component
  - Create: `frontend/components/layout/header.tsx`
  - Components: Logo, user avatar, dropdown menu (Profile, Settings, Logout)
  - Depends on: T025

- [ ] T047 [P] [US-D] Build user navigation dropdown
  - Create: `frontend/components/layout/user-nav.tsx`
  - Components: Avatar with Shadcn DropdownMenu, logout action
  - Depends on: T025

### Task Components

- [ ] T048 [P] [US-D] Create TaskCard component
  - Create: `frontend/components/tasks/task-card.tsx`
  - Props: `task: Task`, `onComplete`, `onUpdate`, `onDelete`
  - Design: Card with checkbox, title, priority badge, edit/delete actions
  - Depends on: T042

- [ ] T049 [P] [US-D] Create TaskList component
  - Create: `frontend/components/tasks/task-list.tsx`
  - Props: `tasks: Task[]`
  - Design: Responsive grid (mobile) or table (desktop) of TaskCard components
  - Depends on: T048

- [ ] T050 [P] [US-D] Create TaskForm component (dialog)
  - Create: `frontend/components/tasks/task-form.tsx`
  - Form: Title (required), Priority select (High/Med/Low), React Hook Form + Zod
  - Modes: Create and Edit
  - Depends on: T042

- [ ] T051 [P] [US-D] Create empty state component
  - Create: `frontend/components/tasks/task-empty.tsx`
  - Design: Illustration, "No tasks yet" message, "Create your first task" CTA
  - Reference: Spec Scenario E.5

### Dashboard Page

- [ ] T052 [US-D] Implement dashboard page with task management
  - Create: `frontend/app/(dashboard)/dashboard/page.tsx`
  - Features: Fetch tasks on load, "New Task" button opens TaskForm dialog, task actions (complete/edit/delete)
  - Hooks: `useTasks()`, `useCreateTask()`, `useUpdateTask()`, `useDeleteTask()`
  - Components: TaskList, TaskForm, TaskEmpty (conditional)
  - Depends on: T044, T045, T048-T051

- [ ] T053 [P] [US-D] Create loading state for dashboard
  - Create: `frontend/app/(dashboard)/dashboard/loading.tsx`
  - Design: Skeleton loaders (Shadcn Skeleton) for task cards
  - Reference: Spec Scenario E.4

---

## Phase 6: Scenario E - Modern UX Patterns (P2)

**Goal**: Professional, responsive interface with modern interactions

**Independent Test**:
- ✅ Dark mode works based on system preference
- ✅ Toast notifications appear on actions
- ✅ Optimistic updates for checkboxes
- ✅ Loading skeletons appear during data fetch
- ✅ Empty state displays when no tasks

### UX Enhancements

- [x] T054 [P] [US-E] Implement dark/light mode toggle
  - Create: `frontend/components/theme-provider.tsx`
  - Create: `frontend/components/theme-toggle.tsx`
  - Implement: Theme provider with system preference detection
  - Add: Theme toggle button in header
  - Reference: Spec Scenario E.1
  - Depends on: T046

- [x] T055 [P] [US-E] Add toast notifications for all actions
  - Update: `frontend/hooks/use-tasks.ts`
  - Add: Toast success/error messages for create, update, delete actions
  - Use: Shadcn toast component (Sonner)
  - Reference: Spec Scenario E.2

- [x] T056 [P] [US-E] Implement optimistic UI updates
  - Update: `frontend/hooks/use-tasks.ts`
  - Configure: TanStack Query optimistic updates for task completion toggle
  - Behavior: UI updates immediately, rollback on error
  - Reference: Spec Scenario E.3

- [x] T057 [P] [US-E] Add responsive design styles
  - Update: `frontend/app/(dashboard)/dashboard/page.tsx`
  - Implement: Tailwind responsive classes (mobile-first)
  - Test: Mobile (320px), tablet (768px), desktop (1024px+)
  - Depends on: T048, T049

---

## Phase 7: Polish & Cross-Cutting Concerns

**Goal**: Production-ready application with complete testing and documentation

**Independent Test**:
- ✅ All SMART Success Evals pass (SE-P2-01 to SE-P2-08)
- ✅ Performance target met (<200ms API)
- ✅ Security audit passes
- ✅ Code coverage >80%

### Testing & Verification

- [ ] T058 [P] Write unit tests for security utilities
  - Create: `backend/tests/unit/test_utils.py`
  - Tests: Password hashing, JWT creation/decoding
  - Depends on: T014, T015

- [ ] T059 [P] Write unit tests for services
  - Create: `backend/tests/unit/test_services.py`
  - Tests: AuthService and TaskService logic
  - Depends on: T017, T031

- [ ] T060 [P] Run SE-P2-01 (Database Persistence)
  - Test: Create tasks → restart server → verify tasks exist
  - Reference: Spec SMART Eval SE-P2-01

- [ ] T061 [P] Run SE-P2-02 (Auth Security)
  - Test: `curl /api/v1/tasks` without token → verify 401
  - Reference: Spec SMART Eval SE-P2-02

- [ ] T062 [P] Run SE-P2-03 (Data Isolation)
  - Test: Create 2 users, verify User A cannot see User B's tasks
  - Reference: Spec SMART Eval SE-P2-03

- [ ] T063 [P] Run SE-P2-04 (API Performance)
  - Test: Benchmark GET /tasks with 100 items → verify <200ms p95
  - Tool: `wrk` or `ab`
  - Reference: Spec SMART Eval SE-P2-04

- [ ] T064 [P] Run SE-P2-05 (UI Feature Parity)
  - Test: Manual verification of Add, List, Update, Complete, Delete in UI
  - Reference: Spec SMART Eval SE-P2-05

- [ ] T065 [P] Run SE-P2-06 (Password Security)
  - Test: Query DB, verify `password_hash` column contains hashed value
  - Reference: Spec SMART Eval SE-P2-06

- [ ] T066 [P] Run SE-P2-07 (Frontend Loads)
  - Test: Run Lighthouse audit on dashboard
  - Reference: Spec SMART Eval SE-P2-07

- [ ] T067 [P] Run SE-P2-08 (CRUD Operations)
  - Test: Run `pytest` with coverage → verify all tests pass
  - Reference: Spec SMART Eval SE-P2-08

### Documentation & Deployment

- [ ] T068 [P] Update backend README with API documentation
  - Update: `backend/README.md`
  - Add: API endpoints, authentication flow, deployment steps

- [ ] T069 [P] Update frontend README with deployment guide
  - Update: `frontend/README.md`
  - Add: Build steps, environment variables, Vercel deployment

- [ ] T070 [P] Create root README for monorepo
  - Create: `README.md` (root)
  - Content: Project overview, architecture diagram, setup instructions, tech stack

- [ ] T071 [P] Generate OpenAPI documentation
  - Update: `backend/app/main.py`
  - Configure: FastAPI automatic OpenAPI generation
  - Endpoint: `/docs` (Swagger UI), `/redoc` (ReDoc)

---

## Task Summary

| Phase | Task Range | Count | Parallelizable |
|-------|-----------|-------|----------------|
| Phase 1: Setup | T001-T009 | 9 | 7 parallel |
| Phase 2: Foundation | T010-T015 | 6 | 4 parallel |
| Phase 3: Auth (US-A) | T016-T029 | 14 | 9 parallel |
| Phase 4: Tasks+Isolation (US-BC) | T030-T041 | 12 | 10 parallel |
| Phase 5: Web UI (US-D) | T042-T053 | 12 | 11 parallel |
| Phase 6: UX (US-E) | T054-T057 | 4 | 4 parallel |
| Phase 7: Polish | T058-T071 | 14 | 14 parallel |
| **Total** | **T001-T071** | **71** | **59 (83%)** |

---

## Dependency Graph (User Scenario Completion Order)

```
Phase 1 (Setup)
    │
    ├──► Phase 2 (Foundation: DB, Models, Security)
    │           │
    │           ├──► Phase 3 (Scenario A: Authentication) ──┐
    │           │                                            │
    │           └──► Phase 4 (Scenario B+C: Tasks + Isolation) ──┐
    │                                                        │    │
    │                                                        ▼    ▼
    └──► Phase 5 (Scenario D: Web UI) ◄──────────────── (Depends on Phase 3+4)
                │
                ├──► Phase 6 (Scenario E: UX Enhancements)
                │
                └──► Phase 7 (Polish & Testing)
```

**Critical Path**: Phase 1 → Phase 2 → Phase 3 → Phase 4 → Phase 5 → Phase 7

**Parallel Opportunities**:
- Within Phase 1: T002-T004 (backend) || T005-T009 (frontend)
- Within Phase 2: T011, T012, T014, T015 (all parallel after T010)
- Phase 3 frontend (T023-T028) can start after Phase 2, parallel with Phase 3 backend
- Phase 4 frontend integration (T042-T044) can start while Phase 4 backend (T030-T037) is in progress
- Phase 6 tasks all parallel
- Phase 7 tasks all parallel

---

## Parallel Execution Examples

### Example 1: Backend + Frontend Setup (Phase 1)

```bash
# Terminal 1: Backend setup
cd backend
uv init
uv add fastapi uvicorn sqlmodel asyncpg pydantic-settings python-jose passlib argon2-cffi
# Tasks: T001, T002, T003, T004

# Terminal 2: Frontend setup (parallel)
npx create-next-app@latest frontend
cd frontend
npx shadcn-ui@latest init
npm install @tanstack/react-query zod react-hook-form
# Tasks: T005, T006, T007, T008, T009
```

### Example 2: Auth Backend + Frontend (Phase 3)

```bash
# Terminal 1: Backend auth API
# Tasks: T016, T017, T018, T019, T020, T021, T022

# Terminal 2: Frontend auth UI (can start after T016 completes)
# Tasks: T023, T024, T025, T026, T027, T028, T029
```

---

## MVP Delivery Strategy

**MVP (Phases 1-5)**: Core authentication and task management
- User can register, login, logout
- User can create, view, update, delete tasks
- Tasks persist in database
- Data is isolated per user

**Enhancement (Phase 6)**: Modern UX patterns
- Dark mode
- Toast notifications
- Optimistic UI
- Responsive design

**Production-Ready (Phase 7)**: Testing and polish
- Full test coverage
- Performance validation
- Security audit
- Documentation complete

---

## Implementation Notes

1. **UUID Enforcement**: All models MUST use `UUID` for primary keys (ADR-003, Clarification #1)
2. **HTTP-Only Cookies**: Auth tokens MUST be stored in HTTP-Only cookies (ADR-003, Clarification #3)
3. **Data Isolation**: All task queries MUST filter by `current_user.id` (Spec Scenario C)
4. **Performance Target**: API responses MUST complete in <200ms p95 (Spec NFR 6.1)
5. **REST Protocol**: Frontend MUST use native `fetch` with `credentials: 'include'` (ADR-003, Clarification #2)

---

**Tasks Version**: 1.0.0 | **Created**: 2024-12-27 | **Status**: Ready for Implementation

---

*Next Step*: Run `/sp.implement` to begin execution, or start with Phase 1 manually.
