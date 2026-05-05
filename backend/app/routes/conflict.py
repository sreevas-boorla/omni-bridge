"""
Omni-Bridge AI — Conflict Resolution Routes
Endpoints for resolving data conflicts between SWS and Legacy systems.
"""

from fastapi import APIRouter, HTTPException
from app.models.schemas import ConflictResolutionRequest, ConflictResolutionResponse, ConflictField
from app.services.conflict import resolve_conflict
from app.services.store import store

router = APIRouter(prefix="/api/conflict", tags=["Conflict Resolution"])


@router.post("/resolve", response_model=ConflictResolutionResponse)
async def resolve_data_conflict(request: ConflictResolutionRequest):
    """Resolve a data conflict between the SWS and Legacy system.

    Uses the SWS-timestamp-wins rule: the system with the most recent
    timestamp has its values take precedence for conflicting fields.
    """
    try:
        result = resolve_conflict(
            record_id=request.record_id,
            sws_data=request.sws_data,
            legacy_data=request.legacy_data,
            sws_timestamp=request.sws_timestamp,
            legacy_timestamp=request.legacy_timestamp,
        )

        # Log the resolved conflict
        store.log_conflict(result)

        # Build response
        conflict_details = [
            ConflictField(**detail)
            for detail in result["conflict_details"]
        ]

        return ConflictResolutionResponse(
            record_id=result["record_id"],
            merged_data=result["merged_data"],
            conflicts_found=result["conflicts_found"],
            conflicts_resolved=result["conflicts_resolved"],
            conflict_details=conflict_details,
            winning_system=result["winning_system"],
            resolution_timestamp=result["resolution_timestamp"],
        )

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Conflict resolution failed: {str(e)}",
        )


@router.get("/log")
async def get_conflict_log():
    """Get the history of all resolved conflicts."""
    return {
        "conflicts": store.get_conflict_log(),
        "total": len(store.conflict_log),
    }
