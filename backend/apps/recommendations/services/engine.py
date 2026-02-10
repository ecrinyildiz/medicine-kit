from datetime import date
from typing import Dict, List

from apps.inventory.models import UserMedicationItem
from apps.symptoms.models import SymptomSession
from apps.profiles.models import UserProfile


ENGINE_VERSION = "v0"


class RecommendationResult:
    def __init__(self, item, score, reasons, warnings, blocked=False, block_reason=""):
        self.item = item
        self.score = score
        self.reasons = reasons
        self.warnings = warnings
        self.blocked = blocked
        self.block_reason = block_reason


def generate_recommendations(
    *,
    session: SymptomSession,
    profile: UserProfile,
    inventory: List[UserMedicationItem],
) -> List[RecommendationResult]:
    """
    Deterministic recommendation engine (v0).

    Rules (v0):
    - No recommendations if triage_level >= HIGH
    - Only active, non-deleted items
    - Exclude expired items
    - Block items containing allergens
    - Score based on category overlap
    """

    results: List[RecommendationResult] = []

    # Hard stop on high triage
    if session.triage_level >= 3:
        return []

    symptom_categories = set(session.extracted.get("categories", []))
    today = date.today()

    user_allergy_substance_ids = {
        a.substance_id for a in profile.allergies.all()
    }

    for item in inventory:
        reasons = []
        warnings = []

        # Skip inactive or deleted
        if not item.is_active or item.deleted_at is not None:
            continue

        # Expiry check
        if item.expires_at and item.expires_at < today:
            # results.append(
            #     RecommendationResult(
            #         item=item,
            #         score=0,
            #         reasons=[],
            #         warnings=["Expired"],
            #         blocked=True,
            #         block_reason="Item is expired",
            #     )
            # )
            continue

        # Allergy check
        item_substance_ids = set(
            item.substances.values_list("id", flat=True)
        )
        if item_substance_ids & user_allergy_substance_ids:
            # results.append(
            #     RecommendationResult(
            #         item=item,
            #         score=0,
            #         reasons=[],
            #         warnings=["Allergy conflict"],
            #         blocked=True,
            #         block_reason="User is allergic to one or more substances",
            #     )
            # )
            continue

        # Category matching
        item_category_keys = set(
            item.categories.values_list("key", flat=True)
        )
        overlap = symptom_categories & item_category_keys

        if not overlap:
            continue  # not relevant at all

        score = 50 + (len(overlap) * 25)
        score = min(score, 100)

        reasons.append(f"Matches categories: {', '.join(sorted(overlap))}")

        results.append(
            RecommendationResult(
                item=item,
                score=score,
                reasons=reasons,
                warnings=warnings,
            )
        )

    return sorted(
        results,
        key=lambda r: (-r.score, str(r.item.id)),  # deterministic tie-break
    )
