from __future__ import annotations

from enum import Enum
from typing import Literal, Optional

from pydantic import BaseModel, Field


class DocId(str, Enum):
    BASE = "base"
    AMENDMENT = "amendment"


class Document(BaseModel):
    """A loaded document with its source identifier and extracted plaintext."""
    doc_id: DocId
    raw_text: str


class Locator(BaseModel):
    doc_id: DocId
    section_ref: Optional[str] = None
    term: Optional[str] = None
    start_char: int
    end_char: int


class SectionNode(BaseModel):
    section_ref: str
    heading: Optional[str] = None
    text: str
    locator: Locator


class DefinitionNode(BaseModel):
    term: str
    text: str
    locator: Locator


class BaseParseResult(BaseModel):
    sections: list[SectionNode] = Field(default_factory=list)
    definitions: list[DefinitionNode] = Field(default_factory=list)


class PatchType(str, Enum):
    SECTION = "section"
    DEFINITION = "definition"
    SCHEDULE = "schedule"


class Patch(BaseModel):
    type: PatchType
    target: str
    new_text: str
    locator: Locator


class DiffOp(BaseModel):
    op: Literal["eq", "add", "del"]
    text: str


class NumericChange(BaseModel):
    label_guess: str
    old: Optional[str] = None
    new: Optional[str] = None
    unit: str
    old_context: str = ""
    new_context: str = ""


class Severity(str, Enum):
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"


class ChangeItem(BaseModel):
    change_type: PatchType
    target: str
    heading: Optional[str] = None
    severity: Severity = Severity.LOW
    concepts: list[str] = Field(default_factory=list)
    old_text: Optional[str] = None
    new_text: Optional[str] = None
    diff_ops: list[DiffOp] = Field(default_factory=list)
    numeric_changes: list[NumericChange] = Field(default_factory=list)
    old_locator: Optional[Locator] = None
    new_locator: Optional[Locator] = None


class Summary(BaseModel):
    total_changes: int = 0
    section_changes: int = 0
    definition_changes: int = 0
    numeric_changes: int = 0
    high_severity: int = 0
    med_severity: int = 0
    low_severity: int = 0
    top_changes: list[str] = Field(default_factory=list)


class CompareResult(BaseModel):
    summary: Summary
    changes: list[ChangeItem] = Field(default_factory=list)
