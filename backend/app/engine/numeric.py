"""Extract numeric mentions from change items and compute numeric diffs."""

import re
from dataclasses import dataclass

from app.schemas import ChangeItem, NumericChange

# ---- Numeric extraction patterns ----

_CURRENCY_RE = re.compile(
    r"\$\s*([\d,]+(?:\.\d+)?)\s*(million|billion|mm|bn|m|b)?",
    re.IGNORECASE,
)

_PERCENT_RE = re.compile(
    r"(\d+(?:\.\d+)?)\s*(%|percent|per\s+cent|basis\s+points|bps)",
    re.IGNORECASE,
)

_RATIO_RE = re.compile(
    r"(\d+(?:\.\d+)?)\s*(?:x|to\s+1(?:\.00)?|:\s*1(?:\.00)?)\b",
    re.IGNORECASE,
)


@dataclass
class _NumericMention:
    raw: str
    value: float
    unit: str
    context: str  # surrounding text for matching


def enrich_numeric_changes(changes: list[ChangeItem]) -> list[ChangeItem]:
    """For each ChangeItem, extract numeric mentions and emit NumericChange entries."""
    enriched: list[ChangeItem] = []
    for change in changes:
        old_mentions = _extract_mentions(change.old_text or "")
        new_mentions = _extract_mentions(change.new_text or "")
        numeric_changes = _match_and_diff(old_mentions, new_mentions)
        enriched.append(change.model_copy(update={"numeric_changes": numeric_changes}))
    return enriched


def _extract_mentions(text: str) -> list[_NumericMention]:
    mentions: list[_NumericMention] = []

    for m in _CURRENCY_RE.finditer(text):
        raw_num = m.group(1).replace(",", "")
        value = float(raw_num)
        suffix = (m.group(2) or "").lower()
        if suffix in ("million", "mm", "m"):
            unit = "USD millions"
        elif suffix in ("billion", "bn", "b"):
            unit = "USD billions"
        else:
            unit = "USD"
        ctx = _surrounding_context(text, m.start(), m.end())
        mentions.append(_NumericMention(raw=m.group(0).strip(), value=value, unit=unit, context=ctx))

    for m in _PERCENT_RE.finditer(text):
        value = float(m.group(1))
        unit_raw = m.group(2).lower()
        unit = "bps" if "bps" in unit_raw or "basis" in unit_raw else "%"
        ctx = _surrounding_context(text, m.start(), m.end())
        mentions.append(_NumericMention(raw=m.group(0).strip(), value=value, unit=unit, context=ctx))

    for m in _RATIO_RE.finditer(text):
        value = float(m.group(1))
        ctx = _surrounding_context(text, m.start(), m.end())
        mentions.append(_NumericMention(raw=m.group(0).strip(), value=value, unit="ratio", context=ctx))

    return mentions


def _surrounding_context(text: str, start: int, end: int, window: int = 60) -> str:
    ctx_start = max(0, start - window)
    ctx_end = min(len(text), end + window)
    return text[ctx_start:ctx_end].replace("\n", " ").strip()


def _match_and_diff(
    old_mentions: list[_NumericMention],
    new_mentions: list[_NumericMention],
) -> list[NumericChange]:
    """Match old and new numeric mentions by unit + context similarity, emit diffs."""
    results: list[NumericChange] = []
    used_new: set[int] = set()

    for old in old_mentions:
        best_idx = -1
        best_score = 0.0
        for j, new in enumerate(new_mentions):
            if j in used_new:
                continue
            if old.unit != new.unit:
                continue
            score = _context_similarity(old.context, new.context)
            if score > best_score:
                best_score = score
                best_idx = j

        if best_idx >= 0 and best_score > 0.3:
            new = new_mentions[best_idx]
            used_new.add(best_idx)
            if old.value != new.value:
                results.append(
                    NumericChange(
                        label_guess=_guess_label(old.context, new.context),
                        old=old.raw,
                        new=new.raw,
                        unit=old.unit,
                        old_context=old.context,
                        new_context=new.context,
                    )
                )

    # New mentions with no old match (newly added)
    for j, new in enumerate(new_mentions):
        if j not in used_new:
            has_unit_match = any(o.unit == new.unit for o in old_mentions)
            if not has_unit_match:
                results.append(
                    NumericChange(
                        label_guess=_guess_label("", new.context),
                        old=None,
                        new=new.raw,
                        unit=new.unit,
                        old_context="",
                        new_context=new.context,
                    )
                )

    return results


def _context_similarity(a: str, b: str) -> float:
    """Simple token overlap Jaccard similarity."""
    tokens_a = set(a.lower().split())
    tokens_b = set(b.lower().split())
    if not tokens_a or not tokens_b:
        return 0.0
    intersection = tokens_a & tokens_b
    union = tokens_a | tokens_b
    return len(intersection) / len(union)


_LABEL_KEYWORDS = [
    "Consolidated Leverage Ratio",
    "Consolidated Coverage Ratio",
    "Leverage Ratio",
    "Coverage Ratio",
    "Interest Coverage",
    "Restricted Payment",
    "basket",
    "cap",
    "maturity",
    "commitment",
    "EBITDA",
]


def _guess_label(old_ctx: str, new_ctx: str) -> str:
    combined = f"{old_ctx} {new_ctx}".lower()
    for kw in _LABEL_KEYWORDS:
        if kw.lower() in combined:
            return kw
    return "Numeric value"
