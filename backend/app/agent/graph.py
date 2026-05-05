"""
Omni-Bridge AI — LangGraph State Graph
Defines and compiles the schema translation workflow graph.

Graph Flow:
  START → ingest_schemas → score_similarity → generate_mappings → check_confidence → END
"""

from langgraph.graph import StateGraph, START, END

from app.agent.state import AgentState
from app.agent.nodes import (
    ingest_schemas,
    score_similarity,
    generate_mappings,
    check_confidence,
)


def build_translation_graph() -> StateGraph:
    """Build and compile the schema translation LangGraph.

    Returns a compiled graph that can be invoked with:
        result = graph.invoke({
            "source_schema": {...},
            "target_schema": {...},
            "source_system_name": "Legacy System A",
            "target_system_name": "SWS System B",
        })
    """
    # Initialize the state graph with our AgentState schema
    builder = StateGraph(AgentState)

    # ─── Add Nodes ───────────────────────────────────────────────
    builder.add_node("ingest_schemas", ingest_schemas)
    builder.add_node("score_similarity", score_similarity)
    builder.add_node("generate_mappings", generate_mappings)
    builder.add_node("check_confidence", check_confidence)

    # ─── Define Edges (Linear Pipeline) ──────────────────────────
    builder.add_edge(START, "ingest_schemas")
    builder.add_edge("ingest_schemas", "score_similarity")
    builder.add_edge("score_similarity", "generate_mappings")
    builder.add_edge("generate_mappings", "check_confidence")
    builder.add_edge("check_confidence", END)

    # ─── Compile ─────────────────────────────────────────────────
    graph = builder.compile()

    return graph


# Singleton compiled graph instance
translation_graph = build_translation_graph()
