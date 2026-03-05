from app.parsers.base_parser import parse_base


MINI_CREDIT_AGREEMENT = """\
CREDIT AGREEMENT

dated as of March 27, 2019

ARTICLE I
DEFINITIONS AND ACCOUNTING TERMS

Section 1.01. Defined Terms

As used in this Agreement, the following terms shall have the meanings set forth below:

"Consolidated EBITDA" means, for any period, Consolidated Net Income for such period plus \
the sum of (a) interest expense, (b) income tax expense, (c) depreciation and amortization.

"Consolidated Leverage Ratio" means, as of any date of determination, the ratio of \
(a) Consolidated Funded Indebtedness as of such date to (b) Consolidated EBITDA for the \
most recently completed four fiscal quarter period.

"Applicable Rate" means a percentage per annum equal to 2.50%.

ARTICLE II
THE COMMITMENTS AND CREDIT EXTENSIONS

Section 2.01. Committed Loans

Subject to the terms and conditions set forth herein, each Lender severally agrees to \
make loans to the Borrower from time to time, on any Business Day during the Availability \
Period, in an aggregate amount not to exceed such Lender's Commitment.

Section 2.02. Borrowings and Conversions

The Borrower may borrow under the Committed Loan Commitments during the Availability \
Period on any Business Day; provided that the Borrower shall give the Administrative Agent \
irrevocable notice.

ARTICLE VI
NEGATIVE COVENANTS

Section 6.03. Restricted Payments

No Borrower will declare or make any Restricted Payment except that: (a) the Borrower may \
make Restricted Payments in an aggregate amount not to exceed $500,000,000 so long as the \
Consolidated Leverage Ratio does not exceed 4.00x on a pro forma basis.

Section 6.04. Financial Covenant

The Borrower will not permit the Consolidated Leverage Ratio as at the end of any fiscal \
quarter to exceed 4.50 to 1.00.
"""


def test_extracts_sections():
    result = parse_base(MINI_CREDIT_AGREEMENT)
    refs = [s.section_ref for s in result.sections]
    assert "Section 1.01" in refs
    assert "Section 2.01" in refs
    assert "Section 2.02" in refs
    assert "Section 6.03" in refs
    assert "Section 6.04" in refs


def test_section_heading_captured():
    result = parse_base(MINI_CREDIT_AGREEMENT)
    sec_map = {s.section_ref: s for s in result.sections}
    assert sec_map["Section 6.03"].heading == "Restricted Payments"
    assert sec_map["Section 1.01"].heading == "Defined Terms"


def test_section_text_includes_body():
    result = parse_base(MINI_CREDIT_AGREEMENT)
    sec_map = {s.section_ref: s for s in result.sections}
    assert "$500,000,000" in sec_map["Section 6.03"].text
    assert "4.00x" in sec_map["Section 6.03"].text


def test_section_locator_offsets():
    result = parse_base(MINI_CREDIT_AGREEMENT)
    for sec in result.sections:
        loc = sec.locator
        assert loc.start_char < loc.end_char
        assert loc.doc_id == "base"
        extracted = MINI_CREDIT_AGREEMENT[loc.start_char : loc.end_char].strip()
        assert sec.section_ref.split()[-1] in extracted


def test_extracts_definitions():
    result = parse_base(MINI_CREDIT_AGREEMENT)
    terms = [d.term for d in result.definitions]
    assert "Consolidated EBITDA" in terms
    assert "Consolidated Leverage Ratio" in terms
    assert "Applicable Rate" in terms


def test_definition_text_captured():
    result = parse_base(MINI_CREDIT_AGREEMENT)
    defs_map = {d.term: d for d in result.definitions}
    assert "depreciation" in defs_map["Consolidated EBITDA"].text
    assert "2.50%" in defs_map["Applicable Rate"].text


def test_definition_locator_offsets():
    result = parse_base(MINI_CREDIT_AGREEMENT)
    for d in result.definitions:
        loc = d.locator
        assert loc.start_char < loc.end_char
        assert loc.doc_id == "base"
