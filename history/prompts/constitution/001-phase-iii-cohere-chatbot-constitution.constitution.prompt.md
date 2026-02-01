---
id: 001
title: Phase III Cohere Chatbot Constitution
stage: constitution
date: 2026-01-25
surface: agent
model: claude-sonnet-4-5
feature: none
branch: none
user: system
command: /sp.constitution
labels: ["phase-iii", "cohere-api", "chatbot", "mcp-tools", "constitution"]
links:
  spec: null
  ticket: null
  adr: null
  pr: null
files:
  - .specify/memory/constitution.md
tests:
  - None (constitution document)
---

## Prompt

AI Todo Chatbot Integration for The Evolution of Todo - Phase III: Full-Stack Web Application

Target audience: Hackathon judges evaluating cutting-edge agentic AI integrations, developers building intelligent productivity tools, and AI agents (Claude Code) implementing via Spec-Kit Plus in a (e.g., "Who am I?" → "Logged in as example@email.com"), confirmations, error handling, and graceful responses.

Integrates seamlessly into existing backend: single stateless /api/{user_id}/chat endpoint, MCP tools exposed, Cohere API for AI reasoning/tool invocation.

Adapts OpenAI-style agent behavior to Cohere API: use Cohere's chat endpoint for multi-turn conversations with tool calls.

Ensures multi-user security: JWT auth for user_id, task isolation, conversation persistence per user.

Generates a complete Markdown file (constitution.md) version v3.0 placed at repository root — ready to guide all Phase III specs, plans, agents, and implementations.

Resulting chatbot feels intelligent, helpful, and production-ready: handles complex queries (e.g., "Add weekly meeting and list pending tasks") by chaining tools.

Constraints:

Format: Markdown with deeply structured sections (Project Overview, Core Requirements, Chatbot Functionality & Natural Language Handling, Authentication & Security, Non-Functional Requirements, Technology Stack and Tools, Development Workflow, Monorepo Updates, Database Extensions, MCP Tools Specification, Cohere API Adaptation, Guiding Principles, Deliverables and Success Criteria).

Version: v3.0 (Phase III), include current date (January 06, 2026).

Strictly integrate into existing monorepo: extend /backend with MCP server and chat endpoint; add ChatKit to /frontend if needed.

Dependencies limited to: Existing stack (FastAPI, SQLModel, Neon PostgreSQL, Better Auth) + Cohere API (for AI chat/completions), Official MCP SDK (for tools), no additional frameworks.

Cohere Adaptation: Use Cohere's API key for all AI calls; simulate agent/tool-calling by structuring prompts to reason step-by-step and output tool invocation JSON.

Stateless: No server state — persist conversations/messages in DB.

No manual coding: All via Claude Code agents/skills.

Keep concise yet exhaustive (under 3000 words).

Reference Phase I/II briefly as completed foundation.

Specific Sections Required:

Project Overview – Summarize evolution to AI chatbot, objective: natural language task management with full functionality.

Core Requirements – Conversational interface for 5 basic features, user email queries, stateless endpoint.

Chatbot Functionality & Natural Language Handling – Detail flows, examples (e.g., "Add task" → add_task tool), confirmations, errors.

Authentication & Security – JWT for user_id/email extraction, isolation in tools/conversations.

Non-Functional Requirements – Clean code, async ops, scalability, graceful errors.

Technology Stack and Tools – Extend Phase II: Cohere API for AI, MCP SDK for tools, ChatKit frontend.

Development Workflow – Agentic: spec → plan → tasks → Claude Code; Cohere API key usage.

Monorepo Updates – Extend structure: add chatbot routes, DB models (Conversation, Message).

Database Extensions – New models: Conversation (user_id, id), Message (conversation_id, role, content).

MCP Tools Specification – Exact 5 tools with params/returns, stateless DB interaction.

Cohere API Adaptation – Detail how to adapt agent logic: prompt Cohere for reasoning/tool calls, parse JSON output.

Guiding Principles – AI-first, stateless, security, no manual code, hackathon transparency.

Deliverables and Success Criteria – Working chatbot, repo updates, demo: natural queries handle full features.

Environment Variables:

COHERE_API_KEY=your_cohere_api_key_here (for AI calls)

Use existing BETTER_AUTH_SECRET, DATABASE_URL.

Generate immediately — this constitution must guarantee a seamless, intelligent, error-free chatbot integration that elevates the full-stack app to flagship AI status. Perfection in every detail.

## Response snapshot

Successfully created constitution.md v3.0.0 with comprehensive Phase III Cohere API chatbot integration guidance.

**Key Changes (v1.0.0 → v3.0.0 MAJOR)**:
- Updated Phase III technology stack from OpenAI Agents SDK to Cohere API
- Added detailed Cohere API integration patterns (multi-turn conversations, tool invocation, response parsing)
- Defined 5 MCP tools with exact specifications (add_task, list_tasks, complete_task, update_task, delete_task)
- Added Natural Language Processing flow (8-step process from request to response)
- Specified database extensions (Conversation and Message models with indexes)
- Added chatbot-specific quality standards (NLU accuracy, tool invocation success rate, response latency)
- Included example interactions (simple queries, tool chaining, error handling, confirmations)
- Enhanced security section with JWT authentication and multi-tenant isolation requirements
- Added Phase III workflow specifics (Cohere API setup, MCP server setup, ChatKit frontend setup)
- Defined 15 Phase III completion criteria

**Sync Impact Report** (prepended as HTML comment):
- Templates reviewed: spec-template.md, plan-template.md, tasks-template.md (all compatible)
- Pending updates: backend/CLAUDE.md (Cohere API patterns), frontend/CLAUDE.md (ChatKit integration)
- Follow-up TODOs: Create specs/api/mcp-tools.md, document Cohere API key management

**File Modified**:
- .specify/memory/constitution.md (complete rewrite with v3.0.0 content)

## Outcome

- ✅ Impact: Constitution v3.0.0 created with comprehensive Phase III Cohere API chatbot integration guidance, ready to guide all specs, plans, and implementations
- 🧪 Tests: None (constitution document, no code changes)
- 📁 Files: 1 file modified (.specify/memory/constitution.md)
- 🔁 Next prompts: Update backend/CLAUDE.md with Cohere API patterns, update frontend/CLAUDE.md with ChatKit integration, create MCP tools specification
- 🧠 Reflection: Successfully transformed OpenAI-based Phase III design to Cohere API architecture while maintaining all functional requirements and adding detailed implementation guidance

## Evaluation notes (flywheel)

- Failure modes observed: None - constitution successfully created with all required sections and comprehensive detail
- Graders run and results (PASS/FAIL): PASS - All placeholders filled, version incremented correctly (MAJOR bump), sync impact report included, templates validated
- Prompt variant (if applicable): Standard constitution update workflow with Cohere API adaptation
- Next experiment (smallest change to try): Create backend/CLAUDE.md update with Cohere client patterns and MCP server integration examples

