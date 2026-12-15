"""Stage 3C explicit manufacturer-catalogue registration script for Altivar 71.

Loads the Stage 3B catalog manifest, registers the Schneider Electric
Altivar 71 and Altivar 71 Plus Catalogue (April 2014) into a new
SourceCatalog JSON manifest, and never modifies source files or overwrites
earlier manifests.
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
    RegistrationResult,
    RegistrationRow,
    format_summary_table,
    read_pdf_page_count,
    validate_allowlist_files,
)
from engineering.tools.register_stage3b_catalogue import (
    DEFAULT_STAGE3B_MANIFEST_RELATIVE_PATH,
)

DEFAULT_STAGE3C_MANIFEST_RELATIVE_PATH = Path("project_manifests") / "source_catalog_stage3c.json"
DEFAULT_REVIEWER = "stage3c_registration_script"

STAGE3C_DRIVE_SPEC = AllowlistedSourceSpec(
    source_id="stage3c-schneider-altivar71-catalogue-2014-04",
    relative_path="project_sources/Manufacturer Data/Altivar71_catalogue_2014_04.pdf",
    title="Schneider Electric Altivar 71 and Altivar 71 Plus Catalogue (April 2014)",
    source_class=SourceClass.MANUFACTURER_DATASHEET,
    scope=DesignScope.UNKNOWN,
    extraction_status=ExtractionStatus.NOT_ATTEMPTED,
    text_review_status=ReviewStatus.PENDING,
    metadata_review_status=ReviewStatus.PENDING,
    processing_note=(
        "Stage 3C explicit registration; general manufacturer drive catalogue (revision: April 2014). "
        "DesignScope has no manufacturer_datasheet member so DesignScope.UNKNOWN is used conservatively "
        "with SourceClass.MANUFACTURER_DATASHEET. Metadata and hash only; not promoted to Datasheet Verified."
    ),
    expected_pdf_pages=130,
)


def register_stage3c_drive(
    *,
    project_root: str | Path,
    base_manifest_path: str | Path | None = None,
    output_manifest_path: str | Path | None = None,
    spec: AllowlistedSourceSpec = STAGE3C_DRIVE_SPEC,
    reviewer: str = DEFAULT_REVIEWER,
) -> RegistrationResult:
    """Load Stage 3B manifest, register the Altivar 71 catalogue, and save a new manifest."""
    root = Path(project_root).resolve(strict=True)
    source_manifest = (
        Path(base_manifest_path)
        if base_manifest_path is not None
        else root / DEFAULT_STAGE3B_MANIFEST_RELATIVE_PATH
    )
    if not source_manifest.is_absolute():
        source_manifest = root / source_manifest
    source_manifest = source_manifest.resolve(strict=False)
    if not source_manifest.is_file():
        raise FileNotFoundError(f"Base Stage 3B manifest is missing: {source_manifest}")

    destination = (
        Path(output_manifest_path)
        if output_manifest_path is not None
        else root / DEFAULT_STAGE3C_MANIFEST_RELATIVE_PATH
    )
    if not destination.is_absolute():
        destination = root / destination
    destination = destination.resolve(strict=False)

    if destination.exists():
        raise FileExistsError(
            f"Refusing to overwrite existing Stage 3C manifest: {destination}"
        )

    validated = validate_allowlist_files(root, (spec,))
    catalog = SourceCatalog.load_json(source_manifest)
    rows: list[RegistrationRow] = []

    for item_spec, file_path, _size_bytes in validated:
        entry = catalog.register_file(
            source_id=item_spec.source_id,
            project_root=root,
            relative_path=item_spec.relative_path,
            source_class=item_spec.source_class,
            scope=item_spec.scope,
            title=item_spec.title,
            author_or_publisher="Schneider Electric",
            revision="April 2014",
            manufacturer="Schneider Electric",
            metadata_review_status=item_spec.metadata_review_status,
        )
        version = entry.versions[-1]
        page_count, page_note = read_pdf_page_count(file_path)

        if page_count is not None:
            page_summary = f"PDF structure page count: {page_count} ({page_note})."
        else:
            page_summary = f"PDF structure page count: unavailable ({page_note})."

        reason = f"{item_spec.processing_note} {page_summary}"
        review = catalog.record_processing_review(
            entry.source_id,
            version.content_version_id,
            extraction_status=item_spec.extraction_status,
            text_review_status=item_spec.text_review_status,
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
        description="Register the Stage 3C Schneider Altivar 71 Catalogue (April 2014) into a new SourceCatalog JSON manifest."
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
        help="Existing Stage 3B catalog JSON path (defaults to project_manifests/source_catalog_stage3b.json).",
    )
    parser.add_argument(
        "--manifest",
        type=Path,
        default=None,
        help="Destination JSON path (defaults to project_manifests/source_catalog_stage3c.json).",
    )
    args = parser.parse_args(argv)

    try:
        result = register_stage3c_drive(
            project_root=args.project_root,
            base_manifest_path=args.base_manifest,
            output_manifest_path=args.manifest,
        )
    except (FileExistsError, FileNotFoundError, ValueError) as exc:
        print(f"ABORTED: {exc}", file=sys.stderr)
        return 1

    print(f"Saved Stage 3C catalog manifest to: {result.manifest_path}")
    print(f"Total sources in manifest: {len(result.catalog.sources)}")
    print()
    print(result.summary_table)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
