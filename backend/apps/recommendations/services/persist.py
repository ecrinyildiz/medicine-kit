from typing import List

from apps.recommendations.models import RecommendationRun, RecommendationItem
from apps.recommendations.services.engine import ENGINE_VERSION, RecommendationResult


def persist_run(
    *,
    user,
    session,
    profile_snapshot: dict,
    session_snapshot: dict,
    results: List[RecommendationResult],
) -> RecommendationRun:
    run = RecommendationRun.objects.create(
        user=user,
        session=session,
        triage_level=session.triage_level,
        engine_version=ENGINE_VERSION,
        session_snapshot=session_snapshot,
        profile_snapshot=profile_snapshot,
    )

    items = []
    for r in results:
        items.append(
            RecommendationItem(
                run=run,
                item=r.item,
                score=int(r.score),
                reasons=r.reasons,
                warnings=r.warnings,
                is_blocked=bool(r.blocked),
                block_reason=r.block_reason or "",
            )
        )
    if items:
        RecommendationItem.objects.bulk_create(items)

    return run
