"""
Omni-Bridge AI — LangGraph Node Functions
Each function is a node in the schema translation state graph.
Nodes read from and return updates to the AgentState.
"""

import uuid
import asyncio
from typing import Any

from app.agent.state import AgentState
from app.services.similarity import combined_score, normalize_field_name
from app.config import settings


# ─── Node 1: Ingest Schemas ─────────────────────────────────────────

def ingest_schemas(state: AgentState) -> dict:
    """Extract field metadata from both schemas and generate candidate pairs.

    Parses source and target schemas into structured field lists,
    then creates the cartesian product of all possible pairings.
    """
    try:
        source_schema = state["source_schema"]
        target_schema = state["target_schema"]

        # Extract fields with metadata
        source_fields = []
        for field_name, field_info in source_schema.items():
            if isinstance(field_info, dict):
                source_fields.append({
                    "name": field_name,
                    "type": field_info.get("type", "string"),
                    "description": field_info.get("description", ""),
                    "normalized": normalize_field_name(field_name),
                })
            else:
                source_fields.append({
                    "name": field_name,
                    "type": str(field_info),
                    "description": "",
                    "normalized": normalize_field_name(field_name),
                })

        target_fields = []
        for field_name, field_info in target_schema.items():
            if isinstance(field_info, dict):
                target_fields.append({
                    "name": field_name,
                    "type": field_info.get("type", "string"),
                    "description": field_info.get("description", ""),
                    "normalized": normalize_field_name(field_name),
                })
            else:
                target_fields.append({
                    "name": field_name,
                    "type": str(field_info),
                    "description": "",
                    "normalized": normalize_field_name(field_name),
                })

        # Generate all candidate pairs (cartesian product)
        candidate_pairs = []
        for sf in source_fields:
            for tf in target_fields:
                candidate_pairs.append({
                    "source": sf,
                    "target": tf,
                })

        return {
            "source_fields": source_fields,
            "target_fields": target_fields,
            "candidate_pairs": candidate_pairs,
            "mapping_id": str(uuid.uuid4())[:8],
        }

    except Exception as e:
        return {"error": f"Schema ingestion failed: {str(e)}"}


# ─── Node 2: Score Similarity ───────────────────────────────────────

async def score_similarity_async(state: AgentState) -> dict:
    """Score all candidate field pairs using combined similarity."""
    try:
        candidate_pairs = state["candidate_pairs"]
        if not candidate_pairs:
            return {"error": "No candidate pairs to score"}

        scored_pairs = []
        tasks = []

        for pair in candidate_pairs:
            task = combined_score(
                pair["source"]["name"],
                pair["target"]["name"],
                pair["source"].get("description", ""),
                pair["target"].get("description", ""),
            )
            tasks.append((pair, task))

        # Run all scoring concurrently
        for pair, task in tasks:
            result = await task
            scored_pairs.append({
                "source_field": pair["source"]["name"],
                "target_field": pair["target"]["name"],
                "source_type": pair["source"].get("type", ""),
                "target_type": pair["target"].get("type", ""),
                "score": result["score"],
                "fuzzy_score": result.get("fuzzy_score", result["score"]),
                "reasoning": result["reasoning"],
            })

        # Sort by score descending
        scored_pairs.sort(key=lambda x: x["score"], reverse=True)

        return {"similarity_scores": scored_pairs}

    except Exception as e:
        return {"error": f"Similarity scoring failed: {str(e)}"}


def score_similarity(state: AgentState) -> dict:
    """Sync wrapper for the async scoring node."""
    try:
        loop = asyncio.get_event_loop()
        if loop.is_running():
            import concurrent.futures
            with concurrent.futures.ThreadPoolExecutor() as pool:
                result = pool.submit(
                    asyncio.run, score_similarity_async(state)
                ).result()
            return result
        else:
            return asyncio.run(score_similarity_async(state))
    except RuntimeError:
        return asyncio.run(score_similarity_async(state))


# ─── Node 3: Generate Mappings ──────────────────────────────────────

def generate_mappings(state: AgentState) -> dict:
    """Generate optimal field mappings using greedy best-match assignment.

    Uses a greedy algorithm: iterate through scored pairs from highest to lowest,
    assigning each source field to its best available target field.
    """
    try:
        scored_pairs = state["similarity_scores"]
        if not scored_pairs:
            return {"error": "No similarity scores available"}

        # Greedy assignment
        used_sources = set()
        used_targets = set()
        mappings = []

        for pair in scored_pairs:
            src = pair["source_field"]
            tgt = pair["target_field"]

            if src not in used_sources and tgt not in used_targets:
                mappings.append({
                    "source_field": src,
                    "target_field": tgt,
                    "confidence": pair["score"],
                    "reasoning": pair["reasoning"],
                    "status": "auto",
                })
                used_sources.add(src)
                used_targets.add(tgt)

        # Check for unmapped source fields
        all_sources = {p["source_field"] for p in scored_pairs}
        unmapped = all_sources - used_sources
        for field in unmapped:
            mappings.append({
                "source_field": field,
                "target_field": "UNMAPPED",
                "confidence": 0.0,
                "reasoning": "No suitable target field found",
                "status": "auto",
            })

        return {"mappings": mappings}

    except Exception as e:
        return {"error": f"Mapping generation failed: {str(e)}"}


# ─── Node 4: Check Confidence ───────────────────────────────────────

def check_confidence(state: AgentState) -> dict:
    """Evaluate overall mapping confidence and flag for review if needed."""
    try:
        mappings = state["mappings"]
        if not mappings:
            return {
                "overall_confidence": 0.0,
                "flagged_for_review": True,
                "llm_reasoning": "No mappings generated",
            }

        # Calculate overall confidence (average of all mapping confidences)
        valid_mappings = [m for m in mappings if m["target_field"] != "UNMAPPED"]
        if not valid_mappings:
            return {
                "overall_confidence": 0.0,
                "flagged_for_review": True,
                "llm_reasoning": "All fields are unmapped",
            }

        avg_confidence = sum(m["confidence"] for m in valid_mappings) / len(valid_mappings)

        # Check individual low-confidence mappings
        low_conf_fields = [
            m["source_field"] for m in valid_mappings
            if m["confidence"] < settings.confidence_threshold
        ]

        flagged = avg_confidence < settings.confidence_threshold or len(low_conf_fields) > 0

        reasoning_parts = [
            f"Overall confidence: {avg_confidence:.1%}",
            f"Threshold: {settings.confidence_threshold:.0%}",
            f"Fields mapped: {len(valid_mappings)}/{len(mappings)}",
        ]
        if low_conf_fields:
            reasoning_parts.append(
                f"Low confidence fields: {', '.join(low_conf_fields)}"
            )

        return {
            "overall_confidence": round(avg_confidence, 4),
            "flagged_for_review": flagged,
            "llm_reasoning": " | ".join(reasoning_parts),
        }

    except Exception as e:
        return {
            "overall_confidence": 0.0,
            "flagged_for_review": True,
            "error": f"Confidence check failed: {str(e)}",
        }
