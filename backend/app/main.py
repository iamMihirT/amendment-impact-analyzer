"""FastAPI application for the Amendment Impact Analyzer."""

import logging

from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware

from app.loaders.loader import load_document
from app.parsers.base_parser import parse_base
from app.parsers.amendment_parser import parse_amendment
from app.engine.compare import compare, compare_full_docs
from app.engine.numeric import enrich_numeric_changes
from app.engine.scoring import score_and_tag
from app.schemas import ChangeItem, CompareResult, DocId, PatchType, Severity, Summary

logger = logging.getLogger(__name__)

MAX_UPLOAD_BYTES = 50 * 1024 * 1024  # 50 MB

ALLOWED_ORIGINS = [
    "http://localhost:3000",
    "http://127.0.0.1:3000",
]

app = FastAPI(
    title="Amendment Impact Analyzer",
    description="Compare a base credit agreement against its amendment and surface structured changes.",
    version="0.1.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)


@app.get("/health")
async def health_check():
    """Liveness probe for monitoring and orchestration."""
    return {"status": "ok"}


@app.post(
    "/api/compare",
    response_model=CompareResult,
    summary="Compare base and amendment documents",
    tags=["comparison"],
)
async def compare_documents(
    base_file: UploadFile = File(...),
    amendment_file: UploadFile = File(...),
):
    """Upload a base credit agreement and an amendment to receive a structured diff."""
    base_bytes = await base_file.read()
    amendment_bytes = await amendment_file.read()

    if len(base_bytes) > MAX_UPLOAD_BYTES or len(amendment_bytes) > MAX_UPLOAD_BYTES:
        raise HTTPException(
            status_code=413,
            detail=f"File size exceeds the {MAX_UPLOAD_BYTES // (1024 * 1024)} MB limit.",
        )

    if not base_bytes or not amendment_bytes:
        raise HTTPException(status_code=400, detail="Both files must be non-empty.")

    try:
        base_doc = load_document(base_bytes, base_file.filename or "base.html", DocId.BASE)
        amendment_doc = load_document(
            amendment_bytes, amendment_file.filename or "amendment.html", DocId.AMENDMENT
        )

        base_result = parse_base(base_doc.raw_text, DocId.BASE)

        patches = parse_amendment(amendment_doc.raw_text)

        if patches:
            changes = compare(base_result, patches)
        else:
            amended_result = parse_base(amendment_doc.raw_text, DocId.AMENDMENT)
            changes = compare_full_docs(base_result, amended_result)

        changes = enrich_numeric_changes(changes)
        changes = score_and_tag(changes)
    except HTTPException:
        raise
    except Exception:
        logger.exception("Error processing documents")
        raise HTTPException(
            status_code=422,
            detail="Failed to parse the uploaded documents. Ensure they are valid HTML or PDF credit agreement files.",
        )

    summary = _build_summary(changes)
    return CompareResult(summary=summary, changes=changes)


def _build_summary(changes: list[ChangeItem]) -> Summary:
    """Aggregate change items into a high-level summary."""
    section_changes = sum(1 for c in changes if c.change_type == PatchType.SECTION)
    definition_changes = sum(
        1 for c in changes if c.change_type == PatchType.DEFINITION
    )
    numeric_count = sum(len(c.numeric_changes) for c in changes)
    high = sum(1 for c in changes if c.severity == Severity.HIGH)
    med = sum(1 for c in changes if c.severity == Severity.MEDIUM)
    low = sum(1 for c in changes if c.severity == Severity.LOW)

    top = [
        f"{c.target} — {c.heading or c.change_type.value}"
        for c in changes
        if c.severity == Severity.HIGH
    ][:5]

    return Summary(
        total_changes=len(changes),
        section_changes=section_changes,
        definition_changes=definition_changes,
        numeric_changes=numeric_count,
        high_severity=high,
        med_severity=med,
        low_severity=low,
        top_changes=top,
    )
