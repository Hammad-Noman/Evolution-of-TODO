---
id: 001
title: ADR Phase II Full-Stack Architecture
stage: plan
date: 2024-12-27
surface: agent
model: claude-sonnet-4-5-20250929
feature: 002-fullstack-web-app
branch: master
user: Noman Fattani
command: /sp.adr
labels: ["adr", "architecture", "phase-ii", "security"]
links:
  spec: specs/002-fullstack-web-app/spec.md
  ticket: null
  adr: history/adr/003-phase-ii-fullstack-architecture.md
  pr: null
files:
  - history/adr/003-phase-ii-fullstack-architecture.md
tests:
  - N/A (documentation artifact)
---

## Prompt

/sp.adr

ADR 002: Phase II Full-Stack Architecture
Date: 2025-12-25

Status: Accepted

Deciders: Project Architect, Claude Code AI

Context: Evolution from CLI to a secure, persistent Web Application.

Decisions
Identity Strategy: All database entities (User, Task) will use UUIDs as primary keys instead of integers.

Authentication Storage: Session tokens (JWT) will be stored exclusively in HTTP-Only Cookies to prevent XSS attacks.

Frontend-Backend Protocol: The Next.js frontend will communicate with the FastAPI backend via strict REST API calls (fetch), treating the backend as an independent microservice.

Consequences
Positive: significantly hardens security (no ID enumeration, XSS protection) and ensures the backend remains a reusable, independent API service.

Negative: slightly increases complexity in testing (mocking UUIDs) and frontend implementation (cookie handling vs. simple localStorage).

Alternatives: Integer IDs (Rejected: Security risk), LocalStorage (Rejected: XSS risk), Server Actions for DB (Rejected: Tight coupling).

## Response snapshot

Created ADR-003: Phase II Full-Stack Architecture documenting three clustered architectural decisions:
1. UUID Primary Keys - Prevents enumeration attacks, globally unique
2. HTTP-Only Cookies - Eliminates XSS token theft vulnerability
3. Strict REST Protocol - Maintains backend independence as reusable service

ADR includes detailed consequences (positive/negative), rejected alternatives with rationale, and references to spec, plan, and OWASP guidelines.

## Outcome

- Impact: Created permanent architectural record for Phase II security decisions
- Tests: N/A (documentation artifact)
- Files: 1 created (history/adr/003-phase-ii-fullstack-architecture.md)
- Next prompts: /sp.tasks to generate implementation tasks
- Reflection: Clustered three related decisions into single ADR per best practices

## Evaluation notes (flywheel)

- Failure modes observed: None - decisions were already clustered in user input
- Graders run and results (PASS/FAIL): PASS - ADR documents clustered decisions with alternatives and tradeoffs
- Prompt variant (if applicable): Standard ADR creation workflow
- Next experiment: N/A
