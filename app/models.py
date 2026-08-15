from enum import Enum
from pydantic import BaseModel, Field

class Severity(str, Enum):
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"
    CRITICAL = "CRITICAL"

class IncidentAnalysis(BaseModel):
    severity: Severity

    summary: str = Field(
            description="Short summary of the incident"
    )

    observed_facts: list[str] = Field(
            description=(
                "Only facts explicitly stated in the incident description. "
                "Do not infer or invent facts."
            )
    )

    probable_causes: list[str] = Field(
            description=(
                "Possible explanations for the observed facts. "
                "These are hypotheses, not confirmed facts."
            )
    )

    missing_information: list[str] = Field(
            description=(
                "Information needed to investigate the incident further."
            )
    )

    recommended_actions: list[str] = Field(
            description=(
                "Safe investigation steps. Prefer gathering evidence "
                "before performing destructive actions."
            )
    )

