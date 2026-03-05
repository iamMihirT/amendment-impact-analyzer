"""Parse a base credit agreement into a section tree and definitions list.

Handles two primary SEC EDGAR section heading styles:
  Style A: "Section 1.01.\\nDefined Terms\\n" (Dayforce)
  Style B: "1.01\\n\\nDefined Terms\\n." (Brady/Jacobs compact)
"""

import re

from app.schemas import (
    BaseParseResult,
    DefinitionNode,
    DocId,
    Locator,
    SectionNode,
)

# Style A: "Section 1.01.\nDefined Terms\n" (heading on next line)
_STYLE_A_RE = re.compile(
    r"Section\s+(\d+\.\d+[a-z]?)\.\s*\n([^\n]+)\n",
)

# Style B: "1.01\n\nDefined Terms\n." (bare number, heading on next line, period after)
_STYLE_B_RE = re.compile(
    r"(?:^|\n)(\d+\.\d+[a-z]?)\s*\n\s*\n?([A-Z][^\n]{2,80})\n\s*\.",
    re.MULTILINE,
)

# Style C: "Section 6.03. Restricted Payments" (all on one line, traditional format)
_STYLE_C_RE = re.compile(
    r"^(?:SECTION|Section)\s+(\d+\.\d+[a-z]?)[\.\s]+([A-Z][^\n]{2,80})",
    re.MULTILINE,
)

# Definition trigger words
_DEF_TRIGGER = r"(means|shall mean|has the meaning|when used|refers to)"

_DEF_PATTERNS = [
    # Curly quotes
    re.compile(rf"\u201c([^\u201d]+)\u201d\s+{_DEF_TRIGGER}", re.IGNORECASE),
    # Straight quotes, term on same line
    re.compile(rf'"([^"\n]{{2,80}})"\s+{_DEF_TRIGGER}', re.IGNORECASE),
    # EDGAR HTML: "\nTerm\n" means (quotes on own lines)
    re.compile(rf'"\s*\n([^\n"]{{2,80}})\n\s*"\s*,?\s+{_DEF_TRIGGER}', re.IGNORECASE),
]


def parse_base(raw_text: str, doc_id: DocId = DocId.BASE) -> BaseParseResult:
    sections = _extract_sections(raw_text, doc_id)
    definitions = _extract_definitions(raw_text, sections, doc_id)
    return BaseParseResult(sections=sections, definitions=definitions)


def _find_body_start(text: str) -> int:
    """Find where the document body begins (after the Table of Contents).

    Strategy: find ARTICLE I/1 occurrences. The first one in the TOC is short
    (just a heading + page number); the body one is followed by section text.
    Pick the first ARTICLE I that is followed by actual section content
    (definition text or section headings) within 2000 chars.
    """
    article_re = re.compile(r"ARTICLE\s+[I1]\b", re.IGNORECASE)
    section_nearby = re.compile(
        r"(?:Defined Terms|Section\s+\d+\.\d+\.|^\d+\.\d+\s*$)",
        re.MULTILINE | re.IGNORECASE,
    )

    for m in article_re.finditer(text):
        following = text[m.start():m.start() + 2000]
        if section_nearby.search(following):
            return m.start()

    return 0


def _extract_sections(text: str, doc_id: DocId) -> list[SectionNode]:
    body_start = _find_body_start(text)
    body = text[body_start:]

    # Try all three styles, pick the one with the most matches
    styles = [
        ("A", list(_STYLE_A_RE.finditer(body))),
        ("B", list(_STYLE_B_RE.finditer(body))),
        ("C", list(_STYLE_C_RE.finditer(body))),
    ]
    best_name, best_matches = max(styles, key=lambda s: len(s[1]))

    raw_matches = [(m.start() + body_start, m.group(1), m.group(2).strip().rstrip("."))
                   for m in best_matches]

    # Deduplicate by section ref, keeping first body occurrence
    seen: dict[str, int] = {}
    unique: list[tuple[int, str, str]] = []
    for pos, num, heading in raw_matches:
        ref = _normalize_ref(num)
        if ref not in seen:
            seen[ref] = len(unique)
            unique.append((pos, ref, heading))

    unique.sort(key=lambda c: c[0])

    sections: list[SectionNode] = []
    for i, (pos, ref, heading) in enumerate(unique):
        end = unique[i + 1][0] if i + 1 < len(unique) else len(text)
        body_text = text[pos:end].strip()

        locator = Locator(
            doc_id=doc_id,
            section_ref=ref,
            start_char=pos,
            end_char=end,
        )
        sections.append(
            SectionNode(section_ref=ref, heading=heading or None, text=body_text, locator=locator)
        )

    return sections


def _normalize_ref(num: str) -> str:
    return f"Section {num}"


def _extract_definitions(
    text: str, sections: list[SectionNode], doc_id: DocId
) -> list[DefinitionNode]:
    defs_section = None
    for s in sections:
        if s.section_ref == "Section 1.01" or (
            s.heading and "defin" in s.heading.lower()
        ):
            defs_section = s
            break

    if defs_section is None:
        # Try with alternate numbering (1.1 vs 1.01)
        for s in sections:
            if s.section_ref == "Section 1.1" or s.section_ref == "Section 1.01":
                defs_section = s
                break

    if defs_section is None:
        defs_text = text
        defs_start = 0
    else:
        defs_text = defs_section.text
        defs_start = defs_section.locator.start_char

    definitions: list[DefinitionNode] = []
    seen_terms: set[str] = set()

    for pattern in _DEF_PATTERNS:
        for m in pattern.finditer(defs_text):
            term = m.group(1).strip()
            if len(term) < 2 or len(term) > 80:
                continue
            if term in seen_terms:
                continue
            seen_terms.add(term)

            def_start = m.start()
            rest = defs_text[m.end():]
            next_def = pattern.search(rest)
            if next_def:
                def_end = m.end() + next_def.start()
            else:
                dnl = re.search(r"\n\s*\n", rest)
                def_end = m.end() + dnl.start() if dnl else len(defs_text)

            def_text = defs_text[def_start:def_end].strip()

            locator = Locator(
                doc_id=doc_id,
                term=term,
                start_char=defs_start + def_start,
                end_char=defs_start + def_end,
            )
            definitions.append(
                DefinitionNode(term=term, text=def_text, locator=locator)
            )

    return definitions
