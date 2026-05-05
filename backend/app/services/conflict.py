"""
Omni-Bridge AI — Conflict Resolution Service
Implements timestamp-based conflict resolution: SWS wins when timestamps conflict.
"""

from datetime import datetime
from typing import Any


def resolve_conflict(
    record_id: str,
    sws_data: dict[str, Any],
    legacy_data: dict[str, Any],
    sws_timestamp: str,
    legacy_timestamp: str,
) -> dict:
    """Resolve conflicts between SWS and Legacy system data.

    Resolution Rule: SWS timestamp wins (most recent modern system data preferred).
    If timestamps are equal, SWS still wins as the authoritative source.

    Returns:
        dict with merged_data, conflict_details, and metadata.
    """
    try:
        sws_ts = datetime.fromisoformat(sws_timestamp.replace("Z", "+00:00"))
        legacy_ts = datetime.fromisoformat(legacy_timestamp.replace("Z", "+00:00"))
    except ValueError:
        sws_ts = datetime.utcnow()
        legacy_ts = datetime.utcnow()

    # Determine the winning system
    sws_wins = sws_ts >= legacy_ts
    winning_system = "SWS" if sws_wins else "Legacy"

    # Find all fields across both systems
    all_fields = set(list(sws_data.keys()) + list(legacy_data.keys()))

    merged_data = {}
    conflict_details = []

    for field in sorted(all_fields):
        sws_value = sws_data.get(field)
        legacy_value = legacy_data.get(field)

        if sws_value is not None and legacy_value is not None:
            # Both systems have this field
            if sws_value != legacy_value:
                # CONFLICT detected
                resolved_value = sws_value if sws_wins else legacy_value
                conflict_details.append({
                    "field_name": field,
                    "sws_value": sws_value,
                    "legacy_value": legacy_value,
                    "resolved_value": resolved_value,
                    "resolution_rule": f"{winning_system} timestamp wins ({sws_timestamp} vs {legacy_timestamp})",
                })
                merged_data[field] = resolved_value
            else:
                # Same value, no conflict
                merged_data[field] = sws_value
        elif sws_value is not None:
            merged_data[field] = sws_value
        elif legacy_value is not None:
            merged_data[field] = legacy_value

    return {
        "record_id": record_id,
        "merged_data": merged_data,
        "conflicts_found": len(conflict_details),
        "conflicts_resolved": len(conflict_details),
        "conflict_details": conflict_details,
        "winning_system": winning_system,
        "resolution_timestamp": datetime.utcnow().isoformat(),
    }
