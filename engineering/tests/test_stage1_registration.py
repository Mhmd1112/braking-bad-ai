import hashlib
import json
import tempfile
import unittest
from pathlib import Path

from engineering.source_catalog import (
    CATALOG_FORMAT_VERSION,
    DesignScope,
    ExtractionStatus,
    ReviewStatus,
    SourceCatalog,
    SourceRelationType,
)
from engineering.tools.register_stage1_sources import (
    DEFAULT_MANIFEST_RELATIVE_PATH,
    STAGE1_ALLOWLIST,
    register_stage1_sources,
)


class Stage1RegistrationTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.root = Path(self.temp_dir.name)
        self.manifest_path = self.root / DEFAULT_MANIFEST_RELATIVE_PATH
        self.dummy_payloads: dict[str, bytes] = {}
        for index, spec in enumerate(STAGE1_ALLOWLIST, start=1):
            path = self.root / Path(spec.relative_path)
            path.parent.mkdir(parents=True, exist_ok=True)
            payload = f"dummy-stage1-content-{index}-{spec.source_id}\n".encode("utf-8")
            path.write_bytes(payload)
            self.dummy_payloads[spec.source_id] = payload

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_refuses_missing_allowlisted_file(self):
        missing = self.root / Path(STAGE1_ALLOWLIST[0].relative_path)
        missing.unlink()

        with self.assertRaisesRegex(FileNotFoundError, "missing"):
            register_stage1_sources(project_root=self.root)

        self.assertFalse(self.manifest_path.exists())

    def test_refuses_zero_byte_allowlisted_file(self):
        empty = self.root / Path(STAGE1_ALLOWLIST[1].relative_path)
        empty.write_bytes(b"")

        with self.assertRaisesRegex(ValueError, "empty \\(0 bytes\\)"):
            register_stage1_sources(project_root=self.root)

        self.assertFalse(self.manifest_path.exists())

    def test_refuses_to_overwrite_existing_manifest(self):
        self.manifest_path.parent.mkdir(parents=True, exist_ok=True)
        sentinel = '{"existing": true}\n'
        self.manifest_path.write_text(sentinel, encoding="utf-8")

        with self.assertRaisesRegex(FileExistsError, "Refusing to overwrite"):
            register_stage1_sources(project_root=self.root)

        self.assertEqual(self.manifest_path.read_text(encoding="utf-8"), sentinel)

    def test_scanned_experimental_source_is_quarantined_and_unreviewed(self):
        result = register_stage1_sources(project_root=self.root)
        experimental = result.catalog.sources["stage1-experimental-results"]

        self.assertEqual(experimental.scope, DesignScope.UNKNOWN)
        self.assertEqual(experimental.metadata_review_status, ReviewStatus.PENDING)
        self.assertEqual(len(experimental.processing_history), 1)
        latest = experimental.processing_history[-1]
        self.assertEqual(latest.extraction_status, ExtractionStatus.OCR_NEEDED)
        self.assertEqual(latest.text_review_status, ReviewStatus.PENDING)

        with self.assertRaisesRegex(ValueError, "cannot be reviewed source text"):
            result.catalog.record_processing_review(
                experimental.source_id,
                experimental.versions[-1].content_version_id,
                extraction_status=ExtractionStatus.OCR_NEEDED,
                text_review_status=ReviewStatus.REVIEWED,
                reviewer="tester",
                reason="Should be rejected while OCR_NEEDED",
            )

    def test_saved_json_reloads_with_identical_hashes_and_no_crawling(self):
        extra_file = self.root / "project_sources" / "Essential Files" / "excluded.pdf"
        extra_file.parent.mkdir(parents=True, exist_ok=True)
        extra_file.write_bytes(b"excluded file must not be crawled")

        result = register_stage1_sources(project_root=self.root)
        self.assertTrue(self.manifest_path.is_file())

        raw_json = json.loads(self.manifest_path.read_text(encoding="utf-8"))
        self.assertEqual(raw_json["catalog_format_version"], CATALOG_FORMAT_VERSION)

        reloaded = SourceCatalog.load_json(self.manifest_path)
        self.assertEqual(len(reloaded.sources), 5)
        self.assertEqual(set(reloaded.sources), {spec.source_id for spec in STAGE1_ALLOWLIST})

        for spec in STAGE1_ALLOWLIST:
            entry = reloaded.sources[spec.source_id]
            expected_sha = hashlib.sha256(self.dummy_payloads[spec.source_id]).hexdigest()
            self.assertEqual(entry.versions[-1].sha256, expected_sha)
            self.assertEqual(entry.versions[-1].size_bytes, len(self.dummy_payloads[spec.source_id]))
            disk_bytes = (self.root / Path(spec.relative_path)).read_bytes()
            self.assertEqual(disk_bytes, self.dummy_payloads[spec.source_id])

        self.assertEqual(
            reloaded.sources["stage1-final-report"].scope,
            DesignScope.G180_T3_CASE_STUDY,
        )
        self.assertEqual(
            reloaded.sources["stage1-methodology"].scope,
            DesignScope.GENERAL_METHODOLOGY,
        )
        self.assertEqual(len(reloaded.relationships), 1)
        rel = reloaded.relationships[0]
        self.assertEqual(rel.source_id, "stage1-final-report")
        self.assertEqual(rel.relation, SourceRelationType.CONFLICTS_WITH)
        self.assertEqual(rel.target_source_id, "stage1-methodology")


if __name__ == "__main__":
    unittest.main()
