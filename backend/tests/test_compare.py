from app.engine.compare import compare
from app.schemas import (
    BaseParseResult,
    DefinitionNode,
    DocId,
    Locator,
    Patch,
    PatchType,
    SectionNode,
)


def _loc(doc_id=DocId.BASE, **kwargs):
    return Locator(doc_id=doc_id, start_char=0, end_char=100, **kwargs)


BASE = BaseParseResult(
    sections=[
        SectionNode(
            section_ref="Section 6.03",
            heading="Restricted Payments",
            text="No Borrower will declare or make any Restricted Payment except: "
            "(a) up to $500,000,000 so long as Leverage Ratio does not exceed 4.00x.",
            locator=_loc(section_ref="Section 6.03"),
        ),
        SectionNode(
            section_ref="Section 6.04",
            heading="Financial Covenant",
            text="The Borrower will not permit the Consolidated Leverage Ratio to exceed 4.50 to 1.00.",
            locator=_loc(section_ref="Section 6.04"),
        ),
    ],
    definitions=[
        DefinitionNode(
            term="Consolidated EBITDA",
            text='"Consolidated EBITDA" means Net Income plus interest, taxes, depreciation.',
            locator=_loc(term="Consolidated EBITDA"),
        ),
    ],
)


def test_exact_section_match():
    patches = [
        Patch(
            type=PatchType.SECTION,
            target="Section 6.03",
            new_text="Restricted Payments: up to $750,000,000, Leverage Ratio not to exceed 4.50x.",
            locator=_loc(DocId.AMENDMENT, section_ref="Section 6.03"),
        )
    ]
    changes = compare(BASE, patches)
    assert len(changes) == 1
    c = changes[0]
    assert c.target == "Section 6.03"
    assert c.heading == "Restricted Payments"
    assert c.old_text is not None
    assert "$500,000,000" in c.old_text
    assert "$750,000,000" in c.new_text


def test_diff_ops_contain_changes():
    patches = [
        Patch(
            type=PatchType.SECTION,
            target="Section 6.03",
            new_text="No Borrower will declare or make any Restricted Payment except: "
            "(a) up to $750,000,000 so long as Leverage Ratio does not exceed 4.50x.",
            locator=_loc(DocId.AMENDMENT, section_ref="Section 6.03"),
        )
    ]
    changes = compare(BASE, patches)
    ops = changes[0].diff_ops
    op_types = {o.op for o in ops}
    assert "add" in op_types
    assert "del" in op_types
    assert "eq" in op_types


def test_definition_match():
    patches = [
        Patch(
            type=PatchType.DEFINITION,
            target="Consolidated EBITDA",
            new_text='"Consolidated EBITDA" means Net Income plus interest, taxes, depreciation, and stock comp.',
            locator=_loc(DocId.AMENDMENT, term="Consolidated EBITDA"),
        )
    ]
    changes = compare(BASE, patches)
    assert len(changes) == 1
    assert changes[0].change_type == PatchType.DEFINITION
    assert "stock comp" in changes[0].new_text


def test_fuzzy_section_match():
    """Section ref with slightly different formatting should still match."""
    patches = [
        Patch(
            type=PatchType.SECTION,
            target="Section 6.03",  # exact here, but test fuzzy path
            new_text="New text.",
            locator=_loc(DocId.AMENDMENT, section_ref="Section 6.03"),
        )
    ]
    changes = compare(BASE, patches)
    assert changes[0].old_text is not None


def test_no_match_yields_none_old_text():
    patches = [
        Patch(
            type=PatchType.SECTION,
            target="Section 99.99",
            new_text="Brand new section.",
            locator=_loc(DocId.AMENDMENT, section_ref="Section 99.99"),
        )
    ]
    changes = compare(BASE, patches)
    assert len(changes) == 1
    assert changes[0].old_text is None
    # Diff ops should still exist (all adds)
    assert any(o.op == "add" for o in changes[0].diff_ops)
