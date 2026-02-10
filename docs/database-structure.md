# Home Medicine Kit Assistant

## Database Structure (Scalable & Best Practices)

This document defines the database architecture for the Home Medicine Kit Assistant application.

The system helps users:

- Maintain a personal medicine inventory
- Describe symptoms when they feel sick
- Receive **rule-based, safety-first suggestions** strictly from their own inventory

⚠️ The system does **not** diagnose or prescribe.  
It only assists with inventory-based guidance and triage warnings.

---

## 1. Design Principles

### 1.1 Safety-First Modeling

- No medical diagnosis stored or inferred
- Recommendation results are **derived data**, not medical records
- Triage decisions are explainable and rule-based

### 1.2 Separation of Concerns

- **Global (master) data** vs **user-owned data**
- Inventory items represent **physical boxes at home**, not abstract medicines
- Domain logic is never embedded in the database

### 1.3 Scalability & Maintainability

- UUID primary keys
- Soft-delete where historical tracking matters
- Tag/category-based extensibility
- JSONB for semi-structured, evolving data

### 1.4 Privacy

- Minimal health-related data
- No symptom history reused across sessions
- Clear ownership: every sensitive record belongs to exactly one user

---

## 2. Entity Overview

### Global (Shared) Entities

Used by all users, managed by admins or seeded data.

- `substance` — Active ingredients
- `category` — Symptom / medicine categories
- `condition` — Chronic conditions (as categories, not diagnoses)
- `medication_product` (optional) — Brand-level catalog

### User-Scoped Entities

Owned strictly by a single user.

- `user_profile`
- `user_allergy`
- `user_condition`
- `user_medication_item`
- `symptom_session`
- `recommendation`

---

## 3. Core Tables

### 3.1 substance

Active ingredients (e.g. Paracetamol, Ibuprofen).

| Field      | Type         | Notes  |
| ---------- | ------------ | ------ |
| id         | UUID         | PK     |
| name       | varchar(128) | unique |
| created_at | timestamptz  |        |
| updated_at | timestamptz  |        |

Indexes:

- `UNIQUE(name)`

---

### 3.2 category

Hierarchical categories for symptoms and medicine usage.

| Field      | Type         | Notes                     |
| ---------- | ------------ | ------------------------- |
| id         | UUID         | PK                        |
| key        | varchar(64)  | unique (`PAIN_FEVER`)     |
| label      | varchar(128) | UI label                  |
| parent_id  | UUID         | nullable (tree structure) |
| created_at | timestamptz  |                           |

---

### 3.3 condition

Chronic condition classifications.

| Field      | Type         | Notes  |
| ---------- | ------------ | ------ |
| id         | UUID         | PK     |
| key        | varchar(64)  | unique |
| label      | varchar(128) |        |
| created_at | timestamptz  |        |

---

## 4. User Profile

### 4.1 user_profile

| Field         | Type        | Notes               |
| ------------- | ----------- | ------------------- |
| id            | UUID        | PK                  |
| user_id       | UUID        | FK → users (unique) |
| age_group     | smallint    | enum-like           |
| pregnant      | boolean     | nullable            |
| breastfeeding | boolean     | nullable            |
| created_at    | timestamptz |                     |
| updated_at    | timestamptz |                     |

Age group encoding:

- 0: unknown
- 1: 0–2
- 2: 2–12
- 3: 12–18
- 4: 18+

---

### 4.2 user_allergy

| Field        | Type     | Notes             |
| ------------ | -------- | ----------------- |
| id           | UUID     | PK                |
| profile_id   | UUID     | FK → user_profile |
| substance_id | UUID     | FK → substance    |
| severity     | smallint | 1–3 optional      |

Constraints:

- `UNIQUE(profile_id, substance_id)`

---

### 4.3 user_condition

| Field        | Type | Notes |
| ------------ | ---- | ----- |
| id           | UUID | PK    |
| profile_id   | UUID | FK    |
| condition_id | UUID | FK    |

---

## 5. Medicine Inventory

### 5.1 user_medication_item

Represents a **physical medicine the user owns**.

| Field          | Type         | Notes                |
| -------------- | ------------ | -------------------- |
| id             | UUID         | PK                   |
| user_id        | UUID         | FK                   |
| product_id     | UUID         | nullable FK          |
| custom_name    | varchar(256) | user-defined         |
| form           | smallint     | tablet, syrup, spray |
| strength_value | numeric      | optional             |
| strength_unit  | varchar(32)  | mg, mg/ml            |
| quantity       | numeric      | optional             |
| quantity_unit  | varchar(32)  | tablet, ml           |
| expires_at     | date         | indexed              |
| notes          | text         | user notes           |
| safety_notes   | text         | warnings             |
| is_active      | boolean      | default true         |
| deleted_at     | timestamptz  | soft delete          |
| created_at     | timestamptz  |                      |
| updated_at     | timestamptz  |                      |

Indexes:

- `(user_id, is_active)`
- `(user_id, expires_at)`

---

### 5.2 user_medication_item_substance

| Field        | Type        |
| ------------ | ----------- |
| id           | UUID        |
| item_id      | UUID        |
| substance_id | UUID        |
| amount       | numeric     |
| unit         | varchar(32) |

Constraint:

- `UNIQUE(item_id, substance_id)`

---

### 5.3 user_medication_item_category

| Field       | Type |
| ----------- | ---- |
| id          | UUID |
| item_id     | UUID |
| category_id | UUID |

---

## 6. Symptom Sessions & Recommendations

### 6.1 symptom_session

| Field          | Type        | Notes           |
| -------------- | ----------- | --------------- |
| id             | UUID        | PK              |
| user_id        | UUID        | FK              |
| input_text     | text        | raw input       |
| severity       | smallint    | 1–5             |
| duration_hours | integer     |                 |
| measurements   | jsonb       | temp, spo2      |
| extracted      | jsonb       | parsed symptoms |
| triage_level   | smallint    | 0–3             |
| created_at     | timestamptz |                 |

---

### 6.2 recommendation

| Field      | Type        | Notes         |
| ---------- | ----------- | ------------- |
| id         | UUID        | PK            |
| session_id | UUID        | FK            |
| item_id    | UUID        | FK            |
| score      | integer     | 0–100         |
| reasons    | jsonb       | explanation   |
| warnings   | jsonb       | safety alerts |
| created_at | timestamptz |               |

Constraint:

- `UNIQUE(session_id, item_id)`

---

## 7. Scalability Notes

- PostgreSQL recommended
- JSONB allows evolution without migrations
- Deterministic recommendation output enables idempotency
- Partitioning possible by `user_id` if ever needed

---

## 8. MVP Minimum Tables

1. user_profile
2. substance
3. category
4. user_medication_item
5. symptom_session
6. recommendation
