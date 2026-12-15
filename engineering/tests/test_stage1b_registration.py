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
    DEFAULT_MANIFEST_RELATIVE_PATH as STAGE1_MANIFEST_PATH,
    STAGE1_ALLOWLIST,
    register_stage1_sources,
)
from engineering.tools.register_stage1b_sources import (
    DEFAULT_STAGE1B_MANIFEST_RELATIVE_PATH,
    STAGE1B_ALLOWLIST,
    register_stage1b_sources,
)


class Stage1BRegistrationTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.root = Path(self.temp_dir.name)
        self.stage1_manifest = self.root / STAGE1_MANIFEST_PATH
        self.stage1b_manifest = self.root / DEFAULT_STAGE1B_MANIFEST_RELATIVE_PATH

        self.dummy_payloads: dict[str, bytes] = {}
        for index, spec in enumerate(STAGE1_ALLOWLIST, start=1):
            path = self.root / Path(spec.relative_path)
            path.parent.mkdir(parents=True, exist_ok=True)
            payload = f"dummy-stage1-{index}-{spec.source_id}\n".encode("utf-8")
            path.write_bytes(payload)
            self.dummy_payloads[spec.source_id] = payload

        register_stage1_sources(project_root=self.root)
        self.stage1_before_bytes = self.stage1_manifest.read_bytes()

        for index, spec in enumerate(STAGE1B_ALLOWLIST, start=1):
            path = self.root / Path(spec.relative_path)
            path.parent.mkdir(parents=True, exist_ok=True)
            payload = f"dummy-stage1b-{index}-{spec.source_id}\n".encode("utf-8")
            path.write_bytes(payload)
            self.dummy_payloads[spec.source_id] = payload

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_refuses_missing_allowlisted_file(self):
        missing = self.root / Path(STAGE1B_ALLOWLIST[0].relative_path)
        missing.unlink()

        with self.assertRaisesRegex(FileNotFoundError, "missing"):
            register_stage1b_sources(project_root=self.root)

        self.assertFalse(self.stage1b_manifest.exists())

    def test_refuses_zero_byte_allowlisted_file(self):
        empty = self.root / Path(STAGE1B_ALLOWLIST[2].relative_path)
        empty.write_bytes(b"")

        with self.assertRaisesRegex(ValueError, "empty \\(0 bytes\\)"):
            register_stage1b_sources(project_root=self.root)

        self.assertFalse(self.stage1b_manifest.exists())

    def test_refuses_to_overwrite_existing_manifest(self):
        self.stage1b_manifest.parent.mkdir(parents=True, exist_ok=True)
        sentinel = '{"existing_stage1b": true}\n'
        self.stage1b_manifest.write_text(sentinel, encoding="utf-8")

        with self.assertRaisesRegex(FileExistsError, "Refusing to overwrite"):
            register_stage1b_sources(project_root=self.root)

        self.assertEqual(self.stage1b_manifest.read_text(encoding="utf-8"), sentinel)

    def test_reload_keeps_hashes_and_preserves_stage1_sources_without_crawling(self):
        extra = self.root / "project_sources" / "Essential Files" / "excluded.pdf"
        extra.parent.mkdir(parents=True, exist_ok=True)
        extra.write_bytes(b"must not be crawled")

        result = register_stage1b_sources(project_root=self.root)
        self.assertTrue(self.stage1b_manifest.is_file())
        self.assertEqual(self.stage1_manifest.read_bytes(), self.stage1_before_bytes)

        raw = json.loads(self.stage1b_manifest.read_text(encoding="utf-8"))
        self.assertEqual(raw["catalog_format_version"], CATALOG_FORMAT_VERSION)

        reloaded = SourceCatalog.load_json(self.stage1b_manifest)
        self.assertEqual(len(reloaded.sources), len(STAGE1_ALLOWLIST) + len(STAGE1B_ALLOWLIST))

        for spec in (*STAGE1_ALLOWLIST, *STAGE1B_ALLOWLIST):
            entry = reloaded.sources[spec.source_id]
            expected_sha = hashlib.sha256(self.dummy_payloads[spec.source_id]).hexdigest()
            self.assertEqual(entry.versions[-1].sha256, expected_sha)

        for spec in STAGE1B_ALLOWLIST:
            entry = reloaded.sources[spec.source_id]
            self.assertEqual(entry.scope, DesignScope.NAMED_EXTERNAL_RESEARCH)
            self.assertEqual(entry.metadata_review_status, ReviewStatus.PENDING)
            latest = entry.processing_history[-1]
            self.assertEqual(latest.extraction_status, ExtractionStatus.NOT_ATTEMPTED)
            self.assertEqual(latest.text_review_status, ReviewStatus.PENDING)

        self.assertEqual(len(reloaded.relationships), 1)
        self.assertEqual(reloaded.relationships[0].relation, SourceRelationType.CONFLICTS_WITH)
        self.assertEqual(len(result.rows), 7)


if __name__ == "__main__":
    unittest.main()
