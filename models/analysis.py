from enum import Enum
from typing import Optional

from pydantic import BaseModel, Field, field_validator


class Severity(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class AnalyzeRequest(BaseModel):
    question: str = Field(
        ...,
        min_length=1,
        description="Incident-related question",
    )
    logs: str = Field(
        ...,
        min_length=1,
        description="Raw logs or log excerpt",
    )
    metrics: Optional[str] = Field(
        default=None,
        description="Optional metrics, alerts, or monitoring snippets",
    )
    context: Optional[str] = Field(
        default=None,
        description="Optional operational or architecture context",
    )


class AnalyzeResponse(BaseModel):
    incident_summary: str = Field(
        ...,
        min_length=1,
        description="Short summary of the identified issue",
    )
    key_findings: list[str] = Field(
        ...,
        min_length=1,
        max_length=3,
        description="Main findings derived from the analysis",
    )
    probable_causes: list[str] = Field(
        ...,
        min_length=1,
        max_length=3,
        description="Likely causes of the issue",
    )
    recommended_checks: list[str] = Field(
        ...,
        min_length=1,
        max_length=3,
        description="Suggested next troubleshooting steps",
    )
    suggested_commands: list[str] = Field(
        ...,
        max_length=3,
        description="Read-only commands useful for further investigation",
    )
    severity: Severity = Field(
        ...,
        description="Estimated incident severity level",
    )

    @field_validator(
    "key_findings",
    "probable_causes",
    "recommended_checks",
    "suggested_commands",
    )
    @classmethod
    def validate_list_items(cls, values: list[str]) -> list[str]:
        cleaned = [value.strip() for value in values]

        if any(not value for value in cleaned):
            raise ValueError("List items must not be empty")

        unique_values = list(dict.fromkeys(cleaned))

        return unique_values
    
    @field_validator("suggested_commands")
    @classmethod
    def validate_suggested_commands(cls, commands: list[str]) -> list[str]:
        allowed_prefixes = (
            "kubectl get ",
            "kubectl describe ",
            "kubectl logs ",
        )

        forbidden_shell_tokens = (
            ";",
            "&&",
            "||",
            "|",
            "`",
            "$(",
            "\n",
            "\r",
        )

        for command in commands:
            if not command.startswith(allowed_prefixes):
                raise ValueError(
                    "Suggested commands must use only "
                    "kubectl get, kubectl describe, or kubectl logs"
                )

            if any(token in command for token in forbidden_shell_tokens):
                raise ValueError(
                    "Shell chaining and command substitution are not allowed"
                )

        return commands
