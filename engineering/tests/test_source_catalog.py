import hashlib
import json
import tempfile
import unittest
from pathlib import Path

from engineering.source_catalog import (
    DesignScope,
    EvidenceClassification,
    EvidenceLocator,
    ExtractionStatus,
    ReviewStatus,
    SourceCatalog,
    SourceClass,
    SourceEvidence,
    SourceRelationType,
    SourceRelationship,
)


class SourceCatalogTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.root = Path(self.temp_dir.name)
        self.file_path = self.root / "case-study.pdf"
        self.file_path.write_bytes(b"report bytes")
        self.catalog = SourceCatalog()

    def tearDown(self):
        self.temp_dir.cleanup()

    def register(self, source_id="case-study", **overrides):
        options = {
            "source_id": source_id,
            "project_root": self.root,
            "relative_path": "case-study.pdf",
            "source_class": SourceClass.PRIMARY_PROJECT_DOCUMENT,
            "scope": DesignScope.G180_T3_CASE_STUDY,
            "title": "G-180 T3 analytical case study",
        }
        options.update(overrides)
        return self.catalog.register_file(**options)

    def test_case_study_and_physical_prototype_are_distinct_sources(self):
        case = self.register()
        (self.root / "prototype.pdf").write_bytes(b"report bytes")
        prototype = self.register(
            source_id="physical-prototype",
            scope=DesignScope.PHYSICAL_PROTOTYPE,
            relative_path="prototype.pdf",
            title=None,
        )

        self.assertEqual(case.scope, DesignScope.G180_T3_CASE_STUDY)
        self.assertEqual(prototype.scope, DesignScope.PHYSICAL_PROTOTYPE)
        self.assertEqual(case.versions[0].sha256, prototype.versions[0].sha256)
        self.assertNotEqual(case.source_id, prototype.source_id)
        with self.assertRaisesRegex(ValueError, "class and scope are immutable"):
            self.register(scope=DesignScope.PHYSICAL_PROTOTYPE)
        with self.assertRaisesRegex(ValueError, "class and scope are immutable"):
            self.register(source_class=SourceClass.EXTERNAL_RESEARCH_PAPER)

    def test_unknown_metadata_and_evidence_classification_stay_unknown(self):
        entry = self.register(title=None, language=None, metadata_review_status=ReviewStatus.UNKNOWN)
        version = entry.versions[0]
        evidence = SourceEvidence(
            "evidence-1",
            entry.source_id,
            version.content_version_id,
            EvidenceLocator(section="5.1.1"),
        )
        self.catalog.add_evidence(evidence)

        self.assertIsNone(entry.author_or_publisher)
        self.assertIsNone(entry.language)
        self.assertIsNone(entry.manufacturer)
        self.assertEqual(entry.metadata_review_status, ReviewStatus.UNKNOWN)
        self.assertEqual(self.catalog.evidence["evidence-1"].classification,
                         EvidenceClassification.UNKNOWN)

    def test_changed_bytes_append_a_new_content_version_without_changing_source_id(self):
        first = self.register()
        old_version = first.versions[0]
        old_review = self.catalog.record_processing_review(
            first.source_id,
            old_version.content_version_id,
            extraction_status=ExtractionStatus.NATIVE_TEXT,
            text_review_status=ReviewStatus.PENDING,
            reviewer="reviewer-a",
            reason="Initial native-text check",
        )
        self.file_path.write_bytes(b"updated report bytes")
        updated = self.register()

        self.assertEqual(updated.source_id, first.source_id)
        self.assertEqual(len(updated.versions), 2)
        self.assertEqual(updated.versions[0], old_version)
        self.assertEqual(updated.processing_history, (old_review,))
        self.assertNotEqual(updated.versions[1].content_version_id,
                            old_version.content_version_id)
        self.assertEqual(
            updated.versions[1].sha256,
            hashlib.sha256(b"updated report bytes").hexdigest(),
        )

    def test_unchanged_registration_is_idempotent(self):
        first = self.register()
        second = self.register()

        self.assertIs(second, first)
        self.assertEqual(len(second.versions), 1)
        self.assertEqual(second.metadata_history, ())
        self.assertEqual(second.processing_history, ())

    def test_rename_keeps_source_identity_and_prior_versions_and_evidence(self):
        first = self.register()
        original_version = first.versions[0]
        self.catalog.add_evidence(SourceEvidence(
            "evidence-before-rename",
            first.source_id,
            original_version.content_version_id,
            EvidenceLocator(pdf_page_index=2, printed_page="1"),
        ))

        self.file_path.write_bytes(b"revised report bytes")
        second = self.register()
        revised_version = second.versions[1]
        old_bytes = self.file_path.read_bytes()
        renamed_path = self.root / "renamed-case-study.pdf"
        self.file_path.rename(renamed_path)
        renamed = self.catalog.rename_source(
            first.source_id,
            project_root=self.root,
            new_relative_path="renamed-case-study.pdf",
            reviewer="reviewer-a",
            reason="Document was renamed without changing its identity",
        )

        self.assertEqual(renamed.source_id, first.source_id)
        self.assertEqual(renamed.project_relative_path, "renamed-case-study.pdf")
        self.assertEqual(renamed.versions, (original_version, revised_version))
        self.assertEqual(len(renamed.metadata_history), 1)
        self.assertEqual(self.catalog.evidence["evidence-before-rename"].source_id,
                         first.source_id)
        self.assertEqual(
            self.catalog.evidence["evidence-before-rename"].content_version_id,
            original_version.content_version_id,
        )
        self.assertEqual(renamed_path.read_bytes(), old_bytes)

    def test_metadata_enrichment_is_audited_and_does_not_replace_known_values(self):
        initial = self.register(
            title=None,
            language=None,
            metadata_review_status=ReviewStatus.UNKNOWN,
        )
        enriched = self.catalog.enrich_metadata(
            initial.source_id,
            metadata={"title": "Verified report title", "language": "English"},
            reviewer="reviewer-a",
            reason="Metadata checked against the document",
            metadata_review_status=ReviewStatus.REVIEWED,
        )

        self.assertEqual(enriched.source_id, initial.source_id)
        self.assertEqual(enriched.title, "Verified report title")
        self.assertEqual(enriched.language, "English")
        self.assertEqual(enriched.metadata_review_status, ReviewStatus.REVIEWED)
        self.assertEqual(len(enriched.metadata_history), 1)
        self.assertEqual(enriched.metadata_history[0].reviewer, "reviewer-a")
        self.assertEqual(len(enriched.versions), 1)

        unchanged_registration = self.catalog.register_file(
            source_id=initial.source_id,
            project_root=self.root,
            relative_path="case-study.pdf",
            source_class=SourceClass.PRIMARY_PROJECT_DOCUMENT,
            scope=DesignScope.G180_T3_CASE_STUDY,
        )
        self.assertIs(unchanged_registration, enriched)

        with self.assertRaisesRegex(ValueError, "destructive metadata replacement"):
            self.catalog.enrich_metadata(
                initial.source_id,
                metadata={"title": "Different title"},
                reviewer="reviewer-b",
                reason="Attempted overwrite",
            )
        with self.assertRaisesRegex(ValueError, "Metadata changes require enrich_metadata"):
            self.catalog.register_file(
                source_id=initial.source_id,
                project_root=self.root,
                relative_path="case-study.pdf",
                source_class=SourceClass.PRIMARY_PROJECT_DOCUMENT,
                scope=DesignScope.G180_T3_CASE_STUDY,
                title="Different title",
            )
        self.assertEqual(self.catalog.sources[initial.source_id].title, enriched.title)
        self.assertEqual(len(self.catalog.sources[initial.source_id].metadata_history), 1)

        idempotent = self.catalog.enrich_metadata(
            initial.source_id,
            metadata={"title": enriched.title, "language": enriched.language},
            reviewer="reviewer-a",
            reason="Repeated verified metadata",
            metadata_review_status=ReviewStatus.REVIEWED,
        )
        self.assertIs(idempotent, enriched)

    def test_unchanged_content_can_progress_through_processing_history(self):
        entry = self.register()
        version = entry.versions[0]
        first_review = self.catalog.record_processing_review(
            entry.source_id,
            version.content_version_id,
            extraction_status=ExtractionStatus.OCR_NEEDED,
            text_review_status=ReviewStatus.PENDING,
            reviewer="reviewer-a",
            reason="Native text unavailable",
        )
        second_review = self.catalog.record_processing_review(
            entry.source_id,
            version.content_version_id,
            extraction_status=ExtractionStatus.MANUALLY_REVIEWED,
            text_review_status=ReviewStatus.REVIEWED,
            reviewer="reviewer-b",
            reason="Pages manually checked",
        )

        self.assertEqual(len(self.catalog.sources[entry.source_id].versions), 1)
        history = self.catalog.sources[entry.source_id].processing_history
        self.assertEqual(history, (first_review, second_review))
        self.assertEqual(history[0].extraction_status, ExtractionStatus.OCR_NEEDED)
        self.assertEqual(history[0].text_review_status, ReviewStatus.PENDING)
        self.assertEqual(history[1].extraction_status, ExtractionStatus.MANUALLY_REVIEWED)
        self.assertEqual(history[1].text_review_status, ReviewStatus.REVIEWED)
        self.assertIs(self.register(), self.catalog.sources[entry.source_id])

    def test_identical_file_bytes_do_not_merge_design_scopes(self):
        case = self.register()
        (self.root / "prototype.pdf").write_bytes(self.file_path.read_bytes())
        prototype = self.register(
            source_id="physical-prototype",
            scope=DesignScope.PHYSICAL_PROTOTYPE,
            relative_path="prototype.pdf",
        )

        self.assertEqual(case.versions[0].content_version_id,
                         prototype.versions[0].content_version_id)
        self.assertEqual(len(self.catalog.sources), 2)
        self.assertNotEqual(case.scope, prototype.scope)
        self.catalog.add_evidence(SourceEvidence(
            "case-evidence",
            case.source_id,
            case.versions[0].content_version_id,
            EvidenceLocator(section="case-study"),
        ))
        with self.assertRaisesRegex(ValueError, "class and scope are immutable"):
            self.register(scope=DesignScope.PHYSICAL_PROTOTYPE)
        self.assertEqual(self.catalog.evidence["case-evidence"].source_id, case.source_id)
        self.assertEqual(self.catalog.evidence["case-evidence"].content_version_id,
                         case.versions[0].content_version_id)

    def test_locator_preserves_pdf_index_and_printed_page_separately(self):
        locator = EvidenceLocator(pdf_page_index=23, printed_page="22", table="2")

        self.assertEqual(locator.pdf_page_index, 23)
        self.assertEqual(locator.printed_page, "22")
        self.assertEqual(locator.table, "2")

    def test_ocr_needed_and_unreadable_text_cannot_be_marked_reviewed(self):
        entry = self.register()
        version = entry.versions[0]
        for extraction_status in (ExtractionStatus.OCR_NEEDED, ExtractionStatus.UNREADABLE):
            with self.subTest(extraction_status=extraction_status):
                with self.assertRaisesRegex(ValueError, "cannot be reviewed source text"):
                    self.catalog.record_processing_review(
                        entry.source_id,
                        version.content_version_id,
                        extraction_status=extraction_status,
                        text_review_status=ReviewStatus.REVIEWED,
                        reviewer="reviewer-a",
                        reason="Invalid review state",
                    )

    def test_evidence_text_cannot_be_reviewed_when_source_is_unreadable(self):
        for extraction_status in (ExtractionStatus.OCR_NEEDED, ExtractionStatus.UNREADABLE):
            with self.subTest(extraction_status=extraction_status):
                relative_path = f"{extraction_status.value}.pdf"
                (self.root / relative_path).write_bytes(extraction_status.value.encode())
                entry = self.register(
                    source_id=extraction_status.value,
                    relative_path=relative_path,
                )
                version = entry.versions[0]
                self.catalog.record_processing_review(
                    entry.source_id,
                    version.content_version_id,
                    extraction_status=extraction_status,
                    text_review_status=ReviewStatus.PENDING,
                    reviewer="reviewer-a",
                    reason="Text is not reviewable yet",
                )
                evidence = SourceEvidence(
                    f"evidence-{extraction_status.value}",
                    entry.source_id,
                    version.content_version_id,
                    EvidenceLocator(pdf_page_index=1),
                    review_status=ReviewStatus.REVIEWED,
                )
                with self.assertRaisesRegex(ValueError, "cannot be marked reviewed"):
                    self.catalog.add_evidence(evidence)

    def test_catalog_operations_do_not_modify_source_bytes(self):
        original = self.file_path.read_bytes()
        original_hash = hashlib.sha256(original).hexdigest()
        entry = self.register()
        version = entry.versions[0]
        self.catalog.record_processing_review(
            entry.source_id,
            version.content_version_id,
            extraction_status=ExtractionStatus.NATIVE_TEXT,
            text_review_status=ReviewStatus.REVIEWED,
            reviewer="reviewer-a",
            reason="Native text checked",
        )
        self.catalog.add_evidence(SourceEvidence(
            "evidence-1",
            entry.source_id,
            version.content_version_id,
            EvidenceLocator(pdf_page_index=1, printed_page="1"),
            EvidenceClassification.ASSUMED,
            ReviewStatus.REVIEWED,
        ))

        self.assertEqual(self.file_path.read_bytes(), original)
        self.assertEqual(hashlib.sha256(self.file_path.read_bytes()).hexdigest(), original_hash)

    def test_conflict_relationship_is_recorded_without_resolution(self):
        self.register()
        (self.root / "methodology.pdf").write_bytes(b"methodology")
        self.catalog.register_file(
            source_id="methodology",
            project_root=self.root,
            relative_path="methodology.pdf",
            source_class=SourceClass.PRIMARY_PROJECT_DOCUMENT,
            scope=DesignScope.GENERAL_METHODOLOGY,
        )
        relation = SourceRelationship(
            "case-study", SourceRelationType.CONFLICTS_WITH, "methodology",
        )
        self.catalog.add_relationship(relation)

        self.assertEqual(self.catalog.relationships, (relation,))
        self.assertEqual(self.catalog.sources["case-study"].scope,
                         DesignScope.G180_T3_CASE_STUDY)
        self.assertEqual(self.catalog.sources["methodology"].scope,
                         DesignScope.GENERAL_METHODOLOGY)

    def test_json_persistence_round_trips_catalog_history_and_evidence(self):
        entry = self.register(title=None, metadata_review_status=ReviewStatus.UNKNOWN)
        first_version = entry.versions[0]
        self.catalog.enrich_metadata(
            entry.source_id,
            metadata={"title": "Reviewed case-study document"},
            reviewer="reviewer-a",
            reason="Checked against the document",
            metadata_review_status=ReviewStatus.REVIEWED,
        )
        self.catalog.record_processing_review(
            entry.source_id,
            first_version.content_version_id,
            extraction_status=ExtractionStatus.NATIVE_TEXT,
            text_review_status=ReviewStatus.REVIEWED,
            reviewer="reviewer-a",
            reason="Native text checked",
        )
        self.catalog.add_evidence(SourceEvidence(
            "case-study-evidence",
            entry.source_id,
            first_version.content_version_id,
            EvidenceLocator(pdf_page_index=23, printed_page="22", table="2"),
            EvidenceClassification.ASSUMED,
            ReviewStatus.REVIEWED,
        ))

        self.file_path.write_bytes(b"revised report bytes")
        revised_entry = self.register(title="Reviewed case-study document")
        revised_version = revised_entry.versions[-1]
        self.catalog.record_processing_review(
            revised_entry.source_id,
            revised_version.content_version_id,
            extraction_status=ExtractionStatus.OCR_NEEDED,
            text_review_status=ReviewStatus.PENDING,
            reviewer="reviewer-b",
            reason="Revised document needs OCR",
        )
        self.catalog.add_evidence(SourceEvidence(
            "pending-evidence",
            revised_entry.source_id,
            revised_version.content_version_id,
            EvidenceLocator(section="appendix"),
        ))

        (self.root / "methodology.pdf").write_bytes(b"methodology bytes")
        methodology = self.catalog.register_file(
            source_id="methodology",
            project_root=self.root,
            relative_path="methodology.pdf",
            source_class=SourceClass.PRIMARY_PROJECT_DOCUMENT,
            scope=DesignScope.GENERAL_METHODOLOGY,
        )
        self.catalog.add_relationship(SourceRelationship(
            revised_entry.source_id,
            SourceRelationType.CONFLICTS_WITH,
            methodology.source_id,
        ))

        source_bytes_before_save = self.file_path.read_bytes()
        catalog_path = self.root / "catalog" / "sources.json"
        self.catalog.save_json(catalog_path, project_root=self.root)
        saved_text = catalog_path.read_text(encoding="utf-8")
        loaded = SourceCatalog.load_json(catalog_path)

        self.assertEqual(loaded.sources, self.catalog.sources)
        self.assertEqual(loaded.evidence, self.catalog.evidence)
        self.assertEqual(loaded.relationships, self.catalog.relationships)
        self.assertIn('"catalog_format_version": 1', saved_text)
        self.assertNotIn("revised report bytes", saved_text)
        self.assertEqual(self.file_path.read_bytes(), source_bytes_before_save)

    def test_json_persistence_rejects_unsupported_format_versions(self):
        catalog_path = self.root / "unsupported.json"
        for version in (2, True):
            with self.subTest(version=version):
                catalog_path.write_text(
                    json.dumps({
                        "catalog_format": "elevator_ai_source_catalog",
                        "catalog_format_version": version,
                        "sources": [],
                        "evidence": [],
                        "relationships": [],
                    }),
                    encoding="utf-8",
                )
                with self.assertRaisesRegex(ValueError, "Unsupported catalog format version"):
                    SourceCatalog.load_json(catalog_path)

    def test_json_persistence_rejects_unknown_schema_fields(self):
        catalog_path = self.root / "unknown-field.json"
        catalog_path.write_text(
            json.dumps({
                "catalog_format": "elevator_ai_source_catalog",
                "catalog_format_version": 1,
                "sources": [],
                "evidence": [],
                "relationships": [],
                "silently_ignored_data": True,
            }),
            encoding="utf-8",
        )

        with self.assertRaisesRegex(ValueError, "fields do not match schema"):
            SourceCatalog.load_json(catalog_path)

    def test_json_persistence_refuses_to_overwrite_registered_source(self):
        self.register()
        original_bytes = self.file_path.read_bytes()

        with self.assertRaisesRegex(ValueError, "must not overwrite a registered source"):
            self.catalog.save_json(self.file_path, project_root=self.root)

        self.assertEqual(self.file_path.read_bytes(), original_bytes)


if __name__ == "__main__":
    unittest.main()
