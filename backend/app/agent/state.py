"""
Omni-Bridge AI — LangGraph Agent State
Defines the TypedDict state that flows through the translation graph.
"""

from typing import TypedDict, Optional, Any


class AgentState(TypedDict):
    """State object for the schema translation LangGraph workflow.

    Each node in the graph reads from and writes to this state dict.
    LangGraph manages state transitions between nodes automatically.
    """

    # ─── Inputs ──────────────────────────────────────────────────
    source_schema: dict[str, Any]     # Source system schema definition
    target_schema: dict[str, Any]     # Target system schema definition
    source_system_name: str            # Human-readable source system name
    target_system_name: str            # Human-readable target system name

    # ─── Intermediate Processing ─────────────────────────────────
    source_fields: list[dict]          # Extracted source fields with metadata
    target_fields: list[dict]          # Extracted target fields with metadata
    candidate_pairs: list[dict]        # All possible field pairs to evaluate
    similarity_scores: list[dict]      # Scored candidate pairs

    # ─── Outputs ─────────────────────────────────────────────────
    mappings: list[dict]               # Final field mappings
    overall_confidence: float          # Aggregate confidence score (0-1)
    flagged_for_review: bool           # True if confidence < threshold
    llm_reasoning: str                 # LLM reasoning trace for transparency
    mapping_id: str                    # Unique identifier for this mapping

    # ─── Error Handling ──────────────────────────────────────────
    error: Optional[str]               # Error message if pipeline fails
