from app.parsers.amendment_parser import parse_amendment


AMENDMENT_FIXTURE = """\
FIRST AMENDMENT TO CREDIT AGREEMENT

This First Amendment (this "Amendment") is entered into as of December 16, 2020.

SECTION 1. Amendments to Credit Agreement.

(a) Section 6.03 of the Credit Agreement is hereby amended and restated in its entirety \
to read as follows:

Section 6.03. Restricted Payments. No Borrower will declare or make any Restricted \
Payment except that: (a) the Borrower may make Restricted Payments in an aggregate \
amount not to exceed $750,000,000 so long as the Consolidated Leverage Ratio does not \
exceed 4.50x on a pro forma basis.

(b) The definition of "Consolidated EBITDA" is hereby amended and restated in its \
entirety as follows:

"Consolidated EBITDA" means, for any period, Consolidated Net Income for such period \
plus the sum of (a) interest expense, (b) income tax expense, (c) depreciation, \
amortization, and (d) stock-based compensation expense.

(c) Section 6.04 of the Credit Agreement is hereby amended by adding the following \
sentence at the end thereof:

Notwithstanding the foregoing, the Consolidated Leverage Ratio may exceed the levels \
set forth above during any acquisition integration period by up to 0.50x.

SECTION 2. Miscellaneous.
"""


def test_extracts_section_restatement():
    patches = parse_amendment(AMENDMENT_FIXTURE)
    section_patches = [p for p in patches if p.type == "section"]
    targets = [p.target for p in section_patches]
    assert "Section 6.03" in targets


def test_section_restatement_new_text():
    patches = parse_amendment(AMENDMENT_FIXTURE)
    sec603 = next(p for p in patches if p.target == "Section 6.03")
    assert "$750,000,000" in sec603.new_text
    assert "4.50x" in sec603.new_text


def test_extracts_definition_restatement():
    patches = parse_amendment(AMENDMENT_FIXTURE)
    def_patches = [p for p in patches if p.type == "definition"]
    terms = [p.target for p in def_patches]
    assert "Consolidated EBITDA" in terms


def test_definition_restatement_new_text():
    patches = parse_amendment(AMENDMENT_FIXTURE)
    ebitda = next(p for p in patches if p.target == "Consolidated EBITDA")
    assert "stock-based compensation" in ebitda.new_text


def test_extracts_partial_amendment():
    patches = parse_amendment(AMENDMENT_FIXTURE)
    sec604 = [p for p in patches if p.target == "Section 6.04"]
    assert len(sec604) >= 1
    assert "acquisition integration" in sec604[0].new_text


def test_locator_offsets_valid():
    patches = parse_amendment(AMENDMENT_FIXTURE)
    for p in patches:
        assert p.locator.start_char >= 0
        assert p.locator.end_char > p.locator.start_char
        assert p.locator.doc_id == "amendment"


def test_no_duplicate_patches():
    patches = parse_amendment(AMENDMENT_FIXTURE)
    # Each target should appear at most once for this fixture
    targets = [p.target for p in patches]
    assert len(targets) == len(set(targets))


SIMPLE_AMENDMENT = """\
Section 2.01 is hereby amended and restated to read as follows:

Section 2.01. Committed Loans. Each Lender agrees to make loans up to $1,000,000,000.
"""


def test_simple_single_patch():
    patches = parse_amendment(SIMPLE_AMENDMENT)
    assert len(patches) == 1
    assert patches[0].target == "Section 2.01"
    assert "$1,000,000,000" in patches[0].new_text
