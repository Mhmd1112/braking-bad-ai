"""Read-only, in-memory catalog for project source files and evidence locations."""

from __future__ import annotations

import hashlib
import json
import os
import re
import tempfile
from dataclasses import dataclass, replace
from datetime import datetime, timezone
from enum import Enum
from pathlib import Path
from types import MappingProxyType
from typing import Mapping


CATALOG_FORMAT = "elevator_ai_source_catalog"
CATALOG_FORMAT_VERSION = 1


class SourceClass(str, Enum):
    PRIMARY_PROJECT_DOCUMENT = "primary_project_document"
    EXTERNAL_RESEARCH_PAPER = "external_research_paper"
    EXTERNAL_RESEARCH_SUMMARY = "external_research_summary"
    GENERATED_EXTRACTION = "generated_extraction"
    GENERATED_REVIEW_ARTIFACT = "generated_review_artifact"
    GENERATED_ENGINEERING_REPORT = "generated_engineering_report"
    SOFTWARE = "software"
    TEST_FIXTURE = "test_fixture"
    HYPOTHETICAL_EXAMPLE = "hypothetical_example"
    MANUFACTURER_DATASHEET = "manufacturer_datasheet"
    UNKNOWN = "unknown"


class DesignScope(str, Enum):
    G180_T3_CASE_STUDY = "g180_t3_case_study"
    PHYSICAL_PROTOTYPE = "physical_prototype"
    GENERAL_METHODOLOGY = "general_methodology"
    NAMED_EXTERNAL_RESEARCH = "named_external_research"
    HYPOTHETICAL_EXAMPLE = "hypothetical_example"
    PROJECT_DOCUMENTATION = "project_documentation"
    SOFTWARE_OR_TEST = "software_or_test"
    UNKNOWN = "unknown"


class ExtractionStatus(str, Enum):
    NOT_ATTEMPTED = "not_attempted"
    NATIVE_TEXT = "native_text"
    OCR_NEEDED = "ocr_needed"
    MANUALLY_REVIEWED = "manually_reviewed"
    UNREADABLE = "unreadable"


class ReviewStatus(str, Enum):
    UNKNOWN = "unknown"
    PENDING = "pending"
    REVIEWED = "reviewed"
    REJECTED = "rejected"


class EvidenceClassification(str, Enum):
    MEASURED = "measured"
    ASSUMED = "assumed"
    CALCULATED_MODEL_OUTPUT = "calculated_model_output"
    LITERATURE_REPORTED = "literature_reported"
    UNKNOWN = "unknown"


class SourceRelationType(str, Enum):
    DUPLICATE_OF = "duplicate_of"
    DERIVED_FROM = "derived_from"
    SUPERSEDES = "supersedes"
    CONFLICTS_WITH = "conflicts_with"


@dataclass(frozen=True)
class SourceVersion:
    """Immutable content identity for one observed file version."""

    content_version_id: str
    sha256: str
    size_bytes: int

    def __post_init__(self) -> None:
        if not re.fullmatch(r"[0-9a-f]{64}", self.sha256):
            raise ValueError("sha256 must be a lowercase 64-character digest.")
        if self.content_version_id != f"sha256:{self.sha256}":
            raise ValueError("content_version_id must identify its SHA-256 digest.")
        if (
            isinstance(self.size_bytes, bool)
            or not isinstance(self.size_bytes, int)
            or self.size_bytes < 0
        ):
            raise ValueError("size_bytes must be a non-negative integer.")


@dataclass(frozen=True)
class MetadataFieldChange:
    field: str
    previous_value: str | None
    new_value: str

    def __post_init__(self) -> None:
        _required_text(self.field, "field")
        if self.previous_value is not None:
            _required_text(self.previous_value, "previous_value")
        _required_text(self.new_value, "new_value")


@dataclass(frozen=True)
class SourceMetadataRevision:
    reviewer: str
    reason: str
    recorded_at: str
    changes: tuple[MetadataFieldChange, ...]

    def __post_init__(self) -> None:
        _required_text(self.reviewer, "reviewer")
        _required_text(self.reason, "reason")
        _validate_timestamp(self.recorded_at, "recorded_at")
        if not isinstance(self.changes, tuple) or not self.changes:
            raise ValueError("A metadata revision requires at least one recorded change.")
        if any(not isinstance(change, MetadataFieldChange) for change in self.changes):
            raise ValueError("Metadata changes must be MetadataFieldChange records.")


@dataclass(frozen=True)
class ProcessingReview:
    content_version_id: str
    extraction_status: ExtractionStatus
    text_review_status: ReviewStatus
    reviewer: str
    reason: str
    recorded_at: str

    def __post_init__(self) -> None:
        _required_text(self.content_version_id, "content_version_id")
        if not isinstance(self.extraction_status, ExtractionStatus):
            raise ValueError("extraction_status must be an ExtractionStatus.")
        if not isinstance(self.text_review_status, ReviewStatus):
            raise ValueError("text_review_status must be a ReviewStatus.")
        _required_text(self.reviewer, "reviewer")
        _required_text(self.reason, "reason")
        _validate_timestamp(self.recorded_at, "recorded_at")
        if self.text_review_status is ReviewStatus.REVIEWED and self.extraction_status not in {
            ExtractionStatus.NATIVE_TEXT,
            ExtractionStatus.MANUALLY_REVIEWED,
        }:
            raise ValueError("OCR-needed or unreadable content cannot be reviewed source text.")
        if (
            self.extraction_status is ExtractionStatus.MANUALLY_REVIEWED
            and self.text_review_status is not ReviewStatus.REVIEWED
        ):
            raise ValueError("Manually reviewed text must have reviewed status.")


@dataclass(frozen=True)
class SourceEntry:
    source_id: str
    project_relative_path: str
    file_format: str
    source_class: SourceClass
    scope: DesignScope
    design_id: str | None = None
    title: str | None = None
    author_or_publisher: str | None = None
    revision: str | None = None
    document_date: str | None = None
    language: str | None = None
    manufacturer: str | None = None
    model: str | None = None
    metadata_review_status: ReviewStatus = ReviewStatus.UNKNOWN
    versions: tuple[SourceVersion, ...] = ()
    metadata_history: tuple[SourceMetadataRevision, ...] = ()
    processing_history: tuple[ProcessingReview, ...] = ()

    def __post_init__(self) -> None:
        _required_text(self.source_id, "source_id")
        _required_text(self.project_relative_path, "project_relative_path")
        _required_text(self.file_format, "file_format")
        if not isinstance(self.source_class, SourceClass):
            raise ValueError("source_class must be a SourceClass.")
        if not isinstance(self.scope, DesignScope):
            raise ValueError("scope must be a DesignScope.")
        if not isinstance(self.metadata_review_status, ReviewStatus):
            raise ValueError("metadata_review_status must be a ReviewStatus.")
        for name in (
            "design_id", "title", "author_or_publisher", "revision",
            "document_date", "language", "manufacturer", "model",
        ):
            value = getattr(self, name)
            if value is not None:
                _required_text(value, name)
        if not isinstance(self.versions, tuple) or any(
            not isinstance(version, SourceVersion) for version in self.versions
        ):
            raise ValueError("versions must be a tuple of SourceVersion records.")
        version_ids = [version.content_version_id for version in self.versions]
        if len(version_ids) != len(set(version_ids)):
            raise ValueError("A source entry cannot repeat a content version.")
        if not isinstance(self.metadata_history, tuple) or any(
            not isinstance(revision, SourceMetadataRevision)
            for revision in self.metadata_history
        ):
            raise ValueError("metadata_history must contain SourceMetadataRevision records.")
        if not isinstance(self.processing_history, tuple) or any(
            not isinstance(review, ProcessingReview)
            for review in self.processing_history
        ):
            raise ValueError("processing_history must contain ProcessingReview records.")
        if any(review.content_version_id not in version_ids for review in self.processing_history):
            raise ValueError("Processing history must refer to a registered content version.")


@dataclass(frozen=True)
class EvidenceLocator:
    pdf_page_index: int | None = None
    printed_page: str | None = None
    section: str | None = None
    table: str | None = None
    figure: str | None = None
    sheet: str | None = None
    cell_range: str | None = None
    json_path: str | None = None
    record_id: str | None = None

    def __post_init__(self) -> None:
        if self.pdf_page_index is not None and (
            isinstance(self.pdf_page_index, bool)
            or not isinstance(self.pdf_page_index, int)
            or self.pdf_page_index < 1
        ):
            raise ValueError("pdf_page_index must be a positive integer.")
        locator_fields = (
            "printed_page", "section", "table", "figure", "sheet",
            "cell_range", "json_path", "record_id",
        )
        for name in locator_fields:
            value = getattr(self, name)
            if value is not None:
                _required_text(value, name)
        if self.pdf_page_index is None and all(
            getattr(self, name) is None for name in locator_fields
        ):
            raise ValueError("At least one evidence locator is required.")


@dataclass(frozen=True)
class SourceEvidence:
    evidence_id: str
    source_id: str
    content_version_id: str
    locator: EvidenceLocator
    classification: EvidenceClassification = EvidenceClassification.UNKNOWN
    review_status: ReviewStatus = ReviewStatus.PENDING

    def __post_init__(self) -> None:
        for name in ("evidence_id", "source_id", "content_version_id"):
            _required_text(getattr(self, name), name)
        if not isinstance(self.locator, EvidenceLocator):
            raise ValueError("locator must be an EvidenceLocator.")
        if not isinstance(self.classification, EvidenceClassification):
            raise ValueError("classification must be an EvidenceClassification.")
        if not isinstance(self.review_status, ReviewStatus):
            raise ValueError("review_status must be a ReviewStatus.")


@dataclass(frozen=True)
class SourceRelationship:
    source_id: str
    relation: SourceRelationType
    target_source_id: str

    def __post_init__(self) -> None:
        _required_text(self.source_id, "source_id")
        _required_text(self.target_source_id, "target_source_id")
        if self.source_id == self.target_source_id:
            raise ValueError("A source cannot have a relationship with itself.")
        if not isinstance(self.relation, SourceRelationType):
            raise ValueError("relation must be a SourceRelationType.")


class SourceCatalog:
    """Explicit metadata catalog. Registration reads bytes; persistence is opt-in."""

    def __init__(self) -> None:
        self._sources: dict[str, SourceEntry] = {}
        self._evidence: dict[str, SourceEvidence] = {}
        self._relationships: list[SourceRelationship] = []

    @property
    def sources(self) -> Mapping[str, SourceEntry]:
        return MappingProxyType(dict(self._sources))

    @property
    def evidence(self) -> Mapping[str, SourceEvidence]:
        return MappingProxyType(dict(self._evidence))

    @property
    def relationships(self) -> tuple[SourceRelationship, ...]:
        return tuple(self._relationships)

    def register_file(
        self,
        *,
        source_id: str,
        project_root: str | Path,
        relative_path: str | Path,
        source_class: SourceClass,
        scope: DesignScope,
        design_id: str | None = None,
        title: str | None = None,
        author_or_publisher: str | None = None,
        revision: str | None = None,
        document_date: str | None = None,
        language: str | None = None,
        manufacturer: str | None = None,
        model: str | None = None,
        metadata_review_status: ReviewStatus | None = None,
    ) -> SourceEntry:
        """Register a file explicitly; use audited methods to rename or enrich its metadata."""
        _required_text(source_id, "source_id")
        if not isinstance(source_class, SourceClass) or not isinstance(scope, DesignScope):
            raise ValueError("source_class and scope must be explicit catalog enums.")
        if metadata_review_status is not None and not isinstance(
            metadata_review_status, ReviewStatus
        ):
            raise ValueError("metadata_review_status must be a ReviewStatus or None.")

        existing = self._sources.get(source_id)
        if existing is not None:
            if existing.source_class is not source_class or existing.scope is not scope:
                raise ValueError(
                    "Source class and scope are immutable; register a distinct source_id."
                )
            if existing.design_id != design_id:
                raise ValueError(
                    "design_id is immutable; register a distinct source_id."
                )

        _, file_path, canonical_relative = _resolve_project_file(project_root, relative_path)
        file_format = file_path.suffix.lower() or "no_extension"
        sha256, size_bytes = _file_digest(file_path)
        version = SourceVersion(f"sha256:{sha256}", sha256, size_bytes)

        if existing is None:
            entry = SourceEntry(
                source_id=source_id,
                project_relative_path=canonical_relative,
                file_format=file_format,
                source_class=source_class,
                scope=scope,
                design_id=design_id,
                title=title,
                author_or_publisher=author_or_publisher,
                revision=revision,
                document_date=document_date,
                language=language,
                manufacturer=manufacturer,
                model=model,
                metadata_review_status=metadata_review_status or ReviewStatus.UNKNOWN,
                versions=(version,),
            )
        else:
            if canonical_relative != existing.project_relative_path:
                raise ValueError(
                    "Path changes require rename_source() with an audit reason and reviewer."
                )
            provided_metadata = {
                "title": title,
                "author_or_publisher": author_or_publisher,
                "revision": revision,
                "document_date": document_date,
                "language": language,
                "manufacturer": manufacturer,
                "model": model,
            }
            metadata_mismatch = any(
                value is not None and getattr(existing, field) != value
                for field, value in provided_metadata.items()
            )
            status_mismatch = (
                metadata_review_status is not None
                and existing.metadata_review_status is not metadata_review_status
            )
            if metadata_mismatch or status_mismatch:
                raise ValueError(
                    "Metadata changes require enrich_metadata() with an audit reason and reviewer."
                )
            if file_format != existing.file_format:
                raise ValueError("Format changes require rename_source() with an audit reason and reviewer.")
            if any(old.sha256 == sha256 for old in existing.versions):
                old = next(old for old in existing.versions if old.sha256 == sha256)
                if old.size_bytes != size_bytes:
                    raise ValueError("A SHA-256 collision with differing file sizes was detected.")
                return existing
            entry = replace(existing, versions=existing.versions + (version,))
        self._sources[source_id] = entry
        return entry

    def rename_source(
        self,
        source_id: str,
        *,
        project_root: str | Path,
        new_relative_path: str | Path,
        reviewer: str,
        reason: str,
    ) -> SourceEntry:
        """Explicitly update a source path, retaining its identity and recording the change."""
        source = self._get_source(source_id)
        _required_text(reviewer, "reviewer")
        _required_text(reason, "reason")
        _, file_path, new_path = _resolve_project_file(project_root, new_relative_path)
        new_format = file_path.suffix.lower() or "no_extension"
        sha256, size_bytes = _file_digest(file_path)
        changes: list[MetadataFieldChange] = []
        if new_path != source.project_relative_path:
            changes.append(MetadataFieldChange(
                "project_relative_path", source.project_relative_path, new_path,
            ))
        if new_format != source.file_format:
            changes.append(MetadataFieldChange("file_format", source.file_format, new_format))
        if not changes:
            return source

        versions = source.versions
        if not any(version.sha256 == sha256 for version in versions):
            versions += (SourceVersion(f"sha256:{sha256}", sha256, size_bytes),)
        elif next(v for v in versions if v.sha256 == sha256).size_bytes != size_bytes:
            raise ValueError("A SHA-256 collision with differing file sizes was detected.")
        revision = _metadata_revision(reviewer, reason, tuple(changes))
        updated = replace(
            source,
            project_relative_path=new_path,
            file_format=new_format,
            versions=versions,
            metadata_history=source.metadata_history + (revision,),
        )
        self._sources[source_id] = updated
        return updated

    def enrich_metadata(
        self,
        source_id: str,
        *,
        metadata: Mapping[str, str],
        reviewer: str,
        reason: str,
        metadata_review_status: ReviewStatus | None = None,
    ) -> SourceEntry:
        """Fill unknown descriptive fields and record every accepted metadata change."""
        source = self._get_source(source_id)
        _required_text(reviewer, "reviewer")
        _required_text(reason, "reason")
        if not isinstance(metadata, Mapping):
            raise ValueError("metadata must be a mapping of field names to non-empty text.")
        allowed_fields = {
            "title", "author_or_publisher", "revision", "document_date",
            "language", "manufacturer", "model",
        }
        changes: list[MetadataFieldChange] = []
        updates: dict[str, str] = {}
        for field, value in metadata.items():
            if field not in allowed_fields:
                raise ValueError(f"Metadata field is not enrichable: {field}")
            _required_text(value, field)
            previous = getattr(source, field)
            if previous is None:
                updates[field] = value
                changes.append(MetadataFieldChange(field, None, value))
            elif previous != value:
                raise ValueError(
                    f"{field} already has a value; destructive metadata replacement is unsupported."
                )

        if metadata_review_status is not None:
            if not isinstance(metadata_review_status, ReviewStatus):
                raise ValueError("metadata_review_status must be a ReviewStatus.")
            if metadata_review_status is not source.metadata_review_status:
                changes.append(MetadataFieldChange(
                    "metadata_review_status",
                    source.metadata_review_status.value,
                    metadata_review_status.value,
                ))
        if not changes:
            return source

        revision = _metadata_revision(reviewer, reason, tuple(changes))
        updated = replace(
            source,
            **updates,
            metadata_review_status=(
                metadata_review_status
                if metadata_review_status is not None
                else source.metadata_review_status
            ),
            metadata_history=source.metadata_history + (revision,),
        )
        self._sources[source_id] = updated
        return updated

    def record_processing_review(
        self,
        source_id: str,
        content_version_id: str,
        *,
        extraction_status: ExtractionStatus,
        text_review_status: ReviewStatus,
        reviewer: str,
        reason: str,
    ) -> ProcessingReview | None:
        """Append an audited status transition without changing content-version identity."""
        source = self._get_source(source_id)
        if content_version_id not in {
            version.content_version_id for version in source.versions
        }:
            raise ValueError("Processing review must refer to a registered content version.")
        _required_text(reviewer, "reviewer")
        _required_text(reason, "reason")
        current = next(
            (
                review for review in reversed(source.processing_history)
                if review.content_version_id == content_version_id
            ),
            None,
        )
        if current is not None and (
            current.extraction_status is extraction_status
            and current.text_review_status is text_review_status
        ):
            return current
        if current is None and (
            extraction_status is ExtractionStatus.NOT_ATTEMPTED
            and text_review_status is ReviewStatus.UNKNOWN
        ):
            return None

        review = ProcessingReview(
            content_version_id,
            extraction_status,
            text_review_status,
            reviewer,
            reason,
            _now_iso(),
        )
        updated = replace(
            source,
            processing_history=source.processing_history + (review,),
        )
        self._sources[source_id] = updated
        return review

    def add_evidence(self, evidence: SourceEvidence) -> None:
        if not isinstance(evidence, SourceEvidence):
            raise ValueError("evidence must be a SourceEvidence record.")
        if evidence.evidence_id in self._evidence:
            raise ValueError(f"Duplicate evidence_id: {evidence.evidence_id}")
        source = self._sources.get(evidence.source_id)
        if source is None:
            raise ValueError(f"Unknown source_id: {evidence.source_id}")
        if evidence.content_version_id not in {
            version.content_version_id for version in source.versions
        }:
            raise ValueError("Evidence must refer to a registered content version.")
        if evidence.review_status is ReviewStatus.REVIEWED:
            processing = _latest_processing_review(source, evidence.content_version_id)
            if (
                processing is None
                or processing.extraction_status not in {
                    ExtractionStatus.NATIVE_TEXT,
                    ExtractionStatus.MANUALLY_REVIEWED,
                }
                or processing.text_review_status is not ReviewStatus.REVIEWED
            ):
                raise ValueError("Evidence text cannot be marked reviewed before source text review.")
        self._evidence[evidence.evidence_id] = evidence

    def add_relationship(self, relationship: SourceRelationship) -> None:
        if not isinstance(relationship, SourceRelationship):
            raise ValueError("relationship must be a SourceRelationship record.")
        if relationship.source_id not in self._sources:
            raise ValueError(f"Unknown source_id: {relationship.source_id}")
        if relationship.target_source_id not in self._sources:
            raise ValueError(f"Unknown target_source_id: {relationship.target_source_id}")
        if relationship not in self._relationships:
            self._relationships.append(relationship)

    def save_json(self, path: str | Path, *, project_root: str | Path) -> None:
        """Atomically save catalog metadata without overwriting a registered source file.

        Relative catalog paths are resolved from ``project_root``. The root is required
        so the destination can be checked against every registered source path.
        """
        root = Path(project_root).resolve(strict=True)
        if not root.is_dir():
            raise ValueError("project_root must identify a directory.")

        destination = Path(path)
        if not destination.is_absolute():
            destination = root / destination
        destination = destination.resolve(strict=False)
        for source in self._sources.values():
            source_path = (root / Path(source.project_relative_path)).resolve(strict=False)
            if destination == source_path:
                raise ValueError("Catalog JSON must not overwrite a registered source file.")
        if destination.exists() and destination.is_dir():
            raise ValueError("Catalog JSON path must identify a file, not a directory.")

        destination.parent.mkdir(parents=True, exist_ok=True)
        payload = _catalog_to_data(self)
        temporary_path: Path | None = None
        try:
            with tempfile.NamedTemporaryFile(
                mode="w",
                encoding="utf-8",
                newline="\n",
                prefix=f".{destination.name}.",
                suffix=".tmp",
                dir=destination.parent,
                delete=False,
            ) as temporary_file:
                temporary_path = Path(temporary_file.name)
                json.dump(payload, temporary_file, ensure_ascii=False, indent=2, sort_keys=True)
                temporary_file.write("\n")
                temporary_file.flush()
                os.fsync(temporary_file.fileno())
            os.replace(temporary_path, destination)
            temporary_path = None
        finally:
            if temporary_path is not None:
                temporary_path.unlink(missing_ok=True)

    @classmethod
    def load_json(cls, path: str | Path) -> SourceCatalog:
        """Load and validate a catalog JSON file without reading its source documents."""
        with Path(path).open("r", encoding="utf-8") as catalog_file:
            payload = json.load(catalog_file, object_pairs_hook=_unique_json_object)
        return _catalog_from_data(payload, catalog_type=cls)

    def _get_source(self, source_id: str) -> SourceEntry:
        _required_text(source_id, "source_id")
        try:
            return self._sources[source_id]
        except KeyError as exc:
            raise ValueError(f"Unknown source_id: {source_id}") from exc


def _catalog_to_data(catalog: SourceCatalog) -> dict[str, object]:
    sources: list[dict[str, object]] = []
    for source in sorted(catalog.sources.values(), key=lambda item: item.source_id):
        sources.append({
            "source_id": source.source_id,
            "project_relative_path": source.project_relative_path,
            "file_format": source.file_format,
            "source_class": source.source_class.value,
            "scope": source.scope.value,
            "design_id": source.design_id,
            "title": source.title,
            "author_or_publisher": source.author_or_publisher,
            "revision": source.revision,
            "document_date": source.document_date,
            "language": source.language,
            "manufacturer": source.manufacturer,
            "model": source.model,
            "metadata_review_status": source.metadata_review_status.value,
            "versions": [
                {
                    "content_version_id": version.content_version_id,
                    "sha256": version.sha256,
                    "size_bytes": version.size_bytes,
                }
                for version in source.versions
            ],
            "metadata_history": [
                {
                    "reviewer": revision.reviewer,
                    "reason": revision.reason,
                    "recorded_at": revision.recorded_at,
                    "changes": [
                        {
                            "field": change.field,
                            "previous_value": change.previous_value,
                            "new_value": change.new_value,
                        }
                        for change in revision.changes
                    ],
                }
                for revision in source.metadata_history
            ],
            "processing_history": [
                {
                    "content_version_id": review.content_version_id,
                    "extraction_status": review.extraction_status.value,
                    "text_review_status": review.text_review_status.value,
                    "reviewer": review.reviewer,
                    "reason": review.reason,
                    "recorded_at": review.recorded_at,
                }
                for review in source.processing_history
            ],
        })

    evidence = [
        {
            "evidence_id": item.evidence_id,
            "source_id": item.source_id,
            "content_version_id": item.content_version_id,
            "locator": {
                "pdf_page_index": item.locator.pdf_page_index,
                "printed_page": item.locator.printed_page,
                "section": item.locator.section,
                "table": item.locator.table,
                "figure": item.locator.figure,
                "sheet": item.locator.sheet,
                "cell_range": item.locator.cell_range,
                "json_path": item.locator.json_path,
                "record_id": item.locator.record_id,
            },
            "classification": item.classification.value,
            "review_status": item.review_status.value,
        }
        for item in sorted(catalog.evidence.values(), key=lambda item: item.evidence_id)
    ]
    relationships = [
        {
            "source_id": item.source_id,
            "relation": item.relation.value,
            "target_source_id": item.target_source_id,
        }
        for item in catalog.relationships
    ]
    return {
        "catalog_format": CATALOG_FORMAT,
        "catalog_format_version": CATALOG_FORMAT_VERSION,
        "sources": sources,
        "evidence": evidence,
        "relationships": relationships,
    }


def _catalog_from_data(
    payload: object,
    *,
    catalog_type: type[SourceCatalog],
) -> SourceCatalog:
    root = _expect_object(
        payload,
        {
            "catalog_format",
            "catalog_format_version",
            "sources",
            "evidence",
            "relationships",
        },
        "catalog",
    )
    if root["catalog_format"] != CATALOG_FORMAT:
        raise ValueError("Unsupported catalog format.")
    version = root["catalog_format_version"]
    if (
        isinstance(version, bool)
        or not isinstance(version, int)
        or version != CATALOG_FORMAT_VERSION
    ):
        raise ValueError(f"Unsupported catalog format version: {version!r}")

    catalog = catalog_type()
    source_fields = {
        "source_id",
        "project_relative_path",
        "file_format",
        "source_class",
        "scope",
        "design_id",
        "title",
        "author_or_publisher",
        "revision",
        "document_date",
        "language",
        "manufacturer",
        "model",
        "metadata_review_status",
        "versions",
        "metadata_history",
        "processing_history",
    }
    for raw_source in _expect_list(root["sources"], "sources"):
        source_data = _expect_object(raw_source, source_fields, "source")
        source_id = source_data["source_id"]
        if not isinstance(source_id, str):
            raise ValueError("source_id must be text.")
        if source_id in catalog._sources:
            raise ValueError(f"Duplicate source_id in catalog JSON: {source_id}")

        versions: list[SourceVersion] = []
        for raw_version in _expect_list(source_data["versions"], "versions"):
            version_data = _expect_object(
                raw_version,
                {"content_version_id", "sha256", "size_bytes"},
                "content version",
            )
            versions.append(SourceVersion(**version_data))

        metadata_history: list[SourceMetadataRevision] = []
        for raw_revision in _expect_list(source_data["metadata_history"], "metadata_history"):
            revision_data = _expect_object(
                raw_revision,
                {"reviewer", "reason", "recorded_at", "changes"},
                "metadata revision",
            )
            changes: list[MetadataFieldChange] = []
            for raw_change in _expect_list(revision_data["changes"], "changes"):
                change_data = _expect_object(
                    raw_change,
                    {"field", "previous_value", "new_value"},
                    "metadata change",
                )
                changes.append(MetadataFieldChange(**change_data))
            metadata_history.append(SourceMetadataRevision(
                reviewer=revision_data["reviewer"],
                reason=revision_data["reason"],
                recorded_at=revision_data["recorded_at"],
                changes=tuple(changes),
            ))

        processing_history: list[ProcessingReview] = []
        for raw_review in _expect_list(
            source_data["processing_history"], "processing_history"
        ):
            review_data = _expect_object(
                raw_review,
                {
                    "content_version_id",
                    "extraction_status",
                    "text_review_status",
                    "reviewer",
                    "reason",
                    "recorded_at",
                },
                "processing review",
            )
            processing_history.append(ProcessingReview(
                content_version_id=review_data["content_version_id"],
                extraction_status=_parse_enum(
                    ExtractionStatus, review_data["extraction_status"], "extraction_status"
                ),
                text_review_status=_parse_enum(
                    ReviewStatus, review_data["text_review_status"], "text_review_status"
                ),
                reviewer=review_data["reviewer"],
                reason=review_data["reason"],
                recorded_at=review_data["recorded_at"],
            ))

        source = SourceEntry(
            source_id=source_data["source_id"],
            project_relative_path=source_data["project_relative_path"],
            file_format=source_data["file_format"],
            source_class=_parse_enum(
                SourceClass, source_data["source_class"], "source_class"
            ),
            scope=_parse_enum(DesignScope, source_data["scope"], "scope"),
            design_id=source_data["design_id"],
            title=source_data["title"],
            author_or_publisher=source_data["author_or_publisher"],
            revision=source_data["revision"],
            document_date=source_data["document_date"],
            language=source_data["language"],
            manufacturer=source_data["manufacturer"],
            model=source_data["model"],
            metadata_review_status=_parse_enum(
                ReviewStatus,
                source_data["metadata_review_status"],
                "metadata_review_status",
            ),
            versions=tuple(versions),
            metadata_history=tuple(metadata_history),
            processing_history=tuple(processing_history),
        )
        catalog._sources[source.source_id] = source

    evidence_fields = {
        "evidence_id",
        "source_id",
        "content_version_id",
        "locator",
        "classification",
        "review_status",
    }
    locator_fields = {
        "pdf_page_index",
        "printed_page",
        "section",
        "table",
        "figure",
        "sheet",
        "cell_range",
        "json_path",
        "record_id",
    }
    for raw_evidence in _expect_list(root["evidence"], "evidence"):
        evidence_data = _expect_object(raw_evidence, evidence_fields, "evidence")
        locator_data = _expect_object(
            evidence_data["locator"], locator_fields, "evidence locator"
        )
        item = SourceEvidence(
            evidence_id=evidence_data["evidence_id"],
            source_id=evidence_data["source_id"],
            content_version_id=evidence_data["content_version_id"],
            locator=EvidenceLocator(**locator_data),
            classification=_parse_enum(
                EvidenceClassification,
                evidence_data["classification"],
                "classification",
            ),
            review_status=_parse_enum(
                ReviewStatus, evidence_data["review_status"], "review_status"
            ),
        )
        if item.evidence_id in catalog._evidence:
            raise ValueError(f"Duplicate evidence_id in catalog JSON: {item.evidence_id}")
        source = catalog._sources.get(item.source_id)
        if source is None:
            raise ValueError(f"Evidence references unknown source_id: {item.source_id}")
        if item.content_version_id not in {
            content.content_version_id for content in source.versions
        }:
            raise ValueError("Evidence references an unknown content version.")
        catalog._evidence[item.evidence_id] = item

    relationship_fields = {"source_id", "relation", "target_source_id"}
    for raw_relationship in _expect_list(root["relationships"], "relationships"):
        relationship_data = _expect_object(
            raw_relationship, relationship_fields, "source relationship"
        )
        relationship = SourceRelationship(
            source_id=relationship_data["source_id"],
            relation=_parse_enum(
                SourceRelationType, relationship_data["relation"], "relation"
            ),
            target_source_id=relationship_data["target_source_id"],
        )
        if relationship in catalog._relationships:
            raise ValueError("Duplicate source relationship in catalog JSON.")
        catalog.add_relationship(relationship)
    return catalog


def _expect_object(
    value: object,
    expected_fields: set[str],
    name: str,
) -> dict[str, object]:
    if not isinstance(value, dict):
        raise ValueError(f"{name} must be a JSON object.")
    actual_fields = set(value)
    if actual_fields != expected_fields:
        missing = sorted(expected_fields - actual_fields)
        extra = sorted(actual_fields - expected_fields)
        raise ValueError(f"{name} fields do not match schema (missing={missing}, extra={extra}).")
    return value


def _expect_list(value: object, name: str) -> list[object]:
    if not isinstance(value, list):
        raise ValueError(f"{name} must be a JSON array.")
    return value


def _parse_enum(enum_type: type[Enum], value: object, name: str) -> Enum:
    if not isinstance(value, str):
        raise ValueError(f"{name} must be text.")
    try:
        return enum_type(value)
    except ValueError as exc:
        raise ValueError(f"Unsupported {name}: {value!r}") from exc


def _unique_json_object(pairs: list[tuple[str, object]]) -> dict[str, object]:
    result: dict[str, object] = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"Duplicate JSON object key: {key}")
        result[key] = value
    return result


def _required_text(value: str, name: str) -> None:
    if not isinstance(value, str) or not value.strip() or value != value.strip():
        raise ValueError(f"{name} must be non-empty text without surrounding whitespace.")


def _validate_timestamp(value: str, name: str) -> None:
    _required_text(value, name)
    try:
        datetime.fromisoformat(value)
    except ValueError as exc:
        raise ValueError(f"{name} must be ISO 8601 date/time text.") from exc


def _now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def _metadata_revision(
    reviewer: str,
    reason: str,
    changes: tuple[MetadataFieldChange, ...],
) -> SourceMetadataRevision:
    return SourceMetadataRevision(reviewer, reason, _now_iso(), changes)


def _resolve_project_file(
    project_root: str | Path,
    relative_path: str | Path,
) -> tuple[Path, Path, str]:
    relative = Path(relative_path)
    if relative.is_absolute() or ".." in relative.parts:
        raise ValueError("relative_path must stay within project_root.")
    root = Path(project_root).resolve(strict=True)
    file_path = (root / relative).resolve(strict=True)
    try:
        canonical_relative = file_path.relative_to(root).as_posix()
    except ValueError as exc:
        raise ValueError("relative_path resolves outside project_root.") from exc
    if not file_path.is_file():
        raise ValueError("relative_path must identify a regular file.")
    return root, file_path, canonical_relative


def _file_digest(file_path: Path) -> tuple[str, int]:
    digest = hashlib.sha256()
    size_bytes = 0
    with file_path.open("rb") as source_file:
        while True:
            chunk = source_file.read(1024 * 1024)
            if not chunk:
                break
            digest.update(chunk)
            size_bytes += len(chunk)
    return digest.hexdigest(), size_bytes


def _latest_processing_review(
    source: SourceEntry,
    content_version_id: str,
) -> ProcessingReview | None:
    return next(
        (
            review for review in reversed(source.processing_history)
            if review.content_version_id == content_version_id
        ),
        None,
    )
