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
    SourceClass,
    SourceRelationType,
)
from engineering.tools.register_stage1_sources import (
    STAGE1_ALLOWLIST,
    register_stage1_sources,
)
from engineering.tools.register_stage1b_sources import (
    STAGE1B_ALLOWLIST,
    register_stage1b_sources,
)
from engineering.tools.register_stage3a_catalogue import (
    STAGE3A_CATALOGUE_SPEC,
    register_stage3a_catalogue,
)
from engineering.tools.register_stage3b_catalogue import (
    DEFAULT_STAGE3B_MANIFEST_RELATIVE_PATH,
    STAGE3B_CATALOGUE_SPEC,
    register_stage3b_catalogue,
)
from engineering.tools.register_stage3c_drive import (
    DEFAULT_STAGE3C_MANIFEST_RELATIVE_PATH,
    STAGE3C_DRIVE_SPEC,
    register_stage3c_drive,
)


class Stage3CRegistrationTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.root = Path(self.temp_dir.name)
        self.stage3b_manifest = self.root / DEFAULT_STAGE3B_MANIFEST_RELATIVE_PATH
        self.stage3c_manifest = self.root / DEFAULT_STAGE3C_MANIFEST_RELATIVE_PATH
        self.dummy_payloads: dict[str, bytes] = {}

        prior_specs = (
            *STAGE1_ALLOWLIST,
            *STAGE1B_ALLOWLIST,
            STAGE3A_CATALOGUE_SPEC,
            STAGE3B_CATALOGUE_SPEC,
        )
        for index, spec in enumerate(prior_specs, start=1):
            path = self.root / Path(spec.relative_path)
            path.parent.mkdir(parents=True, exist_ok=True)
            payload = f"dummy-prior-{index}-{spec.source_id}\n".encode("utf-8")
            path.write_bytes(payload)
            self.dummy_payloads[spec.source_id] = payload

        register_stage1_sources(project_root=self.root)
        register_stage1b_sources(project_root=self.root)
        register_stage3a_catalogue(project_root=self.root)
        register_stage3b_catalogue(project_root=self.root)
        self.stage3b_before_bytes = self.stage3b_manifest.read_bytes()

        drive_path = self.root / Path(STAGE3C_DRIVE_SPEC.relative_path)
        drive_path.parent.mkdir(parents=True, exist_ok=True)
        drive_payload = b"dummy-schneider-altivar71-catalogue-2014-04\n"
        drive_path.write_bytes(drive_payload)
        self.dummy_payloads[STAGE3C_DRIVE_SPEC.source_id] = drive_payload

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_refuses_missing_drive_catalogue_file(self):
        (self.root / Path(STAGE3C_DRIVE_SPEC.relative_path)).unlink()

        with self.assertRaisesRegex(FileNotFoundError, "missing"):
            register_stage3c_drive(project_root=self.root)

        self.assertFalse(self.stage3c_manifest.exists())

    def test_refuses_zero_byte_drive_catalogue_file(self):
        (self.root / Path(STAGE3C_DRIVE_SPEC.relative_path)).write_bytes(b"")

        with self.assertRaisesRegex(ValueError, "empty \\(0 bytes\\)"):
            register_stage3c_drive(project_root=self.root)

        self.assertFalse(self.stage3c_manifest.exists())

    def test_refuses_to_overwrite_existing_manifest(self):
        self.stage3c_manifest.parent.mkdir(parents=True, exist_ok=True)
        sentinel = '{"existing_stage3c": true}\n'
        self.stage3c_manifest.write_text(sentinel, encoding="utf-8")

        with self.assertRaisesRegex(FileExistsError, "Refusing to overwrite"):
            register_stage3c_drive(project_root=self.root)

        self.assertEqual(self.stage3c_manifest.read_text(encoding="utf-8"), sentinel)

    def test_reload_keeps_hashes_and_preserves_earlier_sources(self):
        result = register_stage3c_drive(project_root=self.root)
        self.assertTrue(self.stage3c_manifest.is_file())
        self.assertEqual(self.stage3b_manifest.read_bytes(), self.stage3b_before_bytes)

        raw = json.loads(self.stage3c_manifest.read_text(encoding="utf-8"))
        self.assertEqual(raw["catalog_format_version"], CATALOG_FORMAT_VERSION)

        reloaded = SourceCatalog.load_json(self.stage3c_manifest)
        expected_total = len(STAGE1_ALLOWLIST) + len(STAGE1B_ALLOWLIST) + 3
        self.assertEqual(len(reloaded.sources), expected_total)

        all_specs = (
            *STAGE1_ALLOWLIST,
            *STAGE1B_ALLOWLIST,
            STAGE3A_CATALOGUE_SPEC,
            STAGE3B_CATALOGUE_SPEC,
            STAGE3C_DRIVE_SPEC,
        )
        for spec in all_specs:
            entry = reloaded.sources[spec.source_id]
            expected_sha = hashlib.sha256(self.dummy_payloads[spec.source_id]).hexdigest()
            self.assertEqual(entry.versions[-1].sha256, expected_sha)

        cat = reloaded.sources[STAGE3C_DRIVE_SPEC.source_id]
        self.assertEqual(cat.source_class, SourceClass.MANUFACTURER_DATASHEET)
        self.assertEqual(cat.scope, DesignScope.UNKNOWN)
        self.assertEqual(cat.revision, "April 2014")
        self.assertEqual(cat.metadata_review_status, ReviewStatus.PENDING)
        latest = cat.processing_history[-1]
        self.assertEqual(latest.extraction_status, ExtractionStatus.NOT_ATTEMPTED)
        self.assertEqual(latest.text_review_status, ReviewStatus.PENDING)
        self.assertIn("April 2014", latest.reason)
        self.assertEqual(len(reloaded.relationships), 1)
        self.assertEqual(reloaded.relationships[0].relation, SourceRelationType.CONFLICTS_WITH)
        self.assertEqual(len(result.rows), 1)


if __name__ == "__main__":
    unittest.main()
