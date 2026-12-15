"""Bilingual (English / Arabic) formatter for EXPERT-mode results."""

from __future__ import annotations

from engineering.chatbot.expert.engine import ExpertAnalysisResult


def format_expert_report(result: ExpertAnalysisResult, *, language: str = "en") -> str:
    """Format a short summary followed by a transparent 'How we calculated' block."""
    inp = result.inputs
    cur = inp.currency

    if language == "ar":
        summary = [
            "ملخص التحليل الهندسي (وضع EXPERT — مدخلات المستخدم):",
            f"- متوسط التوليد الإجمالي الموزون للرحلة: {result.weighted_mean_gross_wh:.4f} Wh/trip",
            f"- الطاقة المتولدة الإجمالية سنوياً: {result.annual_gross_kwh:.3f} kWh/year",
            f"- الطاقة المخزنة سنوياً: {result.annual_stored_kwh:.3f} kWh/year",
            f"- الطاقة المرجعة/المستفادة سنوياً: {result.annual_returned_kwh:.3f} kWh/year",
        ]
        if result.annual_money_saved is not None:
            summary.append(f"- الوفر المالي السنوي التقديري: {result.annual_money_saved:.2f} {cur}/year")
        if result.simple_payback_years is not None:
            summary.append(f"- فترة الاسترداد البسيطة: {result.simple_payback_years:.2f} years")
        elif inp.system_cost is not None:
            summary.append("- فترة الاسترداد البسيطة: غير متاحة (يلزم إدخال سعر الكهرباء ومردود موجب).")

        summary.extend([
            f"- تصنيف الدليل: `{result.evidence_class}` (المدخلات: `User Supplied` — ليست `Measured` ولا `Datasheet Verified`).",
            f"- الحدود: `{result.boundary}`",
            "- ملاحظة: هذه ليست دراسة جدوى رسمية؛ يلزم مراجعة مهندس مصاعد مؤهل والمورد قبل الشراء أو التركيب.",
            "",
            "كيف تم الحساب (How we calculated):",
            f"- المدخلات: Q={inp.rated_payload_kg} kg، mc={inp.empty_car_mass_kg} kg، beta={inp.balance_factor}، v={inp.rated_speed_m_s} m/s، t_accel={inp.accel_time_s} s، d_cruise={inp.cruise_distance_m} m، eta_shaft={inp.shaft_efficiency}، eta_regen={inp.regen_efficiency}، g={inp.gravity_m_s2} m/s^2.",
            f"- التشغيل والتخزين: trips/day={inp.trips_per_day}، days/year={inp.days_per_year}، charge_eff={inp.storage_charge_efficiency}، discharge_eff={inp.storage_discharge_efficiency}، load_mix={len(inp.load_mix)} cases.",
            "- المعادلات: لكل حالة عبر `g180_t3_report_model.compute_trip_gross_regen` (Eqs. 86-95)؛ المتوسط = sum(E_i * w_i)؛ السنوي الإجمالي = mean * trips * days / 1000؛ المخزن = gross * charge_eff؛ المرجع = stored * discharge_eff؛ الوفر المالي = returned * price؛ الاسترداد = cost / annual_money_saved.",
            "- المصدر البرمجي: `engineering/case_study/g180_t3_report_model.py` (Eqs. 86-95) و`engineering/chatbot/expert/engine.py` (section expert).",
        ])
        return "\n".join(summary)

    summary = [
        "EXPERT Mode Engineering Summary (User-Supplied Inputs):",
        f"- Weighted mean gross regeneration: {result.weighted_mean_gross_wh:.4f} Wh/trip",
        f"- Annual gross regenerated energy: {result.annual_gross_kwh:.3f} kWh/year",
        f"- Annual stored energy: {result.annual_stored_kwh:.3f} kWh/year",
        f"- Annual returned/usable energy: {result.annual_returned_kwh:.3f} kWh/year",
    ]
    if result.annual_money_saved is not None:
        summary.append(f"- Estimated annual money saved: {result.annual_money_saved:.2f} {cur}/year")
    if result.simple_payback_years is not None:
        summary.append(f"- Simple payback: {result.simple_payback_years:.2f} years")
    elif inp.system_cost is not None:
        summary.append("- Simple payback: not computed (requires positive annual money saved).")

    summary.extend([
        f"- Evidence class: `{result.evidence_class}` (inputs: `User Supplied`; NOT `Measured` or `Datasheet Verified`).",
        f"- Boundary: `{result.boundary}`",
        "- Disclaimer: This is not a formal feasibility study; qualified elevator engineering and OEM review are required before buying or installing.",
        "",
        "How we calculated:",
        f"- Mechanical/trip inputs: Q={inp.rated_payload_kg} kg, mc={inp.empty_car_mass_kg} kg, beta={inp.balance_factor}, v={inp.rated_speed_m_s} m/s, t_accel={inp.accel_time_s} s, d_cruise={inp.cruise_distance_m} m, eta_shaft={inp.shaft_efficiency}, eta_regen={inp.regen_efficiency}, g={inp.gravity_m_s2} m/s^2.",
        f"- Traffic & storage inputs: trips/day={inp.trips_per_day}, days/year={inp.days_per_year}, charge_eff={inp.storage_charge_efficiency}, discharge_eff={inp.storage_discharge_efficiency}, load_mix={len(inp.load_mix)} cases.",
        "- Formulas: per-case gross Wh via `g180_t3_report_model.compute_trip_gross_regen` (Eqs. 86-95); weighted_mean = sum(E_i * w_i); annual_gross_kwh = weighted_mean * trips_per_day * days_per_year / 1000; annual_stored_kwh = annual_gross_kwh * charge_eff; annual_returned_kwh = annual_stored_kwh * discharge_eff; annual_money_saved = annual_returned_kwh * price; simple_payback = system_cost / annual_money_saved.",
        "- Code reference: `engineering/case_study/g180_t3_report_model.py` (Eqs. 86-95) & `engineering/chatbot/expert/engine.py` (section expert).",
    ])
    return "\n".join(summary)
