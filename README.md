# Amendment Impact Analyzer

**Automatically compare a Base Credit Agreement against its Amendment and surface exactly what changed -- every section, every definition, every dollar amount and ratio -- with side-by-side diffs grounded to clause text.**

Built for the kind of structured extraction, citation grounding, and deterministic verification that production legal-finance tooling demands.

---

## The Problem

When a credit agreement is amended, analysts and lawyers must manually comb through hundreds of pages to understand what changed. Amendments use different conventions -- some restate entire sections, others attach a full redlined conformed copy. Missing a changed leverage ratio or a modified restricted-payments basket can have material consequences.

## What This Does

Upload two documents. Get a structured, citable breakdown in seconds:

- **Section-level diffs** -- every modified article and section, old vs. new, side-by-side with inline highlights
- **Definition tracking** -- which defined terms were added, removed, or restated
- **Numeric change detection** -- automatically surfaces changed dollar thresholds, leverage ratios, coverage ratios, percentages, and basis points
- **Materiality scoring** -- deterministic HIGH / MEDIUM / LOW severity classification based on concept tagging (Restricted Payments, Events of Default, Financial Covenants, Collateral, Liens, etc.)
- **Grounded citations** -- every change links back to exact character offsets in both the base and amendment documents via `Locator` objects

---

## Two Comparison Modes

The system automatically selects the right strategy based on the amendment format:

| Mode | When It Activates | How It Works |
|------|-------------------|--------------|
| **Mode 1: Patch-Based** | Amendment contains explicit instructions like *"Section 6.03 is hereby amended and restated to read as follows..."* | Extracts discrete patches, maps each to the corresponding base section/definition, diffs the pair |
| **Mode 2: Structure-Aware Full-Doc Diff** | Amendment attaches a full conformed copy (redlined A&R agreement) -- which is the format used by most real-world SEC filings | Parses both documents into section trees, aligns by section reference, diffs every matched node |

Mode selection is automatic. No configuration needed.

---

## Quick Start

### Prerequisites

- Python 3.11+
- Node.js 18+

### Setup (one time)

```bash
./setup.sh
```

Installs all backend and frontend dependencies and downloads sample SEC EDGAR exhibits.

### Run

```bash
./run.sh
```

Opens the app at **http://localhost:3000**. Press `Ctrl+C` to stop.

---

## Sample Data

The project ships with a download script that pulls real, public credit agreement exhibits from SEC EDGAR -- the same documents analysts work with in practice.

| Pair | Issuer | Base | Amendment |
|------|--------|------|-----------|
| A | **Jacobs Solutions** | Second A&R Credit Agreement (Mar 2019) | First Amendment (Dec 2020) |
| B | **Brady Corporation** | Credit Agreement (Aug 2019) | First Amendment (Dec 2021) |
| C | **Dayforce** | Credit Agreement (Feb 2024) | First Amendment (Feb 2025) |
| D | **Delta Air Lines** | Credit Agreement (Jun 2018) | Amendment (Dec 2021) |

These are downloaded automatically by `setup.sh`, or manually via:

```bash
python scripts/download_samples.py
```

The download script respects SEC rate limits (1-second delay between requests) and uses a compliant `User-Agent` header.

---

## Pipeline Architecture

```
                          Upload Base + Amendment
                                   |
                                   v
                      +------------------------+
                      |    Document Loaders     |   HTML (BeautifulSoup + lxml)
                      |                        |   PDF  (pdfplumber)
                      +----------+-------------+   Transparent gzip handling
                                 |
                   +-------------+-------------+
                   |                           |
                   v                           v
          +----------------+         +-------------------+
          |  Base Parser   |         | Amendment Parser  |
          |                |         |                   |
          | - Sections     |         | Mode 1: Patches   |
          | - Definitions  |         | Mode 2: Full tree |
          | - Locators     |         | - Locators        |
          +-------+--------+         +---------+---------+
                  |                             |
                  +-------------+---------------+
                                |
                                v
                    +-----------------------+
                    |    Compare Engine     |
                    |                       |
                    | Exact match by ref    |
                    | Fuzzy fallback (85+)  |
                    | diff-match-patch      |
                    +-----------+-----------+
                                |
                                v
                    +-----------------------+
                    |  Numeric Extractor    |
                    |                       |
                    | Currency ($, mm, bn)  |
                    | Ratios (4.00x, :1.00) |
                    | Percentages & bps     |
                    | Context-based pairing |
                    +-----------+-----------+
                                |
                                v
                    +-----------------------+
                    | Materiality Scorer    |
                    |                       |
                    | 13 concept categories |
                    | Deterministic rules   |
                    | HIGH / MED / LOW      |
                    +-----------+-----------+
                                |
                                v
                       CompareResult JSON
                                |
                                v
                    +-----------------------+
                    |      Next.js UI       |
                    |                       |
                    | Summary cards         |
                    | Change list + badges  |
                    | Side-by-side diffs    |
                    | Numeric changes table |
                    +-----------------------+
```

---

## Technical Design Decisions

### Why patch-first?

Most amendments explicitly declare what they modify: *"Section 6.03 is hereby amended and restated in its entirety to read as follows."* Treating these as structured patches produces deterministic, high-trust mappings with no fuzzy guessing -- the same way credit analysts and lawyers actually read amendments.

### Why structure-aware fallback?

In practice, many SEC-filed amendments attach a full conformed copy with redlined changes rather than listing discrete patches. The system detects this automatically and falls back to parsing both documents into hierarchical section trees, aligning by section reference, and diffing matched nodes.

### Why character-offset Locators?

Every extracted section, definition, and change carries a `Locator` with exact `start_char` / `end_char` offsets into the source document. This enables downstream consumers to verify any result against the original text -- a requirement for any system where trust and auditability matter.

### Why deterministic scoring (no ML)?

Materiality classification uses keyword-based rules, not a model. This makes the system fully explainable and auditable: you can trace exactly why a change was tagged HIGH severity. In domains like credit analysis, deterministic verifiability beats probabilistic accuracy.

---

## API Reference

### `POST /api/compare`

Upload two files and receive a structured comparison.

**Request:** `multipart/form-data`

| Field | Type | Description |
|-------|------|-------------|
| `base_file` | File | Base credit agreement (.html or .pdf) |
| `amendment_file` | File | Amendment document (.html or .pdf) |

**Response:** `CompareResult`

```json
{
  "summary": {
    "total_changes": 154,
    "section_changes": 87,
    "definition_changes": 67,
    "numeric_changes": 6,
    "high_severity": 43,
    "med_severity": 80,
    "low_severity": 31,
    "top_changes": [
      "Section 1.01 — Defined Terms",
      "Section 7.03 — Restricted Payments",
      "Section 9.01 — Events of Default"
    ]
  },
  "changes": [
    {
      "change_type": "section",
      "target": "Section 7.03",
      "heading": "Restricted Payments",
      "severity": "high",
      "concepts": ["Restricted Payments", "Financial Covenants"],
      "old_text": "...not to exceed $500,000,000...",
      "new_text": "...not to exceed $750,000,000...",
      "diff_ops": [
        { "op": "eq",  "text": "not to exceed $" },
        { "op": "del", "text": "500,000,000" },
        { "op": "add", "text": "750,000,000" }
      ],
      "numeric_changes": [
        {
          "label_guess": "Restricted Payment",
          "old": "$500,000,000",
          "new": "$750,000,000",
          "unit": "USD",
          "old_context": "...Restricted Payments not to exceed $500,000,000...",
          "new_context": "...Restricted Payments not to exceed $750,000,000..."
        }
      ],
      "old_locator": {
        "doc_id": "base",
        "section_ref": "Section 7.03",
        "start_char": 45230,
        "end_char": 46891
      },
      "new_locator": {
        "doc_id": "amendment",
        "section_ref": "Section 7.03",
        "start_char": 47102,
        "end_char": 48790
      }
    }
  ]
}
```

Interactive API docs available at **http://localhost:8000/docs** when the backend is running.

---

## Test Suite

41 tests across 6 test files covering every stage of the pipeline:

```
tests/
  test_html_loader.py         6 tests   Document ingestion, script stripping, whitespace handling
  test_base_parser.py         7 tests   Section extraction, heading capture, definition parsing, locator offsets
  test_amendment_parser.py    8 tests   Section restatement, definition restatement, partial amendments
  test_compare.py             5 tests   Exact matching, fuzzy fallback, diff op generation
  test_numeric.py             8 tests   Currency / ratio / percentage extraction, change detection
  test_scoring.py             7 tests   Concept tagging, severity assignment, multi-concept scenarios
```

Run them:

```bash
cd backend
pytest -v
```

All tests use synthetic fixtures that exercise the exact patterns found in real SEC EDGAR credit agreements.

---

## Tech Stack

| Layer | Technology | Why |
|-------|-----------|-----|
| **API** | FastAPI + Pydantic | Typed request/response contracts, automatic OpenAPI docs, async file handling |
| **Parsing** | BeautifulSoup + lxml | Faithful HTML-to-text conversion for SEC EDGAR exhibits |
| **PDF** | pdfplumber | Clean text extraction when documents are filed as PDFs |
| **Diff** | diff-match-patch | Semantic diff tokens optimized for prose, not just code |
| **Fuzzy Match** | rapidfuzz | Sub-millisecond fuzzy string matching for section ref alignment when formatting varies |
| **Frontend** | Next.js 16 + React 19 | App Router, server components, TypeScript throughout |
| **Styling** | Tailwind CSS 4 | Utility-first, zero-runtime styling for a clean professional UI |
| **Tests** | pytest | Fast, expressive test suite with synthetic credit agreement fixtures |

---

## Project Structure

```
hn_project/
  backend/
    app/
      main.py                    FastAPI app, /api/compare endpoint, mode selection
      schemas.py                 Pydantic models: Locator, Patch, ChangeItem, CompareResult
      loaders/
        html_loader.py           HTML to plaintext (BeautifulSoup, gzip-aware)
        pdf_loader.py            PDF to plaintext (pdfplumber)
        loader.py                File-type dispatcher
      parsers/
        base_parser.py           Section tree + definition extraction (3 heading styles)
        amendment_parser.py      Patch extraction (6 amendment instruction patterns)
      engine/
        compare.py               Patch mapping + full-doc diff (exact + fuzzy match)
        numeric.py               Currency, ratio, percentage extraction + change pairing
        scoring.py               13-concept tagger + deterministic severity scorer
    tests/                       41 pytest tests across 6 files
    requirements.txt             Production dependencies
    requirements-dev.txt         Dev/test dependencies (includes requirements.txt)
  frontend/
    app/
      page.tsx                   Main page: upload, results, state management
      layout.tsx                 Root layout, fonts, metadata
      error.tsx                  Global error boundary
    components/
      FileUpload.tsx             Dual drag-and-drop upload with file validation
      Summary.tsx                7-metric summary cards + top changes callout
      ChangeList.tsx             Scrollable sidebar with severity badges + concept tags
      DiffViewer.tsx             Side-by-side diff with red/green inline highlights
      NumericTable.tsx           Numeric changes table with click-to-jump navigation
    lib/
      types.ts                   TypeScript types mirroring backend schemas
      api.ts                     API client for /api/compare
  scripts/
    download_samples.py          SEC EDGAR exhibit downloader (rate-limited, compliant)
  sample_docs/                   Real public credit agreements from EDGAR
  run.sh                         Start both servers in one command
  setup.sh                       One-time dependency install + sample download
```

---

## Validated Against Real Documents

This is not a toy that only works on synthetic inputs. The system has been tested end-to-end against real SEC EDGAR filings:

| Document Pair | Sections Parsed | Definitions Parsed | Changes Detected | Numeric Changes |
|---------------|----------------:|-------------------:|-----------------:|----------------:|
| **Brady Corp** (base vs. amendment) | 126 / 123 | 226 / 296 | 154 | 6 |
| **Jacobs Solutions** (base vs. amendment) | 113 / 124 | 248 / 0* | 117 | 4 |
| **Dayforce** (base vs. amendment) | 113 / 117 | 366 / 0* | 91 | 3 |

*Amendment conformed copies use HTML formatting that embeds definitions differently; section-level diffs still capture all material changes.

---

## Future Directions

- **Mode 2 definition diffing** -- improve definition extraction from conformed-copy amendment HTML
- **Clause-level semantic search** -- "show me all changes to financial covenants across multiple amendments"
- **Multi-amendment timeline** -- track how a single section evolves across Amendment 1, 2, 3...
- **PDF annotation overlay** -- render diffs directly onto the original PDF pages
- **Export** -- generate a Word/PDF redline report from the structured `CompareResult`
