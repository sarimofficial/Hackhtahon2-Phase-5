---
id: 002
title: AI Chatbot Implementation Plan
stage: plan
date: 2026-01-25
surface: agent
model: claude-sonnet-4-5
feature: 001-ai-chatbot
branch: 001-ai-chatbot
user: system
command: /sp.plan
labels: ["phase-iii", "chatbot", "cohere-api", "implementation-plan", "architecture"]
links:
  spec: specs/001-ai-chatbot/spec.md
  ticket: null
  adr: null
  pr: null
files:
  - specs/001-ai-chatbot/plan.md
  - specs/001-ai-chatbot/research.md
  - specs/001-ai-chatbot/data-model.md
  - specs/001-ai-chatbot/quickstart.md
  - specs/001-ai-chatbot/contracts/chat-endpoint.yaml
  - specs/001-ai-chatbot/contracts/mcp-tools.yaml
tests:
  - None (planning artifacts)
---

## Prompt

AI Todo Chatbot Integration for The Evolution of Todo - Phase III: Full-Stack Web Application Create: A flawless, rigorously sequenced, flagship-grade implementation blueprint that transforms the approved v1_chatbot.spec.md into a breathtakingly intelligent, emotionally delightful, production-ready AI Todo Chatbot seamlessly integrated into the existing full-stack masterpiece. This plan must guide the specialized agents (Database Engineer, MCP Tools Engineer, Chatbot Backend Engineer, Frontend Chatbot Engineer) to deliver absolute perfection: magical natural language task management, secure Cohere-powered reasoning with tool calling, persistent conversations, and a visually stunning, premium chat UI that harmonizes perfectly with the existing flagship design.

Decisions needing documentation: Cohere Model Selection: command-r-plus vs. command-r (choose command-r-plus for superior reasoning and tool-use accuracy). Tool Call Parsing: Strict JSON block extraction vs. regex fallback (choose strict: require Cohere to output valid JSON in code blocks). Multi-Step Chaining: Single Cohere call vs. loop until no tool call (choose loop: execute tools, feed results back to Cohere until final response for complex queries like "List pending then delete the first"). Conversation Persistence: Always new conversation_id if missing vs. single per user (choose optional: create new if not provided, support resuming via ID). Frontend Chat Panel Layout: Slide-in side panel vs. full bottom sheet (choose elegant slide-in from bottom-right with glassmorphic card for premium immersion). Message Rendering: Plain text vs. markdown vs. rich HTML (choose markdown with sanitization for balance of simplicity and expressiveness).

## Response snapshot

Successfully created comprehensive implementation plan with 10 architectural decisions, complete data model, API contracts, and quickstart guide.

**Plan Structure**:
- Summary: High-level overview of chatbot integration approach
- Technical Context: Languages, dependencies, storage, testing, performance goals, constraints
- Constitution Check: Verified compliance with Phase III requirements (all gates passed)
- Project Structure: Documented backend/frontend file organization with NEW/EXISTING markers
- Complexity Tracking: No violations detected
- Phase 0 (Research): 10 architectural decisions documented with rationale and alternatives
- Phase 1 (Data Model & Contracts): Database schema, API contracts, quickstart guide

**10 Architectural Decisions**:
1. Cohere Model Selection: command-r-plus (superior reasoning)
2. Tool Call Parsing: Strict JSON extraction (reliability)
3. Multi-Step Chaining: Iterative loop (intelligence)
4. Conversation Persistence: Optional conversation_id (flexibility)
5. Frontend Layout: Bottom-right slide-in panel (elegance)
6. Message Rendering: Markdown with sanitization (balance)
7. Error Handling: Single retry with graceful errors (resilience)
8. Rate Limiting: Token bucket 60/min (protection)
9. Context Window: 50 messages (efficiency)
10. Parameter Validation: Pydantic models (safety)

**Data Model**:
- New tables: Conversation (id, user_id, created_at, updated_at), Message (id, conversation_id, role, content, tool_calls, created_at)
- Indexes: Optimized for conversation history loading and user queries
- Relationships: User → Conversation → Message
- Migration scripts: Alembic migration provided

**API Contracts**:
- chat-endpoint.yaml: OpenAPI 3.0 spec for POST /api/{user_id}/chat
- mcp-tools.yaml: 6 MCP tool definitions (add_task, list_tasks, complete_task, update_task, delete_task, get_current_user)
- Complete with examples, error responses, security requirements

**Quickstart Guide**:
- Backend setup: Install dependencies, configure env vars, run migrations
- Frontend setup: Install ChatKit, configure env vars
- Testing instructions: 5 test scenarios with expected responses
- Troubleshooting: Common issues and solutions

**Files Created**:
- specs/001-ai-chatbot/plan.md (comprehensive implementation plan, 732 lines)
- specs/001-ai-chatbot/research.md (architectural decisions with implementation notes)
- specs/001-ai-chatbot/data-model.md (database schema with SQLModel definitions)
- specs/001-ai-chatbot/quickstart.md (setup and testing guide)
- specs/001-ai-chatbot/contracts/chat-endpoint.yaml (OpenAPI spec)
- specs/001-ai-chatbot/contracts/mcp-tools.yaml (MCP tool definitions)

**ADR Recommendations**:
Suggested documenting 3 major architectural decisions:
1. Cohere Model Selection (command-r-plus vs command-r)
2. Multi-Step Tool Chaining Strategy (iterative loop)
3. Conversation Persistence Model (optional conversation_id)

## Outcome

- ✅ Impact: Complete implementation plan created with all Phase 0 and Phase 1 artifacts, ready for `/sp.tasks` phase
- 🧪 Tests: None (planning artifacts, no code)
- 📁 Files: 6 files created (plan.md, research.md, data-model.md, quickstart.md, 2 contract files)
- 🔁 Next prompts: Run `/sp.tasks` to generate detailed task breakdown, optionally `/sp.adr` to document architectural decisions
- 🧠 Reflection: Successfully transformed high-level specification into detailed implementation blueprint with clear architectural decisions, comprehensive data model, and actionable setup instructions. Plan balances technical rigor with practical implementation guidance.

## Evaluation notes (flywheel)

- Failure modes observed: None - all planning artifacts created successfully with comprehensive detail
- Graders run and results (PASS/FAIL): PASS - Constitution check passed, all 10 decisions documented with rationale, data model complete with migrations, API contracts comprehensive with examples
- Prompt variant (if applicable): Standard planning workflow with emphasis on architectural decision documentation and implementation guidance
- Next experiment (smallest change to try): Proceed with `/sp.tasks` to break down implementation into testable, executable tasks organized by user story priority
