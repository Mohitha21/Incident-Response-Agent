"""Pydantic request and response models used by the API."""

from enum import Enum
from typing import List, Optional

from pydantic import AliasChoices, BaseModel, ConfigDict, Field, field_validator


class Severity(str, Enum):
    HIGH = "High"
    MEDIUM = "Medium"
    LOW = "Low"


class IncidentRequest(BaseModel):
    """Validated incident details submitted by a frontend or API client."""

    model_config = ConfigDict(str_strip_whitespace=True)

    title: str = Field(min_length=3, max_length=200)
    description: str = Field(min_length=10, max_length=10_000)
    application_name: str = Field(
        min_length=2,
        max_length=200,
        validation_alias=AliasChoices(
            "application_name",
            "system_name",
            "application",
        ),
    )
    system_name: Optional[str] = Field(default=None, max_length=200)
    error_message: Optional[str] = Field(default=None, max_length=5_000)

    @field_validator("title", "description", "application_name")
    @classmethod
    def reject_blank_values(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("The value must not be blank.")
        return value

    @field_validator("system_name")
    @classmethod
    def accept_legacy_system_name(cls, value: Optional[str]) -> Optional[str]:
        if value is not None and not value.strip():
            raise ValueError("The system name must not be blank.")
        return value

    def model_post_init(self, __context: object) -> None:
        if not self.application_name and self.system_name:
            object.__setattr__(self, "application_name", self.system_name)


class SimilarIncident(BaseModel):
    """A historical incident returned by Hindsight."""

    title: str
    summary: Optional[str] = None
    similarity_score: Optional[float] = Field(default=None, ge=0, le=1)
    resolved_solution: Optional[str] = None


class IncidentAnalysis(BaseModel):
    """Structured analysis generated for an incident."""

    incident_summary: str
    category: str
    severity: Severity
    possible_root_causes: List[str] = Field(min_length=1)
    troubleshooting_steps: List[str] = Field(min_length=1)
    preventive_measures: List[str] = Field(default_factory=list, min_length=1)
    preventive_recommendations: Optional[List[str]] = None
    similar_incidents: List[SimilarIncident] = Field(default_factory=list)

    def model_post_init(self, __context: object) -> None:
        if not self.preventive_measures and self.preventive_recommendations:
            object.__setattr__(
                self,
                "preventive_measures",
                self.preventive_recommendations,
            )


# Public response name requested by the Streamlit integration.
IncidentResponse = IncidentAnalysis


class ErrorResponse(BaseModel):
    """Consistent API error body."""

    detail: str
