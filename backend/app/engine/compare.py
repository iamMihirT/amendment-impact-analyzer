"""Map amendment patches to base sections/definitions and compute text diffs.

Supports two modes:
  Mode 1 (patch-based): Traditional amendment patches mapped to base sections.
  Mode 2 (structure-aware): Full-doc diff when both docs are parsed as section trees.
"""

from typing import TypeVar

from diff_match_patch import diff_match_patch
from rapidfuzz import fuzz, process

from app.schemas import (
    BaseParseResult,
    ChangeItem,
    DiffOp,
    Patch,
    PatchType,
)

_T = TypeVar("_T")

_FUZZY_THRESHOLD = 80
_dmp = diff_match_patch()


def compare(base: BaseParseResult, patches: list[Patch]) -> list[ChangeItem]:
    """Mode 1: Map amendment patches to base and diff."""
    section_index = {s.section_ref: s for s in base.sections}
    def_index = {d.term: d for d in base.definitions}

    changes: list[ChangeItem] = []

    for patch in patches:
        if patch.type == PatchType.SECTION:
            old_node = _fuzzy_lookup(patch.target, section_index)
            old_text = old_node.text if old_node else None
            heading = old_node.heading if old_node else None
            old_locator = old_node.locator if old_node else None
        elif patch.type == PatchType.DEFINITION:
            old_node = _fuzzy_lookup(patch.target, def_index)
            old_text = old_node.text if old_node else None
            heading = None
            old_locator = old_node.locator if old_node else None
        else:
            old_text = None
            heading = None
            old_locator = None

        diff_ops = _compute_diff(old_text or "", patch.new_text)

        changes.append(
            ChangeItem(
                change_type=patch.type,
                target=patch.target,
                heading=heading,
                old_text=old_text,
                new_text=patch.new_text,
                diff_ops=diff_ops,
                old_locator=old_locator,
                new_locator=patch.locator,
            )
        )

    return changes


def compare_full_docs(
    base: BaseParseResult, amended: BaseParseResult
) -> list[ChangeItem]:
    """Mode 2: Structure-aware diff of two full section trees."""
    changes: list[ChangeItem] = []

    amended_section_index = {s.section_ref: s for s in amended.sections}
    amended_def_index = {d.term: d for d in amended.definitions}

    # Diff matched sections
    for base_sec in base.sections:
        amended_sec = _fuzzy_lookup(base_sec.section_ref, amended_section_index)
        if amended_sec is None:
            continue

        diff_ops = _compute_diff(base_sec.text, amended_sec.text)
        has_changes = any(op.op != "eq" for op in diff_ops)
        if not has_changes:
            continue

        changes.append(
            ChangeItem(
                change_type=PatchType.SECTION,
                target=base_sec.section_ref,
                heading=base_sec.heading or amended_sec.heading,
                old_text=base_sec.text,
                new_text=amended_sec.text,
                diff_ops=diff_ops,
                old_locator=base_sec.locator,
                new_locator=amended_sec.locator,
            )
        )

    # Diff matched definitions
    for base_def in base.definitions:
        amended_def = _fuzzy_lookup(base_def.term, amended_def_index)
        if amended_def is None:
            continue

        diff_ops = _compute_diff(base_def.text, amended_def.text)
        has_changes = any(op.op != "eq" for op in diff_ops)
        if not has_changes:
            continue

        changes.append(
            ChangeItem(
                change_type=PatchType.DEFINITION,
                target=base_def.term,
                old_text=base_def.text,
                new_text=amended_def.text,
                diff_ops=diff_ops,
                old_locator=base_def.locator,
                new_locator=amended_def.locator,
            )
        )

    return changes


def _fuzzy_lookup(target: str, index: dict[str, _T]) -> _T | None:
    """Exact lookup with fuzzy fallback. Works for SectionNode, DefinitionNode, etc."""
    if target in index:
        return index[target]

    keys = list(index.keys())
    if not keys:
        return None
    match = process.extractOne(target, keys, scorer=fuzz.ratio)
    if match and match[1] >= _FUZZY_THRESHOLD:
        return index[match[0]]
    return None


def _compute_diff(old_text: str, new_text: str) -> list[DiffOp]:
    """Produce a list of diff ops using diff-match-patch."""
    diffs = _dmp.diff_main(old_text, new_text)
    _dmp.diff_cleanupSemantic(diffs)

    ops: list[DiffOp] = []
    for op_code, text in diffs:
        if op_code == 0:
            ops.append(DiffOp(op="eq", text=text))
        elif op_code == -1:
            ops.append(DiffOp(op="del", text=text))
        elif op_code == 1:
            ops.append(DiffOp(op="add", text=text))
    return ops
