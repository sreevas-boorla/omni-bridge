"""
Omni-Bridge AI — Schema & Data Translation Routes
Core endpoints for the semantic mapping engine.
"""

from fastapi import APIRouter, HTTPException
from app.models.schemas import (
    SchemaTranslationRequest,
    SchemaTranslationResponse,
    DataTranslationRequest,
    DataTranslationResponse,
    FieldMapping,
)
from app.agent.graph import translation_graph
from app.services.store import store

router = APIRouter(prefix="/api/translate", tags=["Translation"])


@router.post("/schema", response_model=SchemaTranslationResponse)
async def translate_schema(request: SchemaTranslationRequest):
    """Run the LangGraph agent to generate field mappings between two schemas.

    The agent pipeline:
    1. Ingests and normalizes both schemas
    2. Scores similarity for all field pairs (fuzzy + LLM)
    3. Generates optimal mappings via greedy assignment
    4. Checks confidence and flags for human review if < 85%
    """
    try:
        # Invoke the LangGraph translation pipeline
        result = translation_graph.invoke({
            "source_schema": request.source_schema,
            "target_schema": request.target_schema,
            "source_system_name": request.source_system_name,
            "target_system_name": request.target_system_name,
            # Initialize empty intermediate fields
            "source_fields": [],
            "target_fields": [],
            "candidate_pairs": [],
            "similarity_scores": [],
            "mappings": [],
            "overall_confidence": 0.0,
            "flagged_for_review": False,
            "llm_reasoning": "",
            "mapping_id": "",
            "error": None,
        })

        # Check for errors in the pipeline
        if result.get("error"):
            raise HTTPException(status_code=500, detail=result["error"])

        # Build response
        mapping_id = result["mapping_id"]
        mappings = [
            FieldMapping(
                source_field=m["source_field"],
                target_field=m["target_field"],
                confidence=m["confidence"],
                reasoning=m["reasoning"],
                status=m["status"],
            )
            for m in result.get("mappings", [])
        ]

        response_data = {
            "mapping_id": mapping_id,
            "source_system": request.source_system_name,
            "target_system": request.target_system_name,
            "mappings": [m.model_dump() for m in mappings],
            "overall_confidence": result.get("overall_confidence", 0.0),
            "flagged_for_review": result.get("flagged_for_review", True),
            "llm_reasoning": result.get("llm_reasoning", ""),
            "status": "pending" if result.get("flagged_for_review") else "auto_approved",
        }

        # Store the mapping
        store.save_mapping(mapping_id, response_data)

        # If flagged, add to validation queue
        if result.get("flagged_for_review"):
            store.add_to_validation_queue({
                "mapping_id": mapping_id,
                "source_system": request.source_system_name,
                "target_system": request.target_system_name,
                "mappings": [m.model_dump() for m in mappings],
                "overall_confidence": result.get("overall_confidence", 0.0),
                "status": "pending",
            })

        return SchemaTranslationResponse(**response_data)

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Translation failed: {str(e)}")


@router.post("/data", response_model=DataTranslationResponse)
async def translate_data(request: DataTranslationRequest):
    """Translate actual data using a previously generated schema mapping.

    Takes source data and a mapping_id, applies the field mappings
    to produce the translated output.
    """
    # Retrieve stored mapping
    mapping_data = store.get_mapping(request.mapping_id)
    if not mapping_data:
        raise HTTPException(
            status_code=404,
            detail=f"Mapping '{request.mapping_id}' not found. Run /translate/schema first.",
        )

    # Check if mapping is approved (or auto-approved)
    status = mapping_data.get("status", "pending")
    if status == "rejected":
        raise HTTPException(
            status_code=400,
            detail="This mapping was rejected. Please create a new translation.",
        )

    # Apply mappings to source data
    mappings = mapping_data.get("mappings", [])
    translated = {}
    skipped = 0

    for m in mappings:
        src_field = m["source_field"]
        tgt_field = m["target_field"]

        if tgt_field == "UNMAPPED":
            skipped += 1
            continue

        if src_field in request.source_data:
            translated[tgt_field] = request.source_data[src_field]
        else:
            skipped += 1

    return DataTranslationResponse(
        mapping_id=request.mapping_id,
        source_data=request.source_data,
        translated_data=translated,
        fields_translated=len(translated),
        fields_skipped=skipped,
    )


@router.get("/mappings")
async def list_mappings():
    """List all stored schema mappings."""
    return {"mappings": store.get_all_mappings()}


@router.get("/mappings/{mapping_id}")
async def get_mapping(mapping_id: str):
    """Get a specific mapping by ID."""
    mapping = store.get_mapping(mapping_id)
    if not mapping:
        raise HTTPException(status_code=404, detail="Mapping not found")
    return mapping
