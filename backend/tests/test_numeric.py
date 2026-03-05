from app.engine.numeric import enrich_numeric_changes, _extract_mentions
from app.schemas import ChangeItem, DiffOp, Locator, DocId, PatchType


def _make_change(old_text: str, new_text: str) -> ChangeItem:
    return ChangeItem(
        change_type=PatchType.SECTION,
        target="Section 6.03",
        old_text=old_text,
        new_text=new_text,
        diff_ops=[DiffOp(op="eq", text="x")],
    )


def test_extracts_currency():
    mentions = _extract_mentions("up to $500,000,000 in aggregate")
    assert len(mentions) == 1
    assert mentions[0].value == 500_000_000
    assert mentions[0].unit == "USD"


def test_extracts_currency_with_suffix():
    mentions = _extract_mentions("amount of $750 million")
    assert len(mentions) == 1
    assert mentions[0].value == 750
    assert mentions[0].unit == "USD millions"


def test_extracts_percentage():
    mentions = _extract_mentions("rate of 2.50%")
    assert len(mentions) == 1
    assert mentions[0].value == 2.5
    assert mentions[0].unit == "%"


def test_extracts_ratio():
    mentions = _extract_mentions("Leverage Ratio does not exceed 4.00x")
    assert len(mentions) == 1
    assert mentions[0].value == 4.0
    assert mentions[0].unit == "ratio"


def test_extracts_ratio_colon_form():
    mentions = _extract_mentions("not exceed 4.50 to 1.00")
    assert len(mentions) >= 1
    assert any(m.value == 4.5 and m.unit == "ratio" for m in mentions)


def test_leverage_ratio_change_detected():
    old = "Leverage Ratio does not exceed 4.00x on a pro forma basis."
    new = "Leverage Ratio does not exceed 4.50x on a pro forma basis."
    changes = enrich_numeric_changes([_make_change(old, new)])
    nc = changes[0].numeric_changes
    assert len(nc) >= 1
    ratio_change = next(n for n in nc if n.unit == "ratio")
    assert ratio_change.old == "4.00x"
    assert ratio_change.new == "4.50x"
    assert "Leverage Ratio" in ratio_change.label_guess


def test_currency_cap_change_detected():
    old = "Restricted Payments not to exceed $500,000,000 in aggregate."
    new = "Restricted Payments not to exceed $750,000,000 in aggregate."
    changes = enrich_numeric_changes([_make_change(old, new)])
    nc = changes[0].numeric_changes
    assert len(nc) >= 1
    usd_change = next(n for n in nc if n.unit == "USD")
    assert usd_change.old == "$500,000,000"
    assert usd_change.new == "$750,000,000"


def test_no_change_when_values_identical():
    text = "Leverage Ratio not to exceed 4.00x."
    changes = enrich_numeric_changes([_make_change(text, text)])
    assert len(changes[0].numeric_changes) == 0
