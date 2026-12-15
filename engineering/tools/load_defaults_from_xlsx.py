"""Stdlib-only loader to populate simple_mode_defaults.json from the owner-approved xlsx.

Reads sheet 'الأسئلة' and sheet 'سجل الافتراضات' using zipfile + xml.etree.ElementTree
(no third-party dependencies). Preserves honesty notes (ASSUMPTION_NOT_VALIDATED ->
'owner-approved temporary assumption <date>') and never invents financial prices.
"""

from __future__ import annotations

import argparse
import json
import re
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path
from typing import Any

_XLSX_NS = {"main": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}
_REL_ATTR = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id"
_NUM_RE = re.compile(r"\d+(?:\.\d+)?")
_RANGE_RE = re.compile(r"(\d+(?:\.\d+)?)\s*[–\-]\s*(\d+(?:\.\d+)?)")


def _col_to_idx(cell_ref: str) -> int:
    letters = "".join(ch for ch in cell_ref if ch.isalpha())
    idx = 0
    for ch in letters:
        idx = idx * 26 + (ord(ch.upper()) - ord("A") + 1)
    return idx - 1


def read_xlsx_sheets(xlsx_path: str | Path) -> dict[str, list[list[str]]]:
    """Read all worksheets from an .xlsx archive as lists of string rows."""
    path = Path(xlsx_path)
    if not path.is_file():
        raise FileNotFoundError(f"XLSX file not found: {path}")
    if path.stat().st_size == 0:
        raise ValueError(f"XLSX file is empty (0 bytes): {path}")

    with zipfile.ZipFile(path, "r") as zf:
        shared_strings: list[str] = []
        if "xl/sharedStrings.xml" in zf.namelist():
            root = ET.fromstring(zf.read("xl/sharedStrings.xml"))
            for si in root.findall("main:si", _XLSX_NS):
                parts = [t.text or "" for t in si.findall(".//main:t", _XLSX_NS)]
                shared_strings.append("".join(parts))

        wb = ET.fromstring(zf.read("xl/workbook.xml"))
        rels = ET.fromstring(zf.read("xl/_rels/workbook.xml.rels"))
        rid_to_target = {rel.attrib["Id"]: rel.attrib["Target"] for rel in rels}

        sheets: dict[str, list[list[str]]] = {}
        for sh in wb.findall(".//main:sheets/main:sheet", _XLSX_NS):
            name = sh.attrib["name"]
            rid = sh.attrib[_REL_ATTR]
            target = rid_to_target[rid].lstrip("/")
            if not target.startswith("xl/"):
                target = "xl/" + target
            sh_root = ET.fromstring(zf.read(target))
            rows_out: list[list[str]] = []
            for row in sh_root.findall(".//main:sheetData/main:row", _XLSX_NS):
                cells: dict[int, str] = {}
                for c in row.findall("main:c", _XLSX_NS):
                    ref = c.attrib.get("r", "")
                    col_idx = _col_to_idx(ref) if ref else len(cells)
                    ctype = c.attrib.get("t", "")
                    v_el = c.find("main:v", _XLSX_NS)
                    is_el = c.find("main:is", _XLSX_NS)
                    val = ""
                    if ctype == "s" and v_el is not None and v_el.text is not None:
                        val = shared_strings[int(v_el.text)]
                    elif ctype == "inlineStr" and is_el is not None:
                        val = "".join(t.text or "" for t in is_el.findall(".//main:t", _XLSX_NS))
                    elif v_el is not None and v_el.text is not None:
                        val = v_el.text
                    cells[col_idx] = val.strip()
                if cells:
                    max_c = max(cells.keys())
                    row_list = [cells.get(i, "") for i in range(max_c + 1)]
                    if any(x for x in row_list):
                        rows_out.append(row_list)
            sheets[name] = rows_out
        return sheets


def _first_float(text: str) -> float | None:
    m = _NUM_RE.search(text)
    return float(m.group(0)) if m else None


def _range_floats(text: str) -> tuple[float, float] | None:
    m = _RANGE_RE.search(text)
    if not m:
        return None
    a, b = float(m.group(1)), float(m.group(2))
    return (min(a, b), max(a, b))


def _col(row: list[str], idx: int) -> str:
    return row[idx].strip() if idx < len(row) else ""


def _parse_question_rows(sheet_rows: list[list[str]]) -> dict[str, dict[str, str]]:
    """Index sheet 'الأسئلة' by question number string (e.g. '19', '32b')."""
    by_q: dict[str, dict[str, str]] = {}
    for row in sheet_rows[1:]:
        qid = _col(row, 0)
        if not qid:
            continue
        by_q[qid] = {
            "id": qid,
            "section": _col(row, 1),
            "question": _col(row, 2),
            "known": _col(row, 5),
            "answer": _col(row, 6),
            "low": _col(row, 7),
            "high": _col(row, 8),
            "unit": _col(row, 9),
            "source": _col(row, 10),
            "status": _col(row, 11),
            "notes": _col(row, 12),
        }
    return by_q


def _parse_assumptions_log(sheet_rows: list[list[str]]) -> dict[str, dict[str, str]]:
    """Index sheet 'سجل الافتراضات' by variable name."""
    by_var: dict[str, dict[str, str]] = {}
    for row in sheet_rows[1:]:
        var = _col(row, 0)
        if not var:
            continue
        by_var[var] = {
            "var": var,
            "proposed": _col(row, 1),
            "range": _col(row, 2),
            "basis": _col(row, 3),
            "confidence": _col(row, 4),
            "warning": _col(row, 5),
        }
    return by_var


def _build_source_note(
    *,
    xlsx_name: str,
    q_ref: str,
    raw_source: str,
    raw_status: str,
    approval_date: str,
    extra: str = "",
) -> str:
    parts = [f"{xlsx_name} ({q_ref})"]
    if raw_source:
        parts.append(raw_source)
    if extra:
        parts.append(extra)
    if raw_status == "ASSUMPTION_NOT_VALIDATED":
        parts.append(f"ASSUMPTION_NOT_VALIDATED — owner-approved temporary assumption {approval_date}")
    parts.append(f"(owner approved {approval_date})")
    return "; ".join(parts)


def _extract_low_high(
    q: dict[str, str],
    default_val: float,
    assump_entry: dict[str, str] | None = None,
) -> tuple[float, float]:
    lo = _first_float(q["low"]) if q.get("low") else None
    hi = _first_float(q["high"]) if q.get("high") else None
    if lo is not None and hi is not None:
        return (min(lo, hi), max(lo, hi))
    if assump_entry is not None:
        rng = _range_floats(assump_entry.get("range", ""))
        if rng is not None:
            return rng
    return (default_val, default_val)


def _extract_pair_by_persons(text: str) -> tuple[float | None, float | None]:
    """Extract (4-person value, 8-person value) from cells mentioning '4 أشخاص' and '8 أشخاص'."""
    m4 = re.search(r"4\s*أشخاص[^0-9]*?(\d+(?:\.\d+)?)", text)
    m8 = re.search(r"8\s*أشخاص[^0-9]*?(\d+(?:\.\d+)?)", text)
    v4 = float(m4.group(1)) if m4 else None
    v8 = float(m8.group(1)) if m8 else None
    return v4, v8


def build_updated_defaults(
    xlsx_path: str | Path,
    existing_defaults: dict[str, Any],
    *,
    approval_date: str = "2026-12-14",
) -> dict[str, Any]:
    """Parse xlsx sheets and produce an updated simple_mode_defaults dict."""
    sheets = read_xlsx_sheets(xlsx_path)
    if "الأسئلة" not in sheets or "سجل الافتراضات" not in sheets:
        raise ValueError("Workbook must contain sheets 'الأسئلة' and 'سجل الافتراضات'.")

    q_map = _parse_question_rows(sheets["الأسئلة"])
    a_map = _parse_assumptions_log(sheets["سجل الافتراضات"])
    xlsx_name = Path(xlsx_path).name

    rows_by_id: dict[str, dict[str, Any]] = {
        str(r["id"]): dict(r) for r in existing_defaults.get("rows", [])
    }
    ordered_ids: list[str] = [str(r["id"]) for r in existing_defaults.get("rows", [])]

    def set_row(
        row_id: str,
        *,
        value: Any,
        low: Any,
        high: Any,
        unit: str,
        source: str,
        status: str,
    ) -> None:
        if row_id not in ordered_ids:
            ordered_ids.append(row_id)
        rows_by_id[row_id] = {
            "id": row_id,
            "value": value,
            "low": low,
            "high": high,
            "unit": unit,
            "source": source,
            "status": status,
        }

    # 1. rated_load_kg_per_person (#19)
    if "19" in q_map:
        q = q_map["19"]
        val = _first_float(q["answer"])
        if val is not None:
            lo, hi = _extract_low_high(q, val, a_map.get("وزن الراكب"))
            set_row(
                "rated_load_kg_per_person",
                value=val,
                low=lo,
                high=hi,
                unit="kg/person",
                source=_build_source_note(
                    xlsx_name=xlsx_name,
                    q_ref="الأسئلة #19 / سجل الافتراضات: وزن الراكب",
                    raw_source=q["source"],
                    raw_status=q["status"],
                    approval_date=approval_date,
                ),
                status="APPROVED",
            )

    # 2. 4-person & 8-person lift presets (#20, #21, #23) and empty_car_mass_ratio_to_payload
    load_4p = load_8p = car_4p = car_8p = speed_4p = speed_8p = None
    if "20" in q_map:
        q = q_map["20"]
        load_4p, load_8p = _extract_pair_by_persons(q["answer"])
        if load_4p is not None:
            set_row(
                "lift_4p_rated_load_kg",
                value=load_4p,
                low=load_4p,
                high=load_4p,
                unit="kg",
                source=_build_source_note(
                    xlsx_name=xlsx_name,
                    q_ref="الأسئلة #20 / سجل الافتراضات: مصعد 4 أشخاص – الحمولة",
                    raw_source=q["source"],
                    raw_status=q["status"],
                    approval_date=approval_date,
                ),
                status="APPROVED",
            )
        if load_8p is not None:
            set_row(
                "lift_8p_rated_load_kg",
                value=load_8p,
                low=load_8p,
                high=load_8p,
                unit="kg",
                source=_build_source_note(
                    xlsx_name=xlsx_name,
                    q_ref="الأسئلة #20 / سجل الافتراضات: مصعد 8 أشخاص – الحمولة",
                    raw_source=q["source"],
                    raw_status=q["status"],
                    approval_date=approval_date,
                ),
                status="APPROVED",
            )

    if "21" in q_map:
        q = q_map["21"]
        car_4p, car_8p = _extract_pair_by_persons(q["answer"])
        if car_4p is not None:
            set_row(
                "lift_4p_empty_car_mass_kg",
                value=car_4p,
                low=car_4p,
                high=car_4p,
                unit="kg",
                source=_build_source_note(
                    xlsx_name=xlsx_name,
                    q_ref="الأسئلة #21 / سجل الافتراضات: مصعد 4 أشخاص – كتلة الكابينة",
                    raw_source=q["source"],
                    raw_status=q["status"],
                    approval_date=approval_date,
                ),
                status="APPROVED",
            )
        if car_8p is not None:
            set_row(
                "lift_8p_empty_car_mass_kg",
                value=car_8p,
                low=car_8p,
                high=car_8p,
                unit="kg",
                source=_build_source_note(
                    xlsx_name=xlsx_name,
                    q_ref="الأسئلة #21 / سجل الافتراضات: مصعد 8 أشخاص – كتلة الكابينة",
                    raw_source=q["source"],
                    raw_status=q["status"],
                    approval_date=approval_date,
                ),
                status="APPROVED",
            )
        if load_4p and car_4p and load_8p and car_8p:
            r4 = round(car_4p / load_4p, 4)
            r8 = round(car_8p / load_8p, 4)
            set_row(
                "empty_car_mass_ratio_to_payload",
                value=r8,
                low=min(r4, r8),
                high=max(r4, r8),
                unit="ratio (mc/Q)",
                source=_build_source_note(
                    xlsx_name=xlsx_name,
                    q_ref="الأسئلة #20-#21",
                    raw_source=q["source"],
                    raw_status=q["status"],
                    approval_date=approval_date,
                    extra=f"derived from 8p ({car_8p}/{load_8p}={r8}) and 4p ({car_4p}/{load_4p}={r4})",
                ),
                status="APPROVED",
            )

    # 3. balance_factor (#22)
    if "22" in q_map:
        q = q_map["22"]
        val = _first_float(q["answer"])
        if val is not None:
            lo, hi = _extract_low_high(q, val, a_map.get("معامل الاتزان β"))
            set_row(
                "balance_factor",
                value=val,
                low=lo,
                high=hi,
                unit="fraction (0-1)",
                source=_build_source_note(
                    xlsx_name=xlsx_name,
                    q_ref="الأسئلة #22 / سجل الافتراضات: معامل الاتزان β",
                    raw_source=q["source"],
                    raw_status=q["status"],
                    approval_date=approval_date,
                ),
                status="APPROVED",
            )

    # 4. rated_speed_m_s (#23)
    if "23" in q_map:
        q = q_map["23"]
        speed_4p, speed_8p = _extract_pair_by_persons(q["answer"])
        if speed_4p is not None:
            set_row(
                "lift_4p_rated_speed_m_s",
                value=speed_4p,
                low=speed_4p,
                high=speed_4p,
                unit="m/s",
                source=_build_source_note(
                    xlsx_name=xlsx_name,
                    q_ref="الأسئلة #23 / سجل الافتراضات: مصعد 4 أشخاص – السرعة",
                    raw_source=q["source"],
                    raw_status=q["status"],
                    approval_date=approval_date,
                ),
                status="APPROVED",
            )
        if speed_8p is not None:
            set_row(
                "lift_8p_rated_speed_m_s",
                value=speed_8p,
                low=speed_8p,
                high=speed_8p,
                unit="m/s",
                source=_build_source_note(
                    xlsx_name=xlsx_name,
                    q_ref="الأسئلة #23 / سجل الافتراضات: مصعد 8 أشخاص – السرعة",
                    raw_source=q["source"],
                    raw_status=q["status"],
                    approval_date=approval_date,
                ),
                status="APPROVED",
            )
        if speed_4p is not None and speed_8p is not None:
            set_row(
                "rated_speed_m_s",
                value=speed_8p,
                low=min(speed_4p, speed_8p),
                high=max(speed_4p, speed_8p),
                unit="m/s",
                source=_build_source_note(
                    xlsx_name=xlsx_name,
                    q_ref="الأسئلة #23 / سجل الافتراضات: السرعة",
                    raw_source=q["source"],
                    raw_status=q["status"],
                    approval_date=approval_date,
                    extra=f"4p={speed_4p} m/s, 8p={speed_8p} m/s",
                ),
                status="APPROVED",
            )

    # 5. accel_time_s (#24) & decel_time_s (#25)
    if "24" in q_map:
        q = q_map["24"]
        val = _first_float(q["answer"])
        if val is not None:
            lo, hi = _extract_low_high(q, val)
            set_row(
                "accel_time_s",
                value=val,
                low=lo,
                high=hi,
                unit="s",
                source=_build_source_note(
                    xlsx_name=xlsx_name,
                    q_ref="الأسئلة #24",
                    raw_source=q["source"],
                    raw_status=q["status"],
                    approval_date=approval_date,
                ),
                status="APPROVED",
            )

    if "25" in q_map:
        q = q_map["25"]
        val = _first_float(q["answer"])
        if val is not None:
            lo, hi = _extract_low_high(q, val)
            set_row(
                "decel_time_s",
                value=val,
                low=lo,
                high=hi,
                unit="s",
                source=_build_source_note(
                    xlsx_name=xlsx_name,
                    q_ref="الأسئلة #25",
                    raw_source=q["source"],
                    raw_status=q["status"],
                    approval_date=approval_date,
                ),
                status="APPROVED",
            )

    # 6. floor_height_m (#26)
    if "26" in q_map:
        q = q_map["26"]
        val = _first_float(q["answer"])
        if val is not None:
            lo, hi = _extract_low_high(q, val, a_map.get("ارتفاع الدور"))
            set_row(
                "floor_height_m",
                value=val,
                low=lo,
                high=hi,
                unit="m/floor",
                source=_build_source_note(
                    xlsx_name=xlsx_name,
                    q_ref="الأسئلة #26 / سجل الافتراضات: ارتفاع الدور",
                    raw_source=q["source"],
                    raw_status=q["status"],
                    approval_date=approval_date,
                ),
                status="APPROVED",
            )

    # 7. average_trip_distance_m (#27 — in meters; average_trip_floors_fraction stays null/NEEDS_SOURCE)
    if "27" in q_map:
        q = q_map["27"]
        val = _first_float(q["answer"])
        if val is not None:
            lo, hi = _extract_low_high(q, val, a_map.get("مسافة الرحلة"))
            set_row(
                "average_trip_distance_m",
                value=val,
                low=lo,
                high=hi,
                unit="m/trip",
                source=_build_source_note(
                    xlsx_name=xlsx_name,
                    q_ref="الأسئلة #27 / سجل الافتراضات: مسافة الرحلة",
                    raw_source=q["source"],
                    raw_status=q["status"],
                    approval_date=approval_date,
                ),
                status="APPROVED",
            )

    # 8. trips_per_day_low / medium / high (#9/#10/#11 + سجل الافتراضات)
    tier_specs = (
        ("trips_per_day_low", "9", "عدد الرحلات/يوم – قليل"),
        ("trips_per_day_medium", "10", "عدد الرحلات/يوم – متوسط"),
        ("trips_per_day_high", "11", "عدد الرحلات/يوم – كبير"),
    )
    for row_id, qid, a_key in tier_specs:
        q = q_map.get(qid)
        a_entry = a_map.get(a_key)
        if q is None and a_entry is None:
            continue
        val = _first_float(a_entry["proposed"]) if a_entry else None
        if val is None and q is not None:
            val = _first_float(q["answer"])
        rng = _range_floats(a_entry["range"]) if a_entry else None
        if rng is None and q is not None:
            rng = _extract_low_high(q, val or 0.0)
        if val is not None and rng is not None:
            set_row(
                row_id,
                value=val,
                low=rng[0],
                high=rng[1],
                unit="trips/day",
                source=_build_source_note(
                    xlsx_name=xlsx_name,
                    q_ref=f"الأسئلة #{qid} / سجل الافتراضات: {a_key}",
                    raw_source=q["source"] if q else "",
                    raw_status=q["status"] if q else "ASSUMPTION_NOT_VALIDATED",
                    approval_date=approval_date,
                ),
                status="APPROVED",
            )

    # 9. days_per_year (#13)
    if "13" in q_map:
        q = q_map["13"]
        val = _first_float(q["answer"])
        if val is not None:
            lo, hi = _extract_low_high(q, val)
            set_row(
                "days_per_year",
                value=val,
                low=lo,
                high=hi,
                unit="days/year",
                source=_build_source_note(
                    xlsx_name=xlsx_name,
                    q_ref="الأسئلة #13",
                    raw_source=q["source"],
                    raw_status=q["status"],
                    approval_date=approval_date,
                ),
                status="APPROVED",
            )

    # 10. load_mix (#14, #16, #17 — equal-weight 5 loads x 2 directions)
    if "14" in q_map and "16" in q_map and "17" in q_map:
        q14 = q_map["14"]
        pcts = [float(x) for x in re.findall(r"(\d+(?:\.\d+)?)\s*%", q14["answer"])]
        if len(pcts) == 5:
            weight = round(1.0 / (len(pcts) * 2), 4)
            mix = [
                {"load_fraction": round(p / 100.0, 4), "direction": d, "weight": weight}
                for p in pcts
                for d in ("up", "down")
            ]
            set_row(
                "load_mix",
                value=mix,
                low=mix,
                high=mix,
                unit="list of {load_fraction, direction, weight}",
                source=_build_source_note(
                    xlsx_name=xlsx_name,
                    q_ref="الأسئلة #14, #16, #17",
                    raw_source=q_map["17"]["source"],
                    raw_status=q_map["17"]["status"],
                    approval_date=approval_date,
                ),
                status="APPROVED",
            )

    # 11. Efficiencies (#30, #31, #32, #32b, #33)
    if "30" in q_map:
        q = q_map["30"]
        val = _first_float(q["answer"])
        if val is not None:
            lo, hi = _extract_low_high(q, val, a_map.get("كفاءة العمود"))
            set_row(
                "shaft_efficiency",
                value=val,
                low=lo,
                high=hi,
                unit="dimensionless (0-1]",
                source=_build_source_note(
                    xlsx_name=xlsx_name,
                    q_ref="الأسئلة #30 / سجل الافتراضات: كفاءة العمود",
                    raw_source=q["source"],
                    raw_status=q["status"],
                    approval_date=approval_date,
                    extra="Catalogue 2024 p14 notes 'Values are supposed.'",
                ),
                status="APPROVED",
            )

    if "31" in q_map:
        q = q_map["31"]
        val = _first_float(q["answer"])
        if val is not None:
            lo, hi = _extract_low_high(q, val, a_map.get("كفاءة التوليد"))
            set_row(
                "regen_efficiency",
                value=val,
                low=lo,
                high=hi,
                unit="dimensionless (0-1]",
                source=_build_source_note(
                    xlsx_name=xlsx_name,
                    q_ref="الأسئلة #31 / سجل الافتراضات: كفاءة التوليد",
                    raw_source=q["source"],
                    raw_status=q["status"],
                    approval_date=approval_date,
                ),
                status="APPROVED",
            )

    if "32" in q_map:
        q = q_map["32"]
        val = _first_float(q["answer"])
        if val is not None:
            lo, hi = _extract_low_high(q, val, a_map.get("كفاءة DC-DC"))
            set_row(
                "dc_dc_efficiency",
                value=val,
                low=lo,
                high=hi,
                unit="dimensionless (0-1]",
                source=_build_source_note(
                    xlsx_name=xlsx_name,
                    q_ref="الأسئلة #32 / سجل الافتراضات: كفاءة DC-DC",
                    raw_source=q["source"],
                    raw_status=q["status"],
                    approval_date=approval_date,
                ),
                status="APPROVED",
            )

    if "32b" in q_map:
        q = q_map["32b"]
        val = _first_float(q["answer"])
        if val is not None:
            lo, hi = _extract_low_high(q, val, a_map.get("كفاءة البطارية"))
            set_row(
                "battery_efficiency",
                value=val,
                low=lo,
                high=hi,
                unit="dimensionless (0-1]",
                source=_build_source_note(
                    xlsx_name=xlsx_name,
                    q_ref="الأسئلة #32b / سجل الافتراضات: كفاءة البطارية",
                    raw_source=q["source"],
                    raw_status=q["status"],
                    approval_date=approval_date,
                ),
                status="APPROVED",
            )

    if "33" in q_map:
        q = q_map["33"]
        nums = [float(x) for x in _NUM_RE.findall(q["answer"])]
        if len(nums) >= 2:
            eta_c, eta_d = nums[0], nums[1]
            src_33 = _build_source_note(
                xlsx_name=xlsx_name,
                q_ref="الأسئلة #33",
                raw_source=q["source"],
                raw_status=q["status"],
                approval_date=approval_date,
            )
            set_row(
                "storage_charge_efficiency",
                value=eta_c,
                low=eta_c,
                high=eta_c,
                unit="dimensionless (0-1]",
                source=src_33,
                status="APPROVED",
            )
            set_row(
                "storage_discharge_efficiency",
                value=eta_d,
                low=eta_d,
                high=eta_d,
                unit="dimensionless (0-1]",
                source=src_33,
                status="APPROVED",
            )

    # 12. Peak regenerative power reference (#35)
    if "35" in q_map:
        q = q_map["35"]
        val = _first_float(q["answer"])
        if val is not None:
            lo, hi = _extract_low_high(q, val)
            set_row(
                "peak_regen_power_kw_ref_630kg",
                value=val,
                low=lo,
                high=hi,
                unit="kW",
                source=_build_source_note(
                    xlsx_name=xlsx_name,
                    q_ref="الأسئلة #35",
                    raw_source=q["source"],
                    raw_status=q["status"],
                    approval_date=approval_date,
                ),
                status="APPROVED",
            )

    # 13. Financial rows (#39-#42) explicitly kept user-supplied (null / NEEDS_SOURCE)
    financial_specs = (
        ("electricity_price_per_kwh", "39", "EGP/kWh"),
        ("system_cost_capex", "40", "EGP"),
        ("annual_maintenance_cost", "41", "EGP/year"),
        ("system_lifetime_years", "42", "year"),
    )
    for row_id, qid, unit in financial_specs:
        q = q_map.get(qid)
        src_txt = q["source"] if q and q["source"] else "User-supplied only"
        set_row(
            row_id,
            value=None,
            low=None,
            high=None,
            unit=unit,
            source=f"User-supplied only ({xlsx_name} الأسئلة #{qid}: {src_txt})",
            status="NEEDS_SOURCE",
        )

    return {
        "schema_version": existing_defaults.get("schema_version", 1),
        "description": (
            f"Source-backed and owner-approved ({approval_date}) defaults table for SIMPLE mode. "
            "Rows marked ASSUMPTION_NOT_VALIDATED in the workbook are temporary owner-approved assumptions "
            "for analytical estimation, never Measured or Datasheet Verified. Financial rows remain user-supplied."
        ),
        "rows": [rows_by_id[rid] for rid in ordered_ids],
    }


def load_and_write_defaults(
    xlsx_path: str | Path,
    defaults_path: str | Path,
    *,
    approval_date: str = "2026-12-14",
) -> dict[str, Any]:
    """Load defaults from xlsx and write updated JSON to defaults_path."""
    d_path = Path(defaults_path)
    existing = json.loads(d_path.read_text(encoding="utf-8"))
    updated = build_updated_defaults(xlsx_path, existing, approval_date=approval_date)
    d_path.write_text(json.dumps(updated, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return updated


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Load owner-approved numeric defaults from xlsx into simple_mode_defaults.json."
    )
    parser.add_argument("--xlsx", type=Path, required=True, help="Path to the .xlsx workbook.")
    parser.add_argument("--defaults", type=Path, required=True, help="Path to simple_mode_defaults.json.")
    parser.add_argument("--approval-date", default="2026-12-14", help="Owner approval date (YYYY-MM-DD).")
    args = parser.parse_args(argv)

    updated = load_and_write_defaults(args.xlsx, args.defaults, approval_date=args.approval_date)
    approved = [r["id"] for r in updated["rows"] if r["status"] == "APPROVED"]
    null_rows = [r["id"] for r in updated["rows"] if r["value"] is None]
    print(f"UPDATED: {args.defaults}")
    print(f"APPROVED_COUNT: {len(approved)}")
    print(f"NULL_ROWS: {null_rows}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
