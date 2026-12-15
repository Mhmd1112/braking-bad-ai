"""Stage 1B explicit source registration script.

Loads the Stage 1 catalog manifest, registers the manually approved 7-file
Stage 1B external-research allowlist into a new SourceCatalog JSON manifest,
and never modifies source files or overwrites earlier manifests.
"""

from __future__ import annotations

import argparse
import sys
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
)
from engineering.tools.register_stage1_sources import (
    AllowlistedSourceSpec,
    DEFAULT_MANIFEST_RELATIVE_PATH as STAGE1_MANIFEST_RELATIVE_PATH,
    RegistrationResult,
    RegistrationRow,
    format_summary_table,
    read_pdf_page_count,
    validate_allowlist_files,
)

DEFAULT_STAGE1B_MANIFEST_RELATIVE_PATH = Path("project_manifests") / "source_catalog_stage1b.json"
DEFAULT_REVIEWER = "stage1b_registration_script"

STAGE1B_ALLOWLIST: tuple[AllowlistedSourceSpec, ...] = (
    AllowlistedSourceSpec(
        source_id="stage1b-research-3-summary",
        relative_path="project_sources/Math Model/Researches/Elevator_Paper_Main_Points_Summary research 3.pdf",
        title="Elevator Paper Main Points Summary (Research 3)",
        source_class=SourceClass.EXTERNAL_RESEARCH_SUMMARY,
        scope=DesignScope.NAMED_EXTERNAL_RESEARCH,
        extraction_status=ExtractionStatus.NOT_ATTEMPTED,
        text_review_status=ReviewStatus.PENDING,
        metadata_review_status=ReviewStatus.PENDING,
        processing_note=(
            "Stage 1B explicit registration; external research summary (literature-reported context only). "
            "Metadata and hash only; no text extracted."
        ),
        expected_pdf_pages=4,
    ),
    AllowlistedSourceSpec(
        source_id="stage1b-research-1",
        relative_path="project_sources/Math Model/Researches/research 1 math model.pdf",
        title="External Research Paper 1 (Math Model Reference)",
        source_class=SourceClass.EXTERNAL_RESEARCH_PAPER,
        scope=DesignScope.NAMED_EXTERNAL_RESEARCH,
        extraction_status=ExtractionStatus.NOT_ATTEMPTED,
        text_review_status=ReviewStatus.PENDING,
        metadata_review_status=ReviewStatus.PENDING,
        processing_note=(
            "Stage 1B explicit registration; external research paper (literature-reported context only). "
            "Metadata and hash only; no text extracted."
        ),
        expected_pdf_pages=19,
    ),
    AllowlistedSourceSpec(
        source_id="stage1b-research-2",
        relative_path="project_sources/Math Model/Researches/research 2 math model.pdf",
        title="External Research Paper 2 (Math Model Reference)",
        source_class=SourceClass.EXTERNAL_RESEARCH_PAPER,
        scope=DesignScope.NAMED_EXTERNAL_RESEARCH,
        extraction_status=ExtractionStatus.NOT_ATTEMPTED,
        text_review_status=ReviewStatus.PENDING,
        metadata_review_status=ReviewStatus.PENDING,
        processing_note=(
            "Stage 1B explicit registration; external research paper (literature-reported context only). "
            "Metadata and hash only; no text extracted."
        ),
        expected_pdf_pages=9,
    ),
    AllowlistedSourceSpec(
        source_id="stage1b-research-5",
        relative_path="project_sources/Math Model/Researches/research 5 math model.pdf",
        title="External Research Paper 5 (Math Model Reference)",
        source_class=SourceClass.EXTERNAL_RESEARCH_PAPER,
        scope=DesignScope.NAMED_EXTERNAL_RESEARCH,
        extraction_status=ExtractionStatus.NOT_ATTEMPTED,
        text_review_status=ReviewStatus.PENDING,
        metadata_review_status=ReviewStatus.PENDING,
        processing_note=(
            "Stage 1B explicit registration; external research paper (literature-reported context only). "
            "Metadata and hash only; no text extracted."
        ),
        expected_pdf_pages=9,
    ),
    AllowlistedSourceSpec(
        source_id="stage1b-research-6",
        relative_path="project_sources/Math Model/Researches/research 6 math model.pdf",
        title="External Research Paper 6 (Math Model Reference)",
        source_class=SourceClass.EXTERNAL_RESEARCH_PAPER,
        scope=DesignScope.NAMED_EXTERNAL_RESEARCH,
        extraction_status=ExtractionStatus.NOT_ATTEMPTED,
        text_review_status=ReviewStatus.PENDING,
        metadata_review_status=ReviewStatus.PENDING,
        processing_note=(
            "Stage 1B explicit registration; external research paper (literature-reported context only). "
            "Metadata and hash only; no text extracted."
        ),
        expected_pdf_pages=12,
    ),
    AllowlistedSourceSpec(
        source_id="stage1b-research-7",
        relative_path="project_sources/Math Model/Researches/research 7 math model.pdf",
        title="External Research Paper 7 (Math Model Reference)",
        source_class=SourceClass.EXTERNAL_RESEARCH_PAPER,
        scope=DesignScope.NAMED_EXTERNAL_RESEARCH,
        extraction_status=ExtractionStatus.NOT_ATTEMPTED,
        text_review_status=ReviewStatus.PENDING,
        metadata_review_status=ReviewStatus.PENDING,
        processing_note=(
            "Stage 1B explicit registration; external research paper (literature-reported context only). "
            "Metadata and hash only; no text extracted."
        ),
        expected_pdf_pages=14,
    ),
    AllowlistedSourceSpec(
        source_id="stage1b-references",
        relative_path="project_sources/References/References.pdf",
        title="Project References List",
        source_class=SourceClass.EXTERNAL_RESEARCH_SUMMARY,
        scope=DesignScope.NAMED_EXTERNAL_RESEARCH,
        extraction_status=ExtractionStatus.NOT_ATTEMPTED,
        text_review_status=ReviewStatus.PENDING,
        metadata_review_status=ReviewStatus.PENDING,
        processing_note=(
            "Stage 1B explicit registration; bibliography/reference list mapped conservatively to "
            "SourceClass.EXTERNAL_RESEARCH_SUMMARY and DesignScope.NAMED_EXTERNAL_RESEARCH. "
            "Metadata and hash only; no text extracted."
        ),
        expected_pdf_pages=3,
    ),
)


def register_stage1b_sources(
    *,
    project_root: str | Path,
    base_manifest_path: str | Path | None = None,
    output_manifest_path: str | Path | None = None,
    allowlist: Sequence[AllowlistedSourceSpec] = STAGE1B_ALLOWLIST,
    reviewer: str = DEFAULT_REVIEWER,
) -> RegistrationResult:
    """Load Stage 1 manifest, register the 7 Stage 1B files, and save a new manifest."""
    root = Path(project_root).resolve(strict=True)
    source_manifest = (
        Path(base_manifest_path)
        if base_manifest_path is not None
        else root / STAGE1_MANIFEST_RELATIVE_PATH
    )
    if not source_manifest.is_absolute():
        source_manifest = root / source_manifest
    source_manifest = source_manifest.resolve(strict=False)
    if not source_manifest.is_file():
        raise FileNotFoundError(f"Base Stage 1 manifest is missing: {source_manifest}")

    destination = (
        Path(output_manifest_path)
        if output_manifest_path is not None
        else root / DEFAULT_STAGE1B_MANIFEST_RELATIVE_PATH
    )
    if not destination.is_absolute():
        destination = root / destination
    destination = destination.resolve(strict=False)

    if destination.exists():
        raise FileExistsError(
            f"Refusing to overwrite existing Stage 1B manifest: {destination}"
        )

    validated = validate_allowlist_files(root, allowlist)
    catalog = SourceCatalog.load_json(source_manifest)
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
        description="Register the explicit Stage 1B external-research allowlist into a new SourceCatalog JSON manifest."
    )
    parser.add_argument(
        "--project-root",
        type=Path,
        default=Path(__file__).resolve().parents[2],
        help="Repository root containing project_sources/ and project_manifests/.",
    )
    parser.add_argument(
        "--base-manifest",
        type=Path,
        default=None,
        help="Existing Stage 1 catalog JSON path (defaults to project_manifests/source_catalog_stage1.json).",
    )
    parser.add_argument(
        "--manifest",
        type=Path,
        default=None,
        help="Destination JSON path (defaults to project_manifests/source_catalog_stage1b.json).",
    )
    args = parser.parse_args(argv)

    try:
        result = register_stage1b_sources(
            project_root=args.project_root,
            base_manifest_path=args.base_manifest,
            output_manifest_path=args.manifest,
        )
    except (FileExistsError, FileNotFoundError, ValueError) as exc:
        print(f"ABORTED: {exc}", file=sys.stderr)
        return 1

    print(f"Saved Stage 1B catalog manifest to: {result.manifest_path}")
    print(f"Total sources in manifest: {len(result.catalog.sources)}")
    print()
    print(result.summary_table)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
