"""
Omni-Bridge AI — Validation Queue Routes
Human-in-the-loop endpoints for reviewing flagged mappings.
"""

from fastapi import APIRouter, HTTPException
from app.models.schemas import ValidationAction, ValidationActionEnum
from app.services.store import store

router = APIRouter(prefix="/api/validate", tags=["Validation"])


@router.get("/queue")
async def get_validation_queue():
    """Get all pending items in the human validation queue.

    Returns mappings with confidence below the threshold that
    require human review before being used for data translation.
    """
    queue = store.get_validation_queue()
    return {
        "queue": queue,
        "total_pending": len(queue),
    }


@router.post("/action")
async def process_validation_action(action: ValidationAction):
    """Process a human validation action on a flagged mapping.

    Actions:
    - approve: Accept the AI-generated mapping as-is
    - edit: Modify a specific field mapping (requires field_index and new_target_field)
    - reject: Reject the entire mapping
    """
    # Validate edit action has required fields
    if action.action == ValidationActionEnum.edit:
        if action.field_index is None or action.new_target_field is None:
            raise HTTPException(
                status_code=400,
                detail="Edit action requires field_index and new_target_field",
            )

    result = store.update_validation_item(
        mapping_id=action.mapping_id,
        action=action.action.value,
        field_index=action.field_index,
        new_target_field=action.new_target_field,
        reviewer_notes=action.reviewer_notes,
    )

    if result is None:
        raise HTTPException(
            status_code=404,
            detail=f"Mapping '{action.mapping_id}' not found in validation queue",
        )

    return {
        "success": True,
        "action": action.action.value,
        "mapping_id": action.mapping_id,
        "updated_item": result,
    }


@router.get("/stats")
async def get_dashboard_stats():
    """Get aggregated statistics for the monitoring dashboard."""
    return store.get_stats()


@router.get("/history")
async def get_validation_history():
    """Get all validation items (including completed ones)."""
    return {
        "items": store.validation_queue,
        "total": len(store.validation_queue),
    }
