from app.engine.scoring import score_and_tag
from app.schemas import ChangeItem, DiffOp, NumericChange, PatchType, Severity


def _make_change(
    target: str = "Section 6.03",
    heading: str | None = None,
    old_text: str = "",
    new_text: str = "",
    change_type: PatchType = PatchType.SECTION,
    numeric_changes: list[NumericChange] | None = None,
) -> ChangeItem:
    return ChangeItem(
        change_type=change_type,
        target=target,
        heading=heading,
        old_text=old_text,
        new_text=new_text,
        diff_ops=[DiffOp(op="eq", text="x")],
        numeric_changes=numeric_changes or [],
    )


def test_restricted_payments_tagged_high():
    change = _make_change(
        heading="Restricted Payments",
        old_text="up to $500mm",
        new_text="up to $750mm",
    )
    [result] = score_and_tag([change])
    assert "Restricted Payments" in result.concepts
    assert result.severity == Severity.HIGH


def test_leverage_ratio_numeric_change_high():
    change = _make_change(
        heading="Financial Covenant",
        old_text="Leverage Ratio not to exceed 4.00x",
        new_text="Leverage Ratio not to exceed 4.50x",
        numeric_changes=[
            NumericChange(
                label_guess="Leverage Ratio",
                old="4.00x",
                new="4.50x",
                unit="ratio",
            )
        ],
    )
    [result] = score_and_tag([change])
    assert result.severity == Severity.HIGH
    assert "Financial Covenants" in result.concepts


def test_event_of_default_tagged_high():
    change = _make_change(
        heading="Events of Default",
        old_text="An Event of Default shall occur if ...",
        new_text="An Event of Default shall occur if ...",
    )
    [result] = score_and_tag([change])
    assert result.severity == Severity.HIGH
    assert "Events of Default" in result.concepts


def test_definition_change_is_medium():
    change = _make_change(
        target="Consolidated EBITDA",
        change_type=PatchType.DEFINITION,
        old_text='"Consolidated EBITDA" means ...',
        new_text='"Consolidated EBITDA" means ... plus stock comp.',
    )
    [result] = score_and_tag([change])
    assert result.severity == Severity.MEDIUM
    assert "EBITDA" in result.concepts


def test_boilerplate_is_low():
    change = _make_change(
        target="Section 10.01",
        heading="Governing Law",
        old_text="This Agreement shall be governed by New York law.",
        new_text="This Agreement shall be governed by New York law.",
    )
    [result] = score_and_tag([change])
    assert result.severity == Severity.LOW


def test_collateral_tagged_high():
    change = _make_change(
        heading="Collateral",
        old_text="The Collateral shall include ...",
        new_text="The Collateral shall include ... and real property.",
    )
    [result] = score_and_tag([change])
    assert result.severity == Severity.HIGH
    assert "Collateral" in result.concepts


def test_multiple_concepts_tagged():
    change = _make_change(
        heading="Restricted Payments",
        old_text="The Borrower shall not make any Restricted Payment or incur additional Indebtedness ...",
        new_text="The Borrower shall not make any Restricted Payment or incur additional Indebtedness ...",
    )
    [result] = score_and_tag([change])
    assert "Restricted Payments" in result.concepts
    assert "Debt" in result.concepts
