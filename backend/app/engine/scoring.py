"""Deterministic materiality scoring and concept tagging for change items."""

from app.schemas import ChangeItem, PatchType, Severity

# Concept keyword mappings: concept name -> list of keyword patterns (lowercase)
_CONCEPT_KEYWORDS: dict[str, list[str]] = {
    "Restricted Payments": ["restricted payment"],
    "Liens": ["lien"],
    "Debt": ["debt", "indebtedness", "borrowing"],
    "Guarantees": ["guarantee", "guarantor"],
    "Collateral": ["collateral", "security interest", "pledge"],
    "Events of Default": ["event of default", "events of default"],
    "Financial Covenants": [
        "financial covenant",
        "leverage ratio",
        "coverage ratio",
        "interest coverage",
        "consolidated leverage",
        "consolidated coverage",
    ],
    "Maturity": ["maturity", "termination date"],
    "Interest Rate": ["interest rate", "applicable rate", "applicable margin", "libor", "sofr"],
    "EBITDA": ["ebitda"],
    "Baskets & Caps": ["basket", "cap ", "threshold"],
    "Investments": ["investment", "permitted investment"],
    "Prepayments": ["prepayment", "mandatory prepayment"],
}

# HIGH severity keywords (lowercase substrings)
_HIGH_KEYWORDS = [
    "leverage ratio",
    "coverage ratio",
    "event of default",
    "events of default",
    "collateral",
    "maturity",
    "termination date",
    "restricted payment",
    "lien",
    "fundamental change",
]

# MEDIUM severity keywords
_MEDIUM_KEYWORDS = [
    "definition",
    "basket",
    "cap",
    "exception",
    "carve-out",
    "carveout",
    "threshold",
    "permitted",
    "investment",
]

# LOW severity keywords (boilerplate)
_LOW_KEYWORDS = [
    "notice",
    "governing law",
    "miscellaneous",
    "counterpart",
    "amendment",
    "waiver",
    "administrative",
    "agent",
]


def score_and_tag(changes: list[ChangeItem]) -> list[ChangeItem]:
    result: list[ChangeItem] = []
    for change in changes:
        concepts = _tag_concepts(change)
        severity = _score_severity(change, concepts)
        result.append(
            change.model_copy(update={"concepts": concepts, "severity": severity})
        )
    return result


def _tag_concepts(change: ChangeItem) -> list[str]:
    combined = _combined_text(change).lower()
    concepts: list[str] = []
    for concept, keywords in _CONCEPT_KEYWORDS.items():
        if any(kw in combined for kw in keywords):
            concepts.append(concept)
    return concepts


def _score_severity(change: ChangeItem, concepts: list[str]) -> Severity:
    combined = _combined_text(change).lower()

    # Ratio-type numeric changes are always HIGH
    if any(nc.unit == "ratio" for nc in change.numeric_changes):
        return Severity.HIGH

    if any(kw in combined for kw in _HIGH_KEYWORDS):
        return Severity.HIGH

    if change.change_type == PatchType.DEFINITION:
        return Severity.MEDIUM

    if any(kw in combined for kw in _MEDIUM_KEYWORDS):
        return Severity.MEDIUM

    if change.numeric_changes:
        return Severity.MEDIUM

    if any(kw in combined for kw in _LOW_KEYWORDS):
        return Severity.LOW

    return Severity.LOW


def _combined_text(change: ChangeItem) -> str:
    parts = [
        change.target or "",
        change.heading or "",
        change.old_text or "",
        change.new_text or "",
    ]
    return " ".join(parts)
