"""Deterministic SIMPLE-mode range engine reusing EXPERT mode (no LLM).

Never invents numbers: if any required default row is null or NEEDS_SOURCE
(or PENDING_OWNER_APPROVAL when allow_pending=False), returns
status="defaults_missing" and computes nothing.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from engineering.chatbot.expert.engine import (
    ExpertInputs,
    LoadMixEntry,
    compute_expert_analysis,
)
from engineering.chatbot.simple.defaults import DefaultsTable
from engineering.chatbot.simple.session import SimpleSession
from engineering.core.validation import EngineeringInputError

CAVEAT_EN = (
    "This is an approximate estimate based on typical values—not a real measurement—"
    "and you can change any value to recalculate."
)
CAVEAT_AR = (
    "هذا تقدير تقريبي يعتمد على قيم نموذجية وليس قياساً حقيقياً، "
    "ويمكنك تعديل أي قيمة لإعادة الحساب."
)
PENDING_NOTE_EN = "typical value, not yet approved by the owner"
PENDING_NOTE_AR = "قيمة نموذجية غير معتمدة بعد من المالك"


@dataclass(frozen=True)
class ProvenanceEntry:
    parameter: str
    value_display: str
    source: str
    status_label: str


@dataclass(frozen=True)
class SimpleAnalysisResult:
    status: str  # "ok" | "defaults_missing" | "incomplete_session"
    missing_default_ids: tuple[str, ...] = ()
    pending_default_ids: tuple[str, ...] = ()
    annual_gross_kwh_range: tuple[float, float] | None = None
    annual_usable_kwh_range: tuple[float, float] | None = None
    annual_money_saved_range: tuple[float, float] | None = None
    payback_years_range: tuple[float, float] | None = None
    currency: str = "EGP"
    how_calculated: tuple[ProvenanceEntry, ...] = ()
    used_pending_defaults: bool = False


def _build_load_mix(raw_mix: Any) -> tuple[LoadMixEntry, ...]:
    if not isinstance(raw_mix, list) or not raw_mix:
        raise EngineeringInputError("Default load_mix must be a non-empty list.")
    return tuple(
        LoadMixEntry(
            load_fraction=float(item["load_fraction"]),
            direction=str(item["direction"]),
            weight=float(item["weight"]),
        )
        for item in raw_mix
    )


def compute_simple_analysis(
    session: SimpleSession,
    defaults: DefaultsTable,
    *,
    allow_pending: bool = False,
) -> SimpleAnalysisResult:
    """Compute a low-high RANGE using ExpertInputs and the approved defaults table."""
    if not session.is_ready():
        return SimpleAnalysisResult(status="incomplete_session")

    usage_slot = session.slots["usage_level"]
    usage = usage_slot.value if usage_slot.status == "filled" else "medium"
    trips_row_id = f"trips_per_day_{usage}"

    frac_row = defaults.get("average_trip_floors_fraction")
    dist_row = defaults.get("average_trip_distance_m")
    if frac_row is not None and frac_row.is_usable(allow_pending=allow_pending):
        trip_row_id = "average_trip_floors_fraction"
    elif dist_row is not None and dist_row.is_usable(allow_pending=allow_pending):
        trip_row_id = "average_trip_distance_m"
    else:
        trip_row_id = "average_trip_floors_fraction"

    required_ids: tuple[str, ...] = (
        "rated_load_kg_per_person",
        "empty_car_mass_ratio_to_payload",
        "balance_factor",
        "rated_speed_m_s",
        "accel_time_s",
        "floor_height_m",
        trip_row_id,
        trips_row_id,
        "days_per_year",
        "load_mix",
        "shaft_efficiency",
        "regen_efficiency",
        "storage_charge_efficiency",
        "storage_discharge_efficiency",
        "gravity_m_s2",
    )

    missing, pending_used = defaults.check_required(required_ids, allow_pending=allow_pending)
    if missing:
        return SimpleAnalysisResult(
            status="defaults_missing",
            missing_default_ids=missing,
            pending_default_ids=pending_used,
        )

    persons = int(session.slots["persons"].value)
    floors = int(session.slots["floors"].value)
    price = float(session.slots["electricity_price_per_kwh"].value)
    cost_slot = session.slots["system_cost"]
    cost = float(cost_slot.value) if cost_slot.status == "filled" else None

    def row(rid: str):
        r = defaults.get(rid)
        assert r is not None
        return r

    # Build LOW-saving bound and HIGH-saving bound ExpertInputs
    def build_bound(bound: str) -> ExpertInputs:
        # bound == "low" uses lower-bound saving inputs; "high" uses upper-bound saving inputs
        kg_per_p = float(getattr(row("rated_load_kg_per_person"), bound))
        payload = persons * kg_per_p
        mc_ratio = float(getattr(row("empty_car_mass_ratio_to_payload"), bound))
        empty_car = payload * mc_ratio
        # Balance factor: keep value or bound
        balance = float(getattr(row("balance_factor"), bound))
        speed = float(getattr(row("rated_speed_m_s"), bound))
        accel_t = float(getattr(row("accel_time_s"), bound))
        floor_h = float(getattr(row("floor_height_m"), bound))
        max_travel = max(0.0, (floors - 1) * floor_h)
        if trip_row_id == "average_trip_distance_m":
            trip_dist = float(getattr(row("average_trip_distance_m"), bound))
            total_trip = min(max_travel, max(0.0, trip_dist))
        else:
            avg_frac = float(getattr(row("average_trip_floors_fraction"), bound))
            total_trip = max(0.0, max_travel * avg_frac)
        ramp_dist = speed * accel_t  # 2 * (0.5 * v * t_accel)
        cruise_dist = max(0.0, total_trip - ramp_dist)
        shaft_eff = float(getattr(row("shaft_efficiency"), bound))
        regen_eff = float(getattr(row("regen_efficiency"), bound))
        g_val = float(getattr(row("gravity_m_s2"), bound))
        mix = _build_load_mix(getattr(row("load_mix"), bound))
        trips = float(getattr(row(trips_row_id), bound))
        days = float(getattr(row("days_per_year"), bound))
        ch_eff = float(getattr(row("storage_charge_efficiency"), bound))
        dis_eff = float(getattr(row("storage_discharge_efficiency"), bound))

        return ExpertInputs(
            rated_payload_kg=payload,
            empty_car_mass_kg=empty_car,
            balance_factor=balance,
            rated_speed_m_s=speed,
            accel_time_s=accel_t,
            cruise_distance_m=cruise_dist,
            shaft_efficiency=shaft_eff,
            regen_efficiency=regen_eff,
            gravity_m_s2=g_val,
            load_mix=mix,
            trips_per_day=trips,
            days_per_year=days,
            storage_charge_efficiency=ch_eff,
            storage_discharge_efficiency=dis_eff,
            electricity_price_per_kwh=price,
            currency=session.currency,
            system_cost=cost,
        )

    low_res = compute_expert_analysis(build_bound("low"))
    high_res = compute_expert_analysis(build_bound("high"))

    gross_range = (
        min(low_res.annual_gross_kwh, high_res.annual_gross_kwh),
        max(low_res.annual_gross_kwh, high_res.annual_gross_kwh),
    )
    usable_range = (
        min(low_res.annual_returned_kwh, high_res.annual_returned_kwh),
        max(low_res.annual_returned_kwh, high_res.annual_returned_kwh),
    )
    money_low = usable_range[0] * price
    money_high = usable_range[1] * price
    money_range = (money_low, money_high)

    payback_range: tuple[float, float] | None = None
    if cost is not None and money_low > 0.0 and money_high > 0.0:
        payback_range = (cost / money_high, cost / money_low)

    # Build transparent "How we calculated" list
    how_entries: list[ProvenanceEntry] = [
        ProvenanceEntry("persons", str(persons), "user answer", "user supplied"),
        ProvenanceEntry(
            "floors",
            str(floors)
            if session.building_height_m is None
            else f"{floors} (from {session.building_height_m:g} m height)",
            "user answer"
            if session.building_height_m is None
            else "derived from building_height_m / floor_height_m",
            "user supplied" if session.building_height_m is None else "derived",
        ),
        ProvenanceEntry(
            "usage_level",
            usage
            if session.operating_hours_per_day is None
            else f"{usage} (from {session.operating_hours_per_day:g} h/day)",
            "derived from operating_hours_per_day"
            if session.operating_hours_per_day is not None
            else ("user answer" if usage_slot.status == "filled" else "typical fallback (medium)"),
            "derived"
            if session.operating_hours_per_day is not None
            else ("user supplied" if usage_slot.status == "filled" else "approximate value"),
        ),
        ProvenanceEntry(
            "electricity_price_per_kwh",
            f"{price} {session.currency}/kWh",
            "user answer",
            "user supplied",
        ),
    ]
    if cost is not None:
        how_entries.append(
            ProvenanceEntry("system_cost", f"{cost} {session.currency}", "user answer", "user supplied")
        )

    for rid in required_ids:
        r = row(rid)
        if r.status == "PENDING_OWNER_APPROVAL":
            lbl = PENDING_NOTE_EN
        else:
            lbl = "approximate value"
        val_disp = (
            f"{r.low} to {r.high} {r.unit}"
            if r.low != r.high and not isinstance(r.low, list)
            else (f"{len(r.value)} cases" if isinstance(r.value, list) else f"{r.value} {r.unit}")
        )
        how_entries.append(ProvenanceEntry(rid, val_disp, r.source, lbl))

    return SimpleAnalysisResult(
        status="ok",
        missing_default_ids=(),
        pending_default_ids=pending_used,
        annual_gross_kwh_range=gross_range,
        annual_usable_kwh_range=usable_range,
        annual_money_saved_range=money_range,
        payback_years_range=payback_range,
        currency=session.currency,
        how_calculated=tuple(how_entries),
        used_pending_defaults=bool(pending_used),
    )


def format_simple_report(result: SimpleAnalysisResult, *, language: str = "en") -> str:
    """Format a plain, jargon-free SIMPLE-mode answer with range, caveat, and provenance."""
    if result.status == "defaults_missing":
        missing_str = ", ".join(result.missing_default_ids)
        if language == "ar":
            return (
                f"لا يمكن إجراء الحساب التقديري حالياً لأن القيم النموذجية التالية تفتقر إلى مصدر معتمد ({missing_str}). "
                "يرجى توفير المصادر المعتمدة أولاً."
            )
        return (
            f"Cannot compute an estimate yet because these default values still need an approved source: "
            f"{missing_str}."
        )

    if result.status != "ok":
        return (
            "يرجى استكمال الأسئلة المطلوبة أولاً."
            if language == "ar"
            else "Please finish answering the required questions first."
        )

    assert result.annual_gross_kwh_range is not None
    assert result.annual_usable_kwh_range is not None
    assert result.annual_money_saved_range is not None

    g_lo, g_hi = result.annual_gross_kwh_range
    u_lo, u_hi = result.annual_usable_kwh_range
    m_lo, m_hi = result.annual_money_saved_range
    cur = result.currency

    if language == "ar":
        lines = [
            "التقدير التقريبي لتوفير الطاقة:",
            f"- الطاقة المسترجعة السنوية: تقريباً من {g_lo:.1f} إلى {g_hi:.1f} kWh/year",
            f"- الطاقة القابلة للاستخدام (بعد فواقد التخزين): تقريباً من {u_lo:.1f} إلى {u_hi:.1f} kWh/year",
            f"- الوفر المالي السنوي: تقريباً من {m_lo:.0f} إلى {m_hi:.0f} {cur}/year",
        ]
        if result.payback_years_range is not None:
            p_lo, p_hi = result.payback_years_range
            lines.append(f"- فترة الاسترداد التقريبية: من {p_lo:.1f} إلى {p_hi:.1f} سنوات")
        else:
            lines.append("- فترة الاسترداد: أدخل تكلفة النظام من المورد لحسابها.")
        if result.used_pending_defaults:
            lines.append(f"- ملاحظة الاعتماد: يحتوي هذا التقدير على ({PENDING_NOTE_AR}).")
        lines.append(CAVEAT_AR)
        lines.append("هذه ليست دراسة جدوى رسمية؛ يلزم استشارة مهندس مصاعد ومورد مختص قبل الشراء.")
        lines.append("")
        lines.append("كيف تم الحساب:")
        for e in result.how_calculated:
            lines.append(f"- {e.parameter}: {e.value_display} ({e.status_label} — المصدر: {e.source})")
        return "\n".join(lines)

    lines = [
        "Approximate Energy-Saving Estimate:",
        f"- Annual energy generated: roughly {g_lo:.1f} to {g_hi:.1f} kWh/year",
        f"- Annual usable energy after storage losses: roughly {u_lo:.1f} to {u_hi:.1f} kWh/year",
        f"- Annual money saved: roughly {m_lo:.0f} to {m_hi:.0f} {cur}/year",
    ]
    if result.payback_years_range is not None:
        p_lo, p_hi = result.payback_years_range
        lines.append(f"- Estimated payback: roughly {p_lo:.1f} to {p_hi:.1f} years")
    else:
        lines.append("- Payback: add a supplier system cost quote to estimate payback.")
    if result.used_pending_defaults:
        lines.append(f"- Approval note: includes at least one {PENDING_NOTE_EN}.")
    lines.append(CAVEAT_EN)
    lines.append("This is not a formal feasibility study; consult a qualified elevator engineer and supplier before buying.")
    lines.append("")
    lines.append("How we calculated:")
    for e in result.how_calculated:
        lines.append(f"- {e.parameter}: {e.value_display} ({e.status_label} — source: {e.source})")
    return "\n".join(lines)
