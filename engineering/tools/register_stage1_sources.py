"""Stage 1 explicit source registration script.

Registers the manually approved 5-file Stage 1 allowlist into a metadata-only
SourceCatalog JSON manifest without modifying source files, extracting text,
running OCR, or promoting any engineering values.
"""

from __future__ import annotations

import argparse
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Sequence

if __package__ in {None, ""}:
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from engineering.source_catalog import (
    DesignScope,
    ExtractionStatus,
    ReviewStatus,
    SourceCatalog,
    SourceClass,
    SourceRelationType,
    SourceRelationship,
)

try:
    import pypdf
except ImportError:  # pragma: no cover - optional dependency
    pypdf = None


DEFAULT_MANIFEST_RELATIVE_PATH = Path("project_manifests") / "source_catalog_stage1.json"
DEFAULT_REVIEWER = "stage1_registration_script"


@dataclass(frozen=True)
class AllowlistedSourceSpec:
    """Explicit registration specification for one Stage 1 allowlisted file."""

    source_id: str
    relative_path: str
    title: str
    source_class: SourceClass
    scope: DesignScope
    extraction_status: ExtractionStatus
    text_review_status: ReviewStatus
    metadata_review_status: ReviewStatus
    processing_note: str
    expected_pdf_pages: int | None = None
    is_scanned_quarantined: bool = False


STAGE1_ALLOWLIST: tuple[AllowlistedSourceSpec, ...] = (
    AllowlistedSourceSpec(
        source_id="stage1-final-report",
        relative_path="project_sources/Full Report/final report.pdf",
        title="Full Report — Alberto Sassi G-180 T3 / Altivar 71 Case Study",
        source_class=SourceClass.PRIMARY_PROJECT_DOCUMENT,
        scope=DesignScope.G180_T3_CASE_STUDY,
        extraction_status=ExtractionStatus.NOT_ATTEMPTED,
        text_review_status=ReviewStatus.PENDING,
        metadata_review_status=ReviewStatus.PENDING,
        processing_note=(
            "Stage 1 explicit registration; G-180 T3 case-study report (45% balance factor "
            "case-study input). Metadata and hash only; no text extracted."
        ),
        expected_pdf_pages=44,
    ),
    AllowlistedSourceSpec(
        source_id="stage1-methodology",
        relative_path="project_sources/Math Model/Braking_Bad_Methodology & Problem Formulation.pdf",
        title="Braking Bad — Methodology & Problem Formulation",
        source_class=SourceClass.PRIMARY_PROJECT_DOCUMENT,
        scope=DesignScope.GENERAL_METHODOLOGY,
        extraction_status=ExtractionStatus.NOT_ATTEMPTED,
        text_review_status=ReviewStatus.PENDING,
        metadata_review_status=ReviewStatus.PENDING,
        processing_note=(
            "Stage 1 explicit registration; general methodology (50% counterweight convention "
            "kept separate from G-180 T3 45% input). Metadata and hash only; no text extracted."
        ),
        expected_pdf_pages=13,
    ),
    AllowlistedSourceSpec(
        source_id="stage1-problem-definition",
        relative_path="project_sources/Problem Definition/Braking Bad_Problem Definition.pdf",
        title="Braking Bad — Problem Definition",
        source_class=SourceClass.PRIMARY_PROJECT_DOCUMENT,
        scope=DesignScope.PROJECT_DOCUMENTATION,
        extraction_status=ExtractionStatus.NOT_ATTEMPTED,
        text_review_status=ReviewStatus.PENDING,
        metadata_review_status=ReviewStatus.PENDING,
        processing_note=(
            "Stage 1 explicit registration; project context mapped to DesignScope.PROJECT_DOCUMENTATION. "
            "Metadata and hash only; no text extracted."
        ),
        expected_pdf_pages=3,
    ),
    AllowlistedSourceSpec(
        source_id="stage1-literature-review",
        relative_path="project_sources/Literature Review/Braking_Bad_literature_review.pdf",
        title="Braking Bad — Literature Review",
        source_class=SourceClass.EXTERNAL_RESEARCH_SUMMARY,
        scope=DesignScope.NAMED_EXTERNAL_RESEARCH,
        extraction_status=ExtractionStatus.NOT_ATTEMPTED,
        text_review_status=ReviewStatus.PENDING,
        metadata_review_status=ReviewStatus.PENDING,
        processing_note=(
            "Stage 1 explicit registration; literature-reported external research context only. "
            "Metadata and hash only; no text extracted."
        ),
        expected_pdf_pages=6,
    ),
    AllowlistedSourceSpec(
        source_id="stage1-experimental-results",
        relative_path="project_sources/analysis/Braking_Bad_Experimental_Work_and_Results.pdf",
        title="Braking Bad — Experimental Work and Results (Scanned / Quarantined)",
        source_class=SourceClass.PRIMARY_PROJECT_DOCUMENT,
        scope=DesignScope.UNKNOWN,
        extraction_status=ExtractionStatus.OCR_NEEDED,
        text_review_status=ReviewStatus.PENDING,
        metadata_review_status=ReviewStatus.PENDING,
        processing_note=(
            "Stage 1 explicit registration; scanned PDF quarantined (OCR_NEEDED / PENDING). "
            "Values must NOT be treated as evidence until visually reviewed."
        ),
        expected_pdf_pages=None,
        is_scanned_quarantined=True,
    ),
)


@dataclass(frozen=True)
class RegistrationRow:
    """Summary row for one registered Stage 1 source."""

    source_id: str
    relative_path: str
    size_bytes: int
    sha256: str
    scope: str
    extraction_status: str
    review_status: str
    pdf_pages: int | None
    page_count_note: str


@dataclass(frozen=True)
class RegistrationResult:
    """Outcome of running Stage 1 source registration."""

    catalog: SourceCatalog
    manifest_path: Path
    rows: tuple[RegistrationRow, ...]
    summary_table: str


def read_pdf_page_count(file_path: Path) -> tuple[int | None, str]:
    """Read PDF page count from file structure only (no text extraction, no OCR)."""
    if pypdf is None:
        return None, "pypdf not installed; page count skipped"
    try:
        with file_path.open("rb") as handle:
            header = handle.read(5)
            if header != b"%PDF-":
                return None, "not a PDF header; page count skipped"
            handle.seek(0)
            reader = pypdf.PdfReader(handle)
            return len(reader.pages), "read from PDF structure via pypdf"
    except Exception as exc:  # pragma: no cover - depends on external file bytes
        return None, f"PDF structure page count unavailable ({type(exc).__name__})"


def validate_allowlist_files(
    project_root: Path,
    allowlist: Sequence[AllowlistedSourceSpec] = STAGE1_ALLOWLIST,
) -> list[tuple[AllowlistedSourceSpec, Path, int]]:
    """Verify every allowlisted file exists, is a regular file, and is non-empty."""
    root = project_root.resolve(strict=True)
    if not root.is_dir():
        raise ValueError(f"project_root is not a directory: {project_root}")

    resolved_items: list[tuple[AllowlistedSourceSpec, Path, int]] = []
    for spec in allowlist:
        candidate = (root / Path(spec.relative_path)).resolve(strict=False)
        try:
            candidate.relative_to(root)
        except ValueError as exc:
            raise ValueError(
                f"Allowlisted path escapes project_root: {spec.relative_path}"
            ) from exc
        if not candidate.exists():
            raise FileNotFoundError(
                f"Allowlisted source file is missing: {spec.relative_path}"
            )
        if not candidate.is_file():
            raise ValueError(
                f"Allowlisted source path is not a regular file: {spec.relative_path}"
            )
        size_bytes = candidate.stat().st_size
        if size_bytes <= 0:
            raise ValueError(
                f"Allowlisted source file is empty (0 bytes): {spec.relative_path}"
            )
        resolved_items.append((spec, candidate, size_bytes))
    return resolved_items


def format_summary_table(rows: Sequence[RegistrationRow]) -> str:
    """Format a plain-text summary table for registered Stage 1 sources."""
    headers = (
        "file",
        "size",
        "pages",
        "sha256",
        "scope",
        "extraction_status",
        "review_status",
    )
    table_rows = [
        (
            row.relative_path,
            str(row.size_bytes),
            str(row.pdf_pages) if row.pdf_pages is not None else "n/a",
            row.sha256,
            row.scope,
            row.extraction_status,
            row.review_status,
        )
        for row in rows
    ]
    widths = [
        max(len(headers[i]), *(len(r[i]) for r in table_rows)) if table_rows else len(headers[i])
        for i in range(len(headers))
    ]

    def _fmt(cols: Sequence[str]) -> str:
        return " | ".join(col.ljust(widths[i]) for i, col in enumerate(cols))

    separator = "-+-".join("-" * w for w in widths)
    lines = [_fmt(headers), separator, *(_fmt(r) for r in table_rows)]
    return "\n".join(lines)


def register_stage1_sources(
    *,
    project_root: str | Path,
    manifest_path: str | Path | None = None,
    allowlist: Sequence[AllowlistedSourceSpec] = STAGE1_ALLOWLIST,
    reviewer: str = DEFAULT_REVIEWER,
) -> RegistrationResult:
    """Register the explicit Stage 1 allowlist and write a new catalog JSON manifest."""
    root = Path(project_root).resolve(strict=True)
    destination = (
        Path(manifest_path)
        if manifest_path is not None
        else root / DEFAULT_MANIFEST_RELATIVE_PATH
    )
    if not destination.is_absolute():
        destination = root / destination
    destination = destination.resolve(strict=False)

    if destination.exists():
        raise FileExistsError(
            f"Refusing to overwrite existing Stage 1 manifest: {destination}"
        )

    validated = validate_allowlist_files(root, allowlist)
    catalog = SourceCatalog()
    rows: list[RegistrationRow] = []

    for spec, file_path, _size_bytes in validated:
        entry = catalog.register_file(
            source_id=spec.source_id,
            project_root=root,
            relative_path=spec.relative_path,
            source_class=spec.source_class,
            scope=spec.scope,
            title=spec.title,
            metadata_review_status=spec.metadata_review_status,
        )
        version = entry.versions[-1]
        page_count, page_note = read_pdf_page_count(file_path)

        if page_count is not None:
            page_summary = f"PDF structure page count: {page_count} ({page_note})."
            if (
                spec.expected_pdf_pages is not None
                and page_count != spec.expected_pdf_pages
            ):
                page_summary += (
                    f" Note: differs from previously observed {spec.expected_pdf_pages} pages."
                )
        else:
            page_summary = f"PDF structure page count: unavailable ({page_note})."

        reason = f"{spec.processing_note} {page_summary}"
        review = catalog.record_processing_review(
            entry.source_id,
            version.content_version_id,
            extraction_status=spec.extraction_status,
            text_review_status=spec.text_review_status,
            reviewer=reviewer,
            reason=reason,
        )
        assert review is not None

        rows.append(
            RegistrationRow(
                source_id=entry.source_id,
                relative_path=entry.project_relative_path,
                size_bytes=version.size_bytes,
                sha256=version.sha256,
                scope=entry.scope.value,
                extraction_status=review.extraction_status.value,
                review_status=review.text_review_status.value,
                pdf_pages=page_count,
                page_count_note=page_note,
            )
        )

    source_ids = set(catalog.sources)
    if {"stage1-final-report", "stage1-methodology"}.issubset(source_ids):
        catalog.add_relationship(
            SourceRelationship(
                "stage1-final-report",
                SourceRelationType.CONFLICTS_WITH,
                "stage1-methodology",
            )
        )

    catalog.save_json(destination, project_root=root)
    summary_table = format_summary_table(rows)
    return RegistrationResult(
        catalog=catalog,
        manifest_path=destination,
        rows=tuple(rows),
        summary_table=summary_table,
    )


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Register the explicit Stage 1 source allowlist into a new SourceCatalog JSON manifest."
    )
    parser.add_argument(
        "--project-root",
        type=Path,
        default=Path(__file__).resolve().parents[2],
        help="Repository root containing project_sources/ (defaults to repo root).",
    )
    parser.add_argument(
        "--manifest",
        type=Path,
        default=None,
        help="Destination JSON path (defaults to project_manifests/source_catalog_stage1.json).",
    )
    args = parser.parse_args(argv)

    try:
        result = register_stage1_sources(
            project_root=args.project_root,
            manifest_path=args.manifest,
        )
    except (FileExistsError, FileNotFoundError, ValueError) as exc:
        print(f"ABORTED: {exc}", file=sys.stderr)
        return 1

    print(f"Saved Stage 1 catalog manifest to: {result.manifest_path}")
    print()
    print(result.summary_table)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
