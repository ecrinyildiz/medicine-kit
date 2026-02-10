# Home Medicine Kit Assistant — LLM Architecture (Mobile-First, Safety-First)

This document defines how an LLM is used in the application.

Core rule:

- The LLM is used to understand and structure the user's free-text situation.
- The LLM must NOT be the authority that decides medications.
- Medication suggestions are produced by a deterministic, testable recommendation engine that only considers the user's current inventory and safety rules.

The user experience can still be fully conversational, but the system output remains controlled and explainable.

---

1. Goals

1) Convert natural-language user input into a structured SymptomFrame.
2) Identify red-flag signals (triage) and stop medication suggestions when required.
3) Map symptoms to standardized categories used for inventory matching.
4) Produce consistent, explainable outputs suitable for a mobile app.
5) Remain robust when the LLM fails, returns invalid data, or is uncertain.

Non-goals:

- Diagnosing diseases
- Providing dosage instructions
- Recommending medications outside the user's inventory
- Replacing clinical judgement

---

2. High-Level Flow

Step A: User types a free-text description
Example: "Sore throat, runny nose, mild fever since yesterday. No chest pain."

Step B: Triage gate (rule-based first)

- A deterministic rule layer scans text for hard red flags.
- If triggered, skip all medicine suggestion steps and show medical guidance.

Step C: LLM parsing into SymptomFrame (structured JSON)

- The LLM produces a JSON object following a strict schema.
- The JSON is validated server-side.
- If invalid, the system falls back to a keyword-based parser.

Step D: Deterministic recommendation engine

- Uses SymptomFrame categories + user profile + user inventory.
- Filters expired items and unsafe items.
- Ranks candidates with deterministic scoring.

Step E: Optional LLM explanation layer

- The LLM can be used to rewrite the engine output into friendly text.
- It is only allowed to rephrase the structured result.
- It must not introduce new medical claims or new medicines.

---

3. Core Data Object: SymptomFrame

SymptomFrame is the ONLY allowed interface between the LLM and the recommendation engine.

Required characteristics:

- Stable keys and types
- Small controlled vocabulary
- Explainability fields
- A confidence model that encourages uncertainty

SymptomFrame fields:

- language
  Example: "en"

- symptoms
  List of canonical symptom codes.
  Example: ["SORE_THROAT", "RUNNY_NOSE", "FEVER"]

- severity
  Integer 1–5, where 1 is mild and 5 is severe.

- duration_hours
  Integer, estimated.
  Example: 24

- measurements
  Object, optional. Values are numeric.
  Example:
  temperature_c: 37.8
  spo2_percent: 98
  pulse_bpm: 90

- categories
  List of canonical category keys used by the inventory tags.
  Example: ["COLD_FLU", "PAIN_FEVER"]

- red_flags
  List of canonical red-flag codes if detected.
  Example: ["CHEST_PAIN"]

- clarifying_questions
  List of short questions the app can ask to reduce risk or uncertainty.
  Example:
  - "Do you have shortness of breath?"
  - "Is your fever above 39.0°C?"

- confidence
  Object containing structured confidence fields.
  Example:
  overall: 0.72
  symptoms: 0.80
  duration: 0.50
  categories: 0.70

- notes
  Short string, optional. Must be factual and derived from user input only.

---

4. Controlled Vocabularies

4.1 Symptom Codes (initial set)

- FEVER
- CHILLS
- HEADACHE
- BODY_ACHES
- SORE_THROAT
- COUGH
- DRY_COUGH
- PRODUCTIVE_COUGH
- RUNNY_NOSE
- NASAL_CONGESTION
- SNEEZING
- FATIGUE
- NAUSEA
- VOMITING
- DIARRHEA
- STOMACH_PAIN
- HEARTBURN
- RASH
- ITCHING
- DIZZINESS
- EAR_PAIN
- TOOTH_PAIN

This list can expand over time, but codes must remain stable.

4.2 Category Keys (initial set)

- PAIN_FEVER
- COLD_FLU
- ALLERGY
- GI_SUPPORT
- HEARTBURN_REFLUX
- SKIN_IRRITATION
- COUGH_SUPPORT

The categories must match your database category.key values.

4.3 Red Flag Codes (initial set)

- CHEST_PAIN
- SHORTNESS_OF_BREATH
- SEVERE_ALLERGIC_REACTION
- CONFUSION_OR_FAINTING
- STROKE_SIGNS
- SEVERE_DEHYDRATION
- HIGH_FEVER_PERSISTENT
- UNCONTROLLED_VOMITING
- BLOOD_IN_STOOL
- PREGNANCY_HIGH_RISK_SYMPTOMS
- INFANT_UNDER_3_MONTHS_FEVER

When a red flag is present, the system must not suggest medicine and must return triage guidance.

---

5. Server-Side Validation Rules

Every LLM response must be validated before use.

Hard requirements:

- Output must be valid JSON
- All required keys must exist
- symptom codes must be from the allowed list
- category keys must be from the allowed list
- severity must be 1–5
- duration_hours must be non-negative integer
- confidence values must be 0.0–1.0

If validation fails:

- store the raw output for debugging (without sensitive logging)
- fall back to deterministic keyword-based parsing
- mark session.extracted as fallback-generated

---

6. Fallback Behavior (No LLM / LLM Failure)

Fallback parser responsibilities:

- extract symptom codes from a keyword map
- estimate duration/severity if the user provided hints
- assign categories by a deterministic map

Fallback output must still be a SymptomFrame.

This ensures:

- app remains functional offline or when LLM is unavailable
- recommendations remain deterministic

---

7. Guardrails: What the LLM Is Allowed To Do

Allowed:

- Identify symptoms mentioned in text
- Normalize terms and paraphrases into canonical codes
- Ask clarifying questions
- Detect red flags and produce red_flags array
- Provide uncertainty and confidence values
- Summarize user’s input into neutral notes

Not allowed:

- Diagnose a disease
- Provide dosage instructions
- Suggest medicines not present in the user's inventory
- Override deterministic safety filters
- Recommend stopping prescribed medication
- Make high-stakes decisions with certainty

---

8. Deterministic Engine Contract

The recommendation engine consumes:

- SymptomFrame
- user_profile
- user_inventory

It produces:

- triage_level (0–3)
- a ranked list of inventory items with:
  - score (0–100)
  - reasons (symptom/category matches)
  - warnings (allergy conflict, expiry soon, contraindication tags)
  - hard blocks (excluded items with reasons)

The engine must never:

- create new medicines
- output brand names not in inventory
- output dosing instructions

---

9. Optional LLM Explanation Layer (Safe Rewriter)

If used, this layer takes ONLY:

- SymptomFrame
- engine output

And returns:

- user-friendly phrasing
- actionable next steps that are non-medical and safety-oriented
- reminders to seek care if red flags or escalation triggers exist

It must be strictly constrained:

- no new medicines
- no dosage
- no new diagnoses

If the rewriter fails, the client can display the raw structured recommendations.

---

10. Prompt Strategy (Conceptual)

The LLM prompt must:

- demand strict JSON output matching the SymptomFrame schema
- include allowed symptom and category lists
- include refusal rules for diagnosis/dosage
- encourage uncertainty when data is missing

Key tactics:

- “Output JSON only”
- “If unsure, ask clarifying_questions”
- “If red flags detected, include them”

The server must never trust the LLM output without validation.

---

11. Storage Strategy

In the database:

- symptom_session.input_text stores the original user message.
- symptom_session.extracted stores the validated SymptomFrame.
- symptom_session.triage_level stores the computed triage level.
- recommendation rows store deterministic engine output (score, reasons, warnings).

Retention considerations:

- allow user to delete symptom sessions
- consider anonymization or minimal retention by default

---

12. Mobile Considerations

Offline mode:

- If LLM is unavailable, fallback parser runs locally or server-side when back online.
- The UI should clearly indicate if the analysis was "offline simplified."

Network performance:

- Keep SymptomFrame small
- Avoid heavy payloads
- Use gzip compression on API responses

Security:

- store tokens in secure storage
- avoid logging input_text on-device

---

13. Implementation Checklist

Phase 1 (MVP):

- SymptomFrame schema + validator
- Fallback keyword parser
- Triage hard rules
- Matching engine from inventory tags
- Deterministic scoring

Phase 2:

- Add LLM parser integration
- Add rewriter explanation layer
- Add structured clarifying question UI

Phase 3:

- Improve triage rules
- Add more categories and symptom codes
- Add personalization signals (user feedback: “worked for me”)
