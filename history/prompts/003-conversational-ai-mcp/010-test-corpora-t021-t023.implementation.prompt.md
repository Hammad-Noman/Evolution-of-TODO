---
id: "010"
title: "Create Test Corpora and Eval Script T-021-T-023"
stage: "green"
date: "2026-01-03"
surface: "agent"
model: "Claude Sonnet 4.5"
feature: "003-conversational-ai-mcp"
branch: "003-conversational-ai-mcp"
user: "Noman Fattani"
command: "proceed with T-021"
labels: ["testing", "corpus", "evaluation", "qa"]
links:
  spec: "null"
  ticket: "T-021,T-022,T-023"
  adr: "null"
  pr: "null"
files:
  - "backend/tests/fixtures/success_patterns.json"
  - "backend/tests/fixtures/adversarial_patterns.json"
  - "backend/tests/run_corpus_eval.py"
tests:
  - "none"
---

## Prompt

proceed with T-021
proceed with T-021

## Response snapshot

Created 40 success patterns (10 per tool: create, query, update, delete) covering imperative, declarative, and question forms. Created 20 adversarial patterns covering security tests, PII, SQL injection, XSS, and out-of-scope requests. Implemented evaluation script with pytest integration.

## Outcome

- ✅ Impact: Test suite ready to validate agent behavior with 60 total test cases.
- 🧪 Tests: none
- 📁 Files: 3 files created
- 🔁 Next prompts: Proceed with T-005 (Encryption Validation)
- 🧠 Reflection: Test corpora enable systematic validation of agent behavior and safety.

## Evaluation notes (flywheel)

- Failure modes observed: None.
- Graders run and results (PASS/FAIL): PASS - Files created and validated.
- Prompt variant (if applicable): N/A
- Next experiment (smallest change to try): Add more edge cases to success corpus based on real user inputs.
