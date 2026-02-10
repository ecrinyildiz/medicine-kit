# Home Medicine Kit Assistant

## Backend Architecture (Django + DRF)

This document defines the backend architecture for the Home Medicine Kit Assistant application.

The backend is designed to be:

- Safety-first
- Deterministic
- Scalable
- Easy to reason about and test

The system does NOT diagnose or prescribe.
It only provides rule-based guidance using the user's own medicine inventory.

---

1. Technology Stack

- Python 3.11+
- Django
- Django REST Framework (DRF)
- PostgreSQL
- Celery + Redis (optional, for async recommendation generation)
- JWT Authentication (SimpleJWT)
- pytest + factory_boy

---

2. Project Structure

backend/
config/
settings/
base.py
local.py
production.py
urls.py
asgi.py
wsgi.py
apps/
accounts/
profiles/
catalog/
inventory/
symptoms/
recommendations/
common/
manage.py
pyproject.toml

---

3. Application Responsibilities

3.1 accounts

- Custom user model
- Authentication and authorization
- Token management

  3.2 profiles

- User profile data
- Allergies
- Chronic conditions
- Health-related preferences

  3.3 catalog

- Global master data
- Substances (active ingredients)
- Categories
- Read-only for normal users

  3.4 inventory

- User medicine inventory
- CRUD operations on owned items
- Ownership enforcement
- Expiration handling

  3.5 symptoms

- Symptom session creation
- Input validation
- Measurement normalization

  3.6 recommendations

- Triage logic
- Symptom parsing
- Inventory matching
- Scoring and ranking
- Safety warnings

  3.7 common

- BaseModel (UUID, timestamps, soft delete)
- Custom permissions
- Shared exceptions
- Utility helpers

---

4. Architectural Principles

4.1 Thin Controllers

- Views only orchestrate flow
- No business logic in views or serializers

  4.2 Service Layer (Mandatory)

All domain logic must live in dedicated service modules.

apps/recommendations/services/
triage.py
symptom_parser.py
matcher.py
scorer.py
generator.py

Each service:

- Is deterministic
- Is unit-testable
- Has no dependency on HTTP or serializers

  4.3 Deterministic Behavior

- Same input produces the same output
- No randomness in scoring
- Recommendation generation is idempotent

---

5. Authentication and Permissions

- Default permission: authenticated users only
- Object-level permission checks:
  users may only access their own data
- Admin-only access for catalog modification
- JWT access and refresh tokens

---

6. API Design

6.1 Versioning

- All endpoints are prefixed with /api/v1/
- Breaking changes require a new API version

  6.2 Profile Endpoints

GET /api/v1/profile/
PATCH /api/v1/profile/
POST /api/v1/profile/allergies/
DELETE /api/v1/profile/allergies/{id}/
POST /api/v1/profile/conditions/
DELETE /api/v1/profile/conditions/{id}/

---

6.3 Catalog Endpoints (Read-only)

GET /api/v1/catalog/substances/
GET /api/v1/catalog/categories/

---

6.4 Inventory Endpoints

GET /api/v1/inventory/items/
POST /api/v1/inventory/items/
GET /api/v1/inventory/items/{id}/
PATCH /api/v1/inventory/items/{id}/
DELETE /api/v1/inventory/items/{id}/

Notes:

- Delete is implemented as soft delete
- Ownership is enforced on every operation

---

6.5 Symptom Endpoints

POST /api/v1/symptoms/sessions/
GET /api/v1/symptoms/sessions/{id}/

---

6.6 Recommendation Endpoint

POST /api/v1/recommendations/generate/

Request payload:
session_id: UUID

Response payload:
triage_level: integer (0–3)
recommendations: - item_id: UUID
score: integer
reasons: list of strings
warnings: list of strings

---

7. Recommendation Engine (Version 0)

Step 1 — Triage
Rule-based emergency detection:

- breathing difficulty
- chest pain
- very high fever
- pediatric red flags

If triggered:

- No medicine suggestions
- Immediate medical guidance is returned

Step 2 — Symptom Parsing

- Keyword-based parsing (MVP)
- Optional LLM usage only for structuring text
- No LLM-driven decision making

Step 3 — Inventory Filtering

- Only active items
- Exclude expired medicines
- Detect allergy conflicts
- Apply profile-based safety checks

Step 4 — Scoring and Ranking

- Symptom-to-category match count
- Coverage strength
- Deterministic weights

---

8. Validation Rules

- Expired medicines are excluded
- Allergy conflicts produce warnings or exclusion
- Measurement values are range-validated
- Missing required fields cause hard validation errors

---

9. Observability and Security

- No sensitive health data in logs
- Request-level correlation IDs
- Rate limiting on recommendation endpoint
- Encrypted database backups
- Secrets managed via environment variables

---

10. Testing Strategy

- Unit tests for service layer
- Model tests for constraints
- Permission tests for ownership
- Determinism tests for recommendations
- Triage edge-case tests

---

11. Deployment and Configuration

- Environment-based settings
- Separate configs for local, staging, and production
- Database migrations are versioned and reviewed
- Optional async workers for heavy recommendation logic

---

12. Implementation Roadmap

1. Create Django project and apps
1. Implement BaseModel and common utilities
1. Build inventory CRUD endpoints
1. Implement recommendation engine version 0
1. Add OpenAPI documentation
1. Expand triage and safety rules
