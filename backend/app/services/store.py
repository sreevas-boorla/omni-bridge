"""
Omni-Bridge AI — In-Memory Data Store
Provides thread-safe in-memory storage for mappings, validation queue, and stats.
In production, this would be backed by PostgreSQL or Redis.
"""

import threading
from datetime import datetime
from typing import Any


class OmniBridgeStore:
    """Thread-safe in-memory store for the MVP."""

    def __init__(self):
        self._lock = threading.Lock()
        self.mappings: dict[str, dict[str, Any]] = {}
        self.validation_queue: list[dict[str, Any]] = []
        self.conflict_log: list[dict[str, Any]] = []
        self.stats = {
            "total_translations": 0,
            "auto_approved": 0,
            "flagged_for_review": 0,
            "human_approved": 0,
            "human_rejected": 0,
            "human_edited": 0,
            "conflicts_resolved": 0,
            "confidence_sum": 0.0,
        }

    # ─── Mappings ────────────────────────────────────────────────

    def save_mapping(self, mapping_id: str, mapping_data: dict) -> None:
        """Store a completed schema mapping."""
        with self._lock:
            self.mappings[mapping_id] = mapping_data
            self.stats["total_translations"] += 1
            self.stats["confidence_sum"] += mapping_data.get("overall_confidence", 0)

            if mapping_data.get("flagged_for_review"):
                self.stats["flagged_for_review"] += 1
            else:
                self.stats["auto_approved"] += 1

    def get_mapping(self, mapping_id: str) -> dict | None:
        """Retrieve a mapping by ID."""
        return self.mappings.get(mapping_id)

    def get_all_mappings(self) -> list[dict]:
        """Return all mappings, most recent first."""
        return list(reversed(self.mappings.values()))

    # ─── Validation Queue ────────────────────────────────────────

    def add_to_validation_queue(self, item: dict) -> None:
        """Add a flagged mapping to the human review queue."""
        with self._lock:
            item["queued_at"] = datetime.utcnow().isoformat()
            self.validation_queue.append(item)

    def get_validation_queue(self) -> list[dict]:
        """Return all pending validation items."""
        return [
            item for item in self.validation_queue
            if item.get("status", "pending") == "pending"
        ]

    def update_validation_item(self, mapping_id: str, action: str,
                                field_index: int | None = None,
                                new_target_field: str | None = None,
                                reviewer_notes: str = "") -> dict | None:
        """Process a human validation action on a queued item."""
        with self._lock:
            # Find the item in the queue
            queue_item = None
            for item in self.validation_queue:
                if item.get("mapping_id") == mapping_id:
                    queue_item = item
                    break

            if not queue_item:
                return None

            if action == "approve":
                queue_item["status"] = "approved"
                queue_item["reviewed_at"] = datetime.utcnow().isoformat()
                queue_item["reviewer_notes"] = reviewer_notes
                self.stats["human_approved"] += 1

                # Also update the stored mapping
                if mapping_id in self.mappings:
                    self.mappings[mapping_id]["status"] = "approved"
                    for m in self.mappings[mapping_id].get("mappings", []):
                        m["status"] = "approved"

            elif action == "edit" and field_index is not None and new_target_field:
                mappings_list = queue_item.get("mappings", [])
                if 0 <= field_index < len(mappings_list):
                    mappings_list[field_index]["target_field"] = new_target_field
                    mappings_list[field_index]["status"] = "edited"
                    mappings_list[field_index]["confidence"] = 1.0
                queue_item["reviewer_notes"] = reviewer_notes
                self.stats["human_edited"] += 1

                # Update stored mapping too
                if mapping_id in self.mappings:
                    stored = self.mappings[mapping_id].get("mappings", [])
                    if 0 <= field_index < len(stored):
                        stored[field_index]["target_field"] = new_target_field
                        stored[field_index]["status"] = "edited"
                        stored[field_index]["confidence"] = 1.0

            elif action == "reject":
                queue_item["status"] = "rejected"
                queue_item["reviewed_at"] = datetime.utcnow().isoformat()
                queue_item["reviewer_notes"] = reviewer_notes
                self.stats["human_rejected"] += 1

                if mapping_id in self.mappings:
                    self.mappings[mapping_id]["status"] = "rejected"

            return queue_item

    # ─── Conflict Log ────────────────────────────────────────────

    def log_conflict(self, conflict_data: dict) -> None:
        """Record a resolved conflict."""
        with self._lock:
            conflict_data["resolved_at"] = datetime.utcnow().isoformat()
            self.conflict_log.append(conflict_data)
            self.stats["conflicts_resolved"] += 1

    def get_conflict_log(self) -> list[dict]:
        """Return all resolved conflicts, most recent first."""
        return list(reversed(self.conflict_log))

    # ─── Statistics ──────────────────────────────────────────────

    def get_stats(self) -> dict:
        """Return dashboard statistics."""
        with self._lock:
            total = self.stats["total_translations"]
            avg_conf = (
                self.stats["confidence_sum"] / total if total > 0 else 0.0
            )
            return {
                "total_translations": total,
                "auto_approved": self.stats["auto_approved"],
                "flagged_for_review": self.stats["flagged_for_review"],
                "human_approved": self.stats["human_approved"],
                "human_rejected": self.stats["human_rejected"],
                "human_edited": self.stats["human_edited"],
                "conflicts_resolved": self.stats["conflicts_resolved"],
                "avg_confidence": round(avg_conf, 3),
                "recent_translations": self.get_all_mappings()[:5],
            }


# Singleton store instance
store = OmniBridgeStore()
