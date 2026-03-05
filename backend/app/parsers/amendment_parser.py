"""Extract amendment patches from an amendment document.

Detects patterns like:
  - "Section X.Y is hereby amended and restated to read as follows:"
  - "The definition of 'TERM' is amended and restated as follows:"
  - "Section X.Y is hereby amended by adding/deleting/replacing ..."
  - "Schedule/Exhibit X is hereby replaced ..."
"""

import re
from typing import Optional

from app.schemas import DocId, Locator, Patch, PatchType

# ---- Section amendment patterns ----

_SECTION_RESTATE_RE = re.compile(
    r"(Section\s+\d+\.\d+[a-z]?)"  # target section ref
    r"(?:\s*\([^)]*\))?"  # optional parenthetical
    r"[^.]*?"  # filler words
    r"\bis\s+(?:hereby\s+)?amended\s+and\s+restated"
    r"(?:\s+in\s+its\s+entirety)?"
    r"\s+(?:to\s+read\s+)?as\s+follows\s*[:\.]",
    re.IGNORECASE | re.DOTALL,
)

_SECTION_AMEND_BY_RE = re.compile(
    r"(Section\s+\d+\.\d+[a-z]?)"
    r"(?:\s*\([^)]*\))?"
    r"[^.]*?"
    r"\bis\s+(?:hereby\s+)?amended\s+by\s+"
    r"(adding|deleting|replacing|inserting)",
    re.IGNORECASE | re.DOTALL,
)

# ---- Definition amendment patterns ----

_DEF_RESTATE_RE = re.compile(
    r"[Tt]he\s+definition\s+of\s+"
    r"(?:\u201c|\")([^\u201d\"]+)(?:\u201d|\")"
    r"[^.]*?"
    r"\bis\s+(?:hereby\s+)?(?:amended\s+and\s+restated|amended)"
    r"(?:\s+in\s+its\s+entirety)?"
    r"\s*(?:to\s+read\s+)?(?:as\s+follows|in\s+its\s+entirety\s+as\s+follows)"
    r"\s*[:\.]",
    re.IGNORECASE | re.DOTALL,
)

_DEF_AMEND_BY_RE = re.compile(
    r"[Tt]he\s+definition\s+of\s+"
    r"(?:\u201c|\")([^\u201d\"]+)(?:\u201d|\")"
    r"[^.]*?"
    r"\bis\s+(?:hereby\s+)?amended\s+by\s+"
    r"(adding|deleting|replacing|inserting)",
    re.IGNORECASE | re.DOTALL,
)

# ---- Schedule / Exhibit patterns ----

_SCHEDULE_RE = re.compile(
    r"(Schedule|Exhibit)\s+([A-Z0-9][A-Za-z0-9\-\.]*)"
    r"[^.]*?"
    r"\bis\s+(?:hereby\s+)?(replaced|amended|deleted)",
    re.IGNORECASE | re.DOTALL,
)

# Used to detect the start of the next amendment instruction (boundary for text capture)
_NEXT_PATCH_RE = re.compile(
    r"(?:"
    r"Section\s+\d+\.\d+[a-z]?\b[^.]*?\bis\s+(?:hereby\s+)?amended"
    r"|"
    r"[Tt]he\s+definition\s+of\s+(?:\u201c|\")[^\u201d\"]+"
    r"|"
    r"(?:Schedule|Exhibit)\s+[A-Z0-9][A-Za-z0-9\-\.]*[^.]*?\bis\s+(?:hereby\s+)?(?:replaced|amended)"
    r")",
    re.IGNORECASE | re.DOTALL,
)


def parse_amendment(raw_text: str) -> list[Patch]:
    patches: list[Patch] = []
    used_spans: list[tuple[int, int]] = []

    # Pass 1: Section full restatements
    for m in _SECTION_RESTATE_RE.finditer(raw_text):
        target = _normalize_section_ref(m.group(1))
        new_text = _capture_following_text(raw_text, m.end(), used_spans)
        if new_text is not None:
            loc = Locator(
                doc_id=DocId.AMENDMENT,
                section_ref=target,
                start_char=m.start(),
                end_char=m.end() + len(new_text),
            )
            patches.append(
                Patch(type=PatchType.SECTION, target=target, new_text=new_text.strip(), locator=loc)
            )
            used_spans.append((m.start(), loc.end_char))

    # Pass 2: Section partial amendments
    for m in _SECTION_AMEND_BY_RE.finditer(raw_text):
        if _overlaps(m.start(), m.end(), used_spans):
            continue
        target = _normalize_section_ref(m.group(1))
        new_text = _capture_following_text(raw_text, m.start(), used_spans)
        if new_text is not None:
            loc = Locator(
                doc_id=DocId.AMENDMENT,
                section_ref=target,
                start_char=m.start(),
                end_char=m.start() + len(new_text),
            )
            patches.append(
                Patch(type=PatchType.SECTION, target=target, new_text=new_text.strip(), locator=loc)
            )
            used_spans.append((m.start(), loc.end_char))

    # Pass 3: Definition restatements
    for m in _DEF_RESTATE_RE.finditer(raw_text):
        if _overlaps(m.start(), m.end(), used_spans):
            continue
        term = m.group(1).strip()
        new_text = _capture_following_text(raw_text, m.end(), used_spans)
        if new_text is not None:
            loc = Locator(
                doc_id=DocId.AMENDMENT,
                term=term,
                start_char=m.start(),
                end_char=m.end() + len(new_text),
            )
            patches.append(
                Patch(type=PatchType.DEFINITION, target=term, new_text=new_text.strip(), locator=loc)
            )
            used_spans.append((m.start(), loc.end_char))

    # Pass 4: Definition partial amendments
    for m in _DEF_AMEND_BY_RE.finditer(raw_text):
        if _overlaps(m.start(), m.end(), used_spans):
            continue
        term = m.group(1).strip()
        new_text = _capture_following_text(raw_text, m.start(), used_spans)
        if new_text is not None:
            loc = Locator(
                doc_id=DocId.AMENDMENT,
                term=term,
                start_char=m.start(),
                end_char=m.start() + len(new_text),
            )
            patches.append(
                Patch(type=PatchType.DEFINITION, target=term, new_text=new_text.strip(), locator=loc)
            )
            used_spans.append((m.start(), loc.end_char))

    # Pass 5: Schedule / Exhibit
    for m in _SCHEDULE_RE.finditer(raw_text):
        if _overlaps(m.start(), m.end(), used_spans):
            continue
        target = f"{m.group(1)} {m.group(2)}"
        new_text = _capture_following_text(raw_text, m.end(), used_spans)
        loc = Locator(
            doc_id=DocId.AMENDMENT,
            start_char=m.start(),
            end_char=m.end() + (len(new_text) if new_text else 0),
        )
        patches.append(
            Patch(
                type=PatchType.SCHEDULE,
                target=target,
                new_text=(new_text or "").strip(),
                locator=loc,
            )
        )
        used_spans.append((m.start(), loc.end_char))

    return patches


def _capture_following_text(
    text: str, start: int, used_spans: list[tuple[int, int]]
) -> Optional[str]:
    """Capture the text block following an amendment instruction until the next instruction."""
    remaining = text[start:]
    # Look for next patch instruction
    next_match = _NEXT_PATCH_RE.search(remaining, pos=1)
    if next_match:
        block = remaining[: next_match.start()].strip()
    else:
        block = remaining.strip()

    # Trim trailing boilerplate separators
    block = re.sub(r"\n\s*[-=]{3,}\s*$", "", block).strip()
    return block if block else None


def _overlaps(start: int, end: int, spans: list[tuple[int, int]]) -> bool:
    return any(s <= start < e or s < end <= e for s, e in spans)


def _normalize_section_ref(raw: str) -> str:
    m = re.match(r"(Section)\s+(\d+\.\d+[a-z]?)", raw, re.IGNORECASE)
    if m:
        return f"Section {m.group(2)}"
    return raw.strip()
