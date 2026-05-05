"""
Omni-Bridge AI — Pydantic Models
Request/response schemas for all API endpoints.
"""

from pydantic import BaseModel, Field
from typing import Optional, Any
from datetime import datetime
from enum import Enum


# ─── Schema Translation ─────────────────────────────────────────────

class FieldMapping(BaseModel):
    """A single field-to-field mapping with confidence score."""
    source_field: str
    target_field: str
    confidence: float = Field(ge=0.0, le=1.0)
    reasoning: str = ""
    status: str = "auto"  # auto | approved | edited | rejected


class SchemaTranslationRequest(BaseModel):
    """Request to translate between two JSON schemas."""
    source_schema: dict[str, Any] = Field(
        ...,
        description="Source system JSON schema (field_name -> type/description)",
        json_schema_extra={
            "example": {
                "ApplicantName": {"type": "string", "description": "Full name of the applicant"},
                "DOB": {"type": "string", "description": "Date of birth in DD/MM/YYYY"},
                "FatherName": {"type": "string", "description": "Father's name"},
                "Address": {"type": "string", "description": "Residential address"},
                "DistrictCode": {"type": "integer", "description": "District code number"},
            }
        },
    )
    target_schema: dict[str, Any] = Field(
        ...,
        description="Target system JSON schema (field_name -> type/description)",
        json_schema_extra={
            "example": {
                "citizen_full_name": {"type": "string", "description": "Citizen full name"},
                "date_of_birth": {"type": "string", "description": "Date of birth ISO 8601"},
                "parent_guardian_name": {"type": "string", "description": "Parent or guardian name"},
                "residential_address": {"type": "string", "description": "Full residential address"},
                "district_id": {"type": "integer", "description": "District identifier"},
            }
        },
    )
    source_system_name: str = "Legacy System A"
    target_system_name: str = "SWS System B"


class SchemaTranslationResponse(BaseModel):
    """Response containing the generated field mappings."""
    mapping_id: str
    source_system: str
    target_system: str
    mappings: list[FieldMapping]
    overall_confidence: float = Field(ge=0.0, le=1.0)
    flagged_for_review: bool
    llm_reasoning: str = ""
    created_at: str = Field(default_factory=lambda: datetime.utcnow().isoformat())
    status: str = "pending"  # pending | approved | rejected


# ─── Data Translation ───────────────────────────────────────────────

class DataTranslationRequest(BaseModel):
    """Request to translate actual data using a stored mapping."""
    mapping_id: str
    source_data: dict[str, Any] = Field(
        ...,
        json_schema_extra={
            "example": {
                "ApplicantName": "Rajesh Kumar",
                "DOB": "15/08/1990",
                "FatherName": "Suresh Kumar",
                "Address": "42 MG Road, Bangalore",
                "DistrictCode": 572,
            }
        },
    )


class DataTranslationResponse(BaseModel):
    """Response with the translated data payload."""
    mapping_id: str
    source_data: dict[str, Any]
    translated_data: dict[str, Any]
    fields_translated: int
    fields_skipped: int


# ─── Validation Queue ───────────────────────────────────────────────

class ValidationActionEnum(str, Enum):
    approve = "approve"
    edit = "edit"
    reject = "reject"


class ValidationAction(BaseModel):
    """Admin action on a flagged mapping."""
    mapping_id: str
    field_index: Optional[int] = None  # None = action on entire mapping
    action: ValidationActionEnum
    new_target_field: Optional[str] = None  # Only for 'edit' action
    reviewer_notes: str = ""


class ValidationQueueItem(BaseModel):
    """An item in the human review queue."""
    mapping_id: str
    source_system: str
    target_system: str
    mappings: list[FieldMapping]
    overall_confidence: float
    created_at: str
    status: str = "pending"


# ─── Conflict Resolution ────────────────────────────────────────────

class ConflictResolutionRequest(BaseModel):
    """Request to resolve a data conflict between two systems."""
    record_id: str
    sws_data: dict[str, Any] = Field(
        ...,
        json_schema_extra={
            "example": {
                "citizen_full_name": "Rajesh Kumar Singh",
                "residential_address": "42 MG Road, Bangalore 560001",
            }
        },
    )
    legacy_data: dict[str, Any] = Field(
        ...,
        json_schema_extra={
            "example": {
                "citizen_full_name": "Rajesh Kumar",
                "residential_address": "42 MG Road, Bangalore",
            }
        },
    )
    sws_timestamp: str = Field(
        ..., description="ISO 8601 timestamp of SWS update"
    )
    legacy_timestamp: str = Field(
        ..., description="ISO 8601 timestamp of legacy update"
    )


class ConflictField(BaseModel):
    """Details of a single conflicting field."""
    field_name: str
    sws_value: Any
    legacy_value: Any
    resolved_value: Any
    resolution_rule: str


class ConflictResolutionResponse(BaseModel):
    """Response with the merged record and conflict details."""
    record_id: str
    merged_data: dict[str, Any]
    conflicts_found: int
    conflicts_resolved: int
    conflict_details: list[ConflictField]
    winning_system: str
    resolution_timestamp: str = Field(
        default_factory=lambda: datetime.utcnow().isoformat()
    )


# ─── Dashboard Stats ────────────────────────────────────────────────

class DashboardStats(BaseModel):
    """Aggregated statistics for the monitoring dashboard."""
    total_translations: int = 0
    auto_approved: int = 0
    flagged_for_review: int = 0
    human_approved: int = 0
    human_rejected: int = 0
    conflicts_resolved: int = 0
    avg_confidence: float = 0.0
    recent_translations: list[dict] = []
