"""Pydantic v2 schemas for AgreeWise clauses, provisions, and audit outputs."""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field

Category = Literal["collection", "sharing", "storage", "user_rights", "security"]
Risk = Literal["high", "med", "low"]


class Flag(BaseModel):
    """Compliance issue or risk identified in a policy clause."""

    clause_id: str | None = Field(default=None, description="Identifier of the flagged clause, if known.")
    clause_quote: str = Field(..., description="Verbatim quote from the policy clause.")
    category: Category = Field(..., description="Privacy category of the issue.")
    risk: Risk = Field(..., description="Severity level of the issue.")
    explanation: str = Field(..., description="Brief explanation of the compliance issue.")
    law_ref: str = Field(..., description="Identifier or citation of the relevant legal provision.")


class Contradiction(BaseModel):
    """Contradiction detected between two statements in the policy."""

    quote_a: str = Field(..., description="First conflicting policy quote.")
    quote_b: str = Field(..., description="Second conflicting policy quote.")
    explanation: str = Field(..., description="Explanation of how the two quotes contradict.")


class ChecklistItem(BaseModel):
    """Actionable remediation item ordered by priority."""

    priority: int = Field(..., ge=1, description="Priority rank starting at 1 (highest priority).")
    item: str = Field(..., description="Recommended action to address the issue.")
    clause_quote: str = Field(..., description="Relevant policy quote prompting the action.")


class AuditResult(BaseModel):
    """Complete policy audit output containing summary, flags, contradictions, and checklist."""

    summary: str = Field(..., description="Overall summary of the policy audit.")
    flags: list[Flag] = Field(default_factory=list, description="Compliance flags found in the policy.")
    contradictions: list[Contradiction] = Field(
        default_factory=list,
        description="Internal contradictions found in the policy.",
    )
    checklist: list[ChecklistItem] = Field(
        default_factory=list,
        description="Prioritized remediation checklist items.",
    )


class Clause(BaseModel):
    """Segmented policy clause with identifier and text."""

    id: str = Field(..., description="Unique identifier of the policy clause.")
    text: str = Field(..., description="Full text of the policy clause.")
    section: str | None = Field(
        default=None,
        description="Heading of the section the clause belongs to",
    )


class Window(BaseModel):
    """Overlapping text window of policy blocks for pipeline analysis."""

    id: str = Field(..., description="Unique identifier of the policy window.")
    text: str = Field(..., description="Normalized text content of the policy window.")


class ClauseLabel(BaseModel):
    """Classification label and risk rating assigned to a clause."""

    clause_id: str = Field(..., description="Identifier of the classified clause.")
    category: Category | Literal["other"] = Field(..., description="Assigned clause category.")
    risk: Risk = Field(..., description="Assigned risk level.")


class ClauseLabelList(BaseModel):
    """Collection of clause classification labels."""

    labels: list[ClauseLabel] = Field(..., description="List of classified clause labels.")


class Provision(BaseModel):
    """Legal provision record from the reference law corpus."""

    id: str = Field(..., description="Unique provision identifier.")
    law: str = Field(..., description="Name of the statute or regulation.")
    provision: str = Field(..., description="Section or article label.")
    heading: str = Field(..., description="Official heading of the provision.")
    text: str = Field(..., description="Verbatim legal text of the provision.")
    source_url: str = Field(..., description="Official source URL for the provision.")


class Statement(BaseModel):
    """Extracted privacy or security statement from a policy window."""

    quote: str = Field(..., description="Exact verbatim sentence or clause copied from the policy.")
    category: Category = Field(..., description="Assigned privacy category of the statement.")
    risk: Risk = Field(..., description="User-perspective risk level of the statement.")


class StatementList(BaseModel):
    """Collection of extracted policy statements."""

    statements: list[Statement] = Field(
        default_factory=list,
        description="Ordered list of extracted statements from the section.",
    )


class GroundedItem(BaseModel):
    """Grounding assessment for a single extracted policy statement."""

    index: int = Field(..., description="1-based index of the statement within the batch.")
    flag: bool = Field(..., description="Whether the statement raises a real user privacy concern.")
    risk: Risk = Field(..., description="Re-evaluated risk level with legal provisions in view.")
    explanation: str = Field(..., description="Plain explanation of the concern, or 'No concern.'")
    law_ref: str = Field(..., description="Matched candidate provision ID or 'no_provision_found'.")


class GroundedList(BaseModel):
    """Collection of grounded statement assessments for a batch."""

    items: list[GroundedItem] = Field(
        default_factory=list,
        description="Ordered list of grounded items matching the input batch.",
    )


class ContradictionItem(BaseModel):
    """Reasoning and verdict on whether a pair of statements contradicts."""

    index_a: int = Field(..., description="1-based index of the first statement in the group.")
    index_b: int = Field(..., description="1-based index of the second statement in the group.")
    reasoning: str = Field(..., description="Step-by-step analysis of whether both statements can hold.")
    contradiction: bool = Field(..., description="True only if the two statements contradict each other.")
    explanation: str = Field(..., description="Plain-language explanation of the conflict, or 'No contradiction.'")


class ContradictionList(BaseModel):
    """Collection of candidate contradiction evaluations."""

    items: list[ContradictionItem] = Field(
        default_factory=list,
        description="Evaluated pairs of potentially conflicting statements.",
    )


class ChecklistEntry(BaseModel):
    """Prioritized user action tied to a specific audit finding."""

    priority: int = Field(..., description="Priority rank starting at 1 (most important).")
    item: str = Field(..., description="Short imperative action or check for the user.")
    finding: int = Field(..., description="1-based index of the supporting finding.")


class SummaryResult(BaseModel):
    """Plain-language summary and prioritized user checklist."""

    summary: str = Field(..., description="ELI5 summary of the main privacy issues for the user.")
    checklist: list[ChecklistEntry] = Field(
        default_factory=list,
        description="Up to 8 prioritized checklist entries tied to findings.",
    )
