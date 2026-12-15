"""Offline temp-file tests for engineering/tools/load_defaults_from_xlsx.py."""

from __future__ import annotations

import json
import tempfile
import unittest
import xml.sax.saxutils as saxutils
import zipfile
from pathlib import Path

from engineering.chatbot.simple.defaults import load_defaults_table
from engineering.chatbot.simple.engine import compute_simple_analysis
from engineering.chatbot.simple.session import SimpleSession
from engineering.tools.load_defaults_from_xlsx import (
    load_and_write_defaults,
    read_xlsx_sheets,
)

PROJECT_ROOT = Path(__file__).resolve().parents[2]


def _make_sheet_xml(rows: list[list[str]]) -> str:
    row_xml: list[str] = []
    for r_idx, row in enumerate(rows, start=1):
        cells_xml: list[str] = []
        for c_idx, val in enumerate(row):
            col_letter = chr(ord("A") + c_idx)
            ref = f"{col_letter}{r_idx}"
            esc = saxutils.escape(str(val))
            cells_xml.append(f'<c r="{ref}" t="inlineStr"><is><t>{esc}</t></is></c>')
        row_xml.append(f'<row r="{r_idx}">{"".join(cells_xml)}</row>')
    return (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">'
        f'<sheetData>{"".join(row_xml)}</sheetData></worksheet>'
    )


def _create_mini_xlsx(path: Path, q_rows: list[list[str]], a_rows: list[list[str]]) -> None:
    wb_xml = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" '
        'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">'
        "<sheets>"
        '<sheet name="الأسئلة" sheetId="1" r:id="rId1"/>'
        '<sheet name="سجل الافتراضات" sheetId="2" r:id="rId2"/>'
        "</sheets></workbook>"
    )
    rels_xml = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
        '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" Target="/xl/worksheets/sheet1.xml"/>'
        '<Relationship Id="rId2" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" Target="/xl/worksheets/sheet2.xml"/>'
        "</Relationships>"
    )
    with zipfile.ZipFile(path, "w") as zf:
        zf.writestr("xl/workbook.xml", wb_xml)
        zf.writestr("xl/_rels/workbook.xml.rels", rels_xml)
        zf.writestr("xl/worksheets/sheet1.xml", _make_sheet_xml(q_rows))
        zf.writestr("xl/worksheets/sheet2.xml", _make_sheet_xml(a_rows))


def _base_defaults_json() -> dict:
    return {
        "schema_version": 1,
        "description": "test",
        "rows": [
            {"id": "rated_load_kg_per_person", "value": None, "low": None, "high": None, "unit": "kg/person", "source": "NEEDS_SOURCE", "status": "NEEDS_SOURCE"},
            {"id": "floor_height_m", "value": None, "low": None, "high": None, "unit": "m/floor", "source": "NEEDS_SOURCE", "status": "NEEDS_SOURCE"},
            {"id": "accel_time_s", "value": None, "low": None, "high": None, "unit": "s", "source": "NEEDS_SOURCE", "status": "NEEDS_SOURCE"},
            {"id": "gravity_m_s2", "value": 9.81, "low": 9.81, "high": 9.81, "unit": "m/s^2", "source": "const", "status": "APPROVED"},
        ],
    }


class LoadDefaultsFromXlsxTests(unittest.TestCase):
    def test_01_missing_and_zero_byte_xlsx_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            missing = Path(td) / "nope.xlsx"
            with self.assertRaises(FileNotFoundError):
                read_xlsx_sheets(missing)

            empty = Path(td) / "empty.xlsx"
            empty.write_bytes(b"")
            with self.assertRaises(ValueError):
                read_xlsx_sheets(empty)

    def test_02_temp_xlsx_loads_values_ranges_honesty_notes_and_keeps_financial_null(self) -> None:
        q_rows = [
            ["#", "القسم", "السؤال", "النوع", "الأولوية", "المعروف", "الإجابة", "أقل", "أعلى", "الوحدة", "المصدر", "الحالة", "ملاحظات"],
            ["19", "ج", "حمولة الراكب", "رقم", "عادية", "", "75 kg/راكب", "75", "75", "kg/راكب", "افتراض مؤقت", "ASSUMPTION_NOT_VALIDATED", ""],
            ["24", "ج", "زمن التسارع", "رقم", "عالية", "", "2.5 s", "", "", "s", "final report.pdf ص22", "PENDING_OWNER_APPROVAL", ""],
            ["26", "ج", "ارتفاع الدور", "رقم", "عادية", "", "3.3 m", "3", "3.6", "m", "افتراض مؤقت", "ASSUMPTION_NOT_VALIDATED", ""],
            ["39", "هـ", "سعر الكهرباء", "رقم", "عادية", "", "لا توجد تعريفة", "", "", "EGP/kWh", "اطلب من المستخدم", "NEEDS_SOURCE", ""],
        ]
        a_rows = [
            ["المتغير", "الافتراض المقترح", "النطاق/البدائل", "الأساس", "الثقة", "تحذير"],
            ["ارتفاع الدور", "3.3 m", "3.0–3.6 m", "افتراض", "منخفضة", ""],
        ]

        with tempfile.TemporaryDirectory() as td:
            xlsx_p = Path(td) / "mini.xlsx"
            json_p = Path(td) / "defaults.json"
            _create_mini_xlsx(xlsx_p, q_rows, a_rows)
            json_p.write_text(json.dumps(_base_defaults_json()), encoding="utf-8")

            updated = load_and_write_defaults(xlsx_p, json_p, approval_date="2026-12-14")
            by_id = {r["id"]: r for r in updated["rows"]}

            # Single-point row sets low == high == value
            self.assertEqual(by_id["accel_time_s"]["value"], 2.5)
            self.assertEqual(by_id["accel_time_s"]["low"], 2.5)
            self.assertEqual(by_id["accel_time_s"]["high"], 2.5)
            self.assertEqual(by_id["accel_time_s"]["status"], "APPROVED")
            self.assertIn("(owner approved 2026-12-14)", by_id["accel_time_s"]["source"])

            # ASSUMPTION_NOT_VALIDATED keeps honesty note
            self.assertEqual(by_id["floor_height_m"]["low"], 3.0)
            self.assertEqual(by_id["floor_height_m"]["high"], 3.6)
            self.assertIn("ASSUMPTION_NOT_VALIDATED", by_id["floor_height_m"]["source"])
            self.assertIn("owner-approved temporary assumption 2026-12-14", by_id["floor_height_m"]["source"])

            # Financial row remains null / NEEDS_SOURCE
            self.assertIsNone(by_id["electricity_price_per_kwh"]["value"])
            self.assertEqual(by_id["electricity_price_per_kwh"]["status"], "NEEDS_SOURCE")

            # Reload via DefaultsTable succeeds
            table = load_defaults_table(json_p)
            self.assertEqual(table.get("rated_load_kg_per_person").value, 75.0)

    def test_03_real_manifest_loads_and_computes_smoke_range_without_measured_claims(self) -> None:
        manifest_path = PROJECT_ROOT / "project_manifests" / "simple_mode_defaults.json"
        raw_text = manifest_path.read_text(encoding="utf-8")
        self.assertNotIn("is Measured", raw_text)
        self.assertNotIn("is Datasheet Verified", raw_text)

        table = load_defaults_table(manifest_path)
        s = SimpleSession()
        s.set_slot("persons", 8)
        s.set_slot("floors", 8)
        s.set_slot("usage_level", "medium")
        s.set_slot("lift_status", "new")
        s.set_slot("electricity_price_per_kwh", "2 EGP")
        s.set_slot("system_cost", 15000)

        res = compute_simple_analysis(s, table, allow_pending=False)
        self.assertEqual(res.status, "ok")
        assert res.annual_usable_kwh_range is not None
        assert res.annual_money_saved_range is not None
        assert res.payback_years_range is not None
        self.assertLess(res.annual_usable_kwh_range[0], res.annual_usable_kwh_range[1])
        self.assertGreater(res.payback_years_range[0], 0.0)


if __name__ == "__main__":
    unittest.main()
