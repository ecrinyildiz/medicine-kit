# Home Medicine Kit Assistant

## Product and Engineering Roadmap

This roadmap defines the phased development plan for the Home Medicine Kit Assistant.

The goal is to build a safe, scalable, mobile-first system that:

- understands user-described situations using an LLM as a structured text parser
- suggests possible medicines strictly from the user’s own inventory
- prioritizes safety, explainability, and deterministic behavior

This document is a living artifact. Update it whenever scope, priorities, or progress changes.

---

## Current Status Summary

Last updated: 2026-02-08

What is working now:

- Django backend is operational (runserver OK)
- PostgreSQL is running via Docker Compose and migrations are stable
- Split settings structure is finalized and working
- JWT token obtain and refresh endpoints are active
- Catalog models implemented (Category, Substance, Condition)
- Inventory management implemented (models + CRUD API, ownership, expiry support, soft delete)
- Profile and safety context implemented (UserProfile, allergies, conditions + APIs)
- Symptom sessions implemented (create + retrieve) with deterministic triage and fallback parsing
- Deterministic recommendation engine implemented (models + engine + generate endpoint)
- End-to-end flow confirmed:
  symptom session -> deterministic parse/triage -> recommendation run -> ranked inventory suggestions

Current focus:

- Phase 5 polish (optional but recommended): run retrieval endpoint, blocked item visibility, catalog read-only endpoints
- Then Phase 6: LLM Integration (Understanding Layer)

---

## Phase 0 — Product Definition and Guardrails

Status: Done

Goal:
Establish clear product boundaries and safety framework before shipping any recommendation features.

Key decisions (locked):

- No diagnosis, no prescription, no dosage guidance
- Suggestions are limited to medicines that the user has explicitly added to their inventory
- Red-flag triage can block all suggestions and show urgency guidance
- Deterministic engine is the authority; LLM is only an understanding layer

Deliverables:

- Roadmap document
- Database structure document
- Backend architecture document
- LLM architecture document

Exit criteria:

- Clear agreement on what the app will and will not do
- Documents are stable enough to implement against

---

## Phase 1 — Backend Foundation

Status: Done

Goal:
Create a scalable backend foundation with clean architecture and strict ownership guarantees.

Completed:

- Django project initialized
- PostgreSQL set up via Docker Compose and connectivity confirmed
- Split settings approach finalized (base/local/production pattern supported)
- JWT authentication infrastructure in place
- Backend boots reliably and passes system checks

Exit criteria:

- Backend boots reliably from a clean clone
- Database migrations run cleanly
- Project structure is stable for domain development

---

## Phase 2 — Inventory Management (MVP)

Status: Done

Goal:
Allow users to fully manage their home medicine inventory.

Completed:

- Catalog master data: Category and Substance models implemented
- Inventory item model implemented (UserMedicationItem + through tables)
- Inventory CRUD API endpoints implemented
- Ownership and permission enforcement
- Expiration date support (expired item detection used by engine)
- Soft delete support
- Admin registration for quick inspection

Deliverables:

- Inventory CRUD APIs
- Minimal validation for incomplete entries

Exit criteria:

- User can add, edit, delete medicines
- Expired medicines can be excluded from suggestions
- Inventory is safely isolated per user

Notes:

- Recommended follow-up improvements are tracked in Phase 5 polish

---

## Phase 3 — User Profile and Safety Context

Status: Done

Goal:
Capture safety-relevant user context required for filtering recommendations.

Completed:

- User profile model implemented
- Age group, pregnancy, breastfeeding flags
- Allergy management linked to substances
- Condition management linked to global catalog conditions
- Profile retrieval and patch endpoints
- Create and delete endpoints for allergies and conditions

Deliverables:

- Profile endpoints
- Allergy and condition linkage

Exit criteria:

- Profile data is persisted and retrievable
- Safety context is available for downstream logic

---

## Phase 4 — Symptom Sessions and Triage

Status: Done

Goal:
Allow users to describe how they feel and detect urgent situations.

Completed:

- Symptom session model implemented
- Store raw user input text
- Deterministic triage rules implemented
- Triage levels assigned (0–3)
- Fallback keyword-based symptom parsing implemented
- Session create and retrieve endpoints implemented
- Session includes structured extracted frame (fallback parser) and triage level

Deliverables:

- Symptom session creation endpoint
- Triage logic module
- Stored structured symptom data

Exit criteria:

- Sessions can be created and stored
- Red flags can be detected and stored
- Triage output is deterministic and explainable

---

## Phase 5 — Deterministic Recommendation Engine (v0)

Status: Done

Goal:
Generate safe, explainable medicine suggestions from user inventory.

Completed:

- Recommendation persistence models implemented (RecommendationRun, RecommendationItem)
- Deterministic recommendation engine implemented:
  - filters by ownership, is_active, soft delete, expiry
  - blocks allergy conflicts
  - scores based on symptom category overlap with item categories
- Recommendation generation endpoint implemented:
  - POST /api/v1/recommendations/generate/
  - persists run and items
  - returns ranked suggestions with reasons and warnings
- End-to-end verification completed with real session and inventory data

Deliverables:

- Recommendation generation service
- Ranked inventory results with explanations
- Stored recommendation records

Exit criteria:

- Same input produces same output
- Only user-owned inventory is suggested
- Safety filters cannot be bypassed

Phase 5 polish (optional, recommended before mobile UI work):

- Add run retrieval endpoint:
  - GET /api/v1/recommendations/runs/{run_id}/
- Return blocked items with reasons for transparency:
  - blocked_items in generate response and run retrieval
- Add read-only catalog endpoints to support mobile UI:
  - GET /api/v1/catalog/categories/
  - GET /api/v1/catalog/substances/
  - GET /api/v1/catalog/conditions/
- Add basic automated tests for:
  - expiry exclusion
  - allergy blocking
  - deterministic scoring stability

---

## Phase 6 — LLM Integration (Understanding Layer)

Status: Next

Goal:
Use an LLM to understand free-text input without delegating authority.

Scope:

- LLM outputs structured data only
- Deterministic validation layer is authoritative
- Fallback parser remains available and is used on failure

Tasks:

- Define final SymptomFrame schema (versioned)
- Implement LLM symptom parser service
- Strict schema validation and normalization layer
- Fallback to deterministic parser when LLM fails or output is invalid
- Store structured output and parser metadata on sessions
- Add guardrails to prevent LLM from:
  - suggesting medicines not in inventory
  - giving dosage instructions
  - implying diagnosis
- Add prompt templates and versioning strategy

Deliverables:

- LLM-powered symptom understanding module
- Schema validation layer
- Fallback integration with observability (logging / metrics stubs)

Exit criteria:

- LLM output is safe and structured
- Invalid outputs do not break the system
- App works with or without LLM availability
- Structured outputs remain deterministic after validation

---

## Phase 7 — LLM Explanation Layer (Optional)

Status: Planned

Goal:
Provide user-friendly explanations without adding medical risk.

Tasks:

- Implement constrained explanation rewriter
- Convert deterministic output to natural language
- Enforce guardrails:
  - no new medicines
  - no dosage instructions
  - no diagnosis language
- Add emergency escalation messaging

Deliverables:

- Friendly response generation layer
- Clear warnings and next-step guidance

Exit criteria:

- Explanations are accurate and safe
- Raw structured output remains available as fallback

---

## Phase 8 — Mobile App (MVP)

Status: Planned

Goal:
Deliver a usable mobile application for real users.

Tasks:

- Choose mobile stack (Flutter or React Native)
- Authentication flow (token obtain and refresh)
- Inventory UI and category selection
- Profile UI (age group, allergies, conditions)
- Symptom input UI
- Recommendation display UI
- Emergency UX shortcuts
- Offline-first behavior (basic)

Deliverables:

- Mobile app MVP
- Backend integration
- Secure token storage

Exit criteria:

- User can complete full flow on mobile
- App usable on unstable networks
- UX clearly communicates safety boundaries

---

## Phase 9 — Testing, Hardening and Compliance

Status: Planned

Goal:
Make the system reliable, safe, and production-ready.

Tasks:

- Unit tests for services
- Integration tests for APIs
- Determinism tests for recommendations
- Rate limiting and abuse protection
- Logging and monitoring setup
- Data retention review

Deliverables:

- Test suite
- Production readiness checklist
- Monitoring dashboards

Exit criteria:

- Critical paths fully tested
- No high-risk logic untested
- System behavior is observable

---

## Phase 10 — Iteration and Expansion

Status: Future

Possible directions:

- More symptom categories
- Better triage rules
- Personalized ranking based on feedback
- Push notifications (expiry reminders)
- Multi-language support
- Wearable integration (optional)

This phase is intentionally open-ended.

---

## Roadmap Ownership

This roadmap should be:

- reviewed before each development sprint
- updated when scope or priorities change
- treated as the source of truth for sequencing work
