"""Interactive and single-turn CLI for the Elevator AI Chatbot Prototype & Expert Mode."""

from __future__ import annotations

import argparse
import math
import sys
from collections.abc import Callable, Mapping, Sequence
from pathlib import Path

from engineering.chatbot.expert.engine import (
    ExpertInputs,
    LoadMixEntry,
    load_expert_inputs_json,
)
from engineering.chatbot.gemini_provider import GeminiConfigError, GeminiProvider
from engineering.chatbot.knowledge import KnowledgeBase
from engineering.chatbot.orchestrator import ChatbotOrchestrator
from engineering.chatbot.provider import LLMProvider, MockProvider
from engineering.core.validation import EngineeringInputError


def build_default_orchestrator(
    project_root: str | Path | None = None,
    *,
    provider_name: str = "mock",
    env: Mapping[str, str] | None = None,
    debug_provider: bool = False,
) -> ChatbotOrchestrator:
    root = Path(project_root) if project_root is not None else Path(__file__).resolve().parents[2]
    kb = KnowledgeBase(root)
    provider: LLMProvider
    if provider_name == "mock":
        provider = MockProvider()
    elif provider_name == "gemini":
        provider = GeminiProvider(env=env, debug_provider=debug_provider)
    else:
        raise ValueError(f"Unsupported provider: {provider_name!r}")
    return ChatbotOrchestrator(kb, provider)


def _prompt_float(
    prompt_en: str,
    prompt_ar: str,
    *,
    language: str,
    input_fn: Callable[[str], str],
    print_fn: Callable[[str], None],
    validator: Callable[[float], None],
    optional: bool = False,
) -> float | None:
    prompt = prompt_ar if language == "ar" else prompt_en
    while True:
        raw = input_fn(prompt).strip()
        if optional and not raw:
            return None
        try:
            val = float(raw)
            validator(val)
            return val
        except (ValueError, EngineeringInputError) as exc:
            err_prefix = "قيمة غير صالحة" if language == "ar" else "Invalid value"
            print_fn(f"{err_prefix}: {exc}")


def _parse_load_mix(raw: str) -> tuple[LoadMixEntry, ...]:
    if not raw.strip():
        raise EngineeringInputError("load_mix cannot be empty.")
    entries: list[LoadMixEntry] = []
    for part in raw.split(","):
        pieces = [p.strip() for p in part.strip().split(":")]
        if len(pieces) != 3:
            raise EngineeringInputError(
                "Each load_mix entry must use 'load_fraction:direction:weight' (e.g. '0:up:0.5, 1:down:0.5')."
            )
        entries.append(
            LoadMixEntry(
                load_fraction=float(pieces[0]),
                direction=pieces[1],
                weight=float(pieces[2]),
            )
        )
    total = sum(e.weight for e in entries)
    if not math.isclose(total, 1.0, rel_tol=0.0, abs_tol=1e-6):
        raise EngineeringInputError(f"load_mix weights must sum to 1.0 (got {total:.6f}).")
    return tuple(entries)


def collect_expert_inputs_interactive(
    *,
    language: str = "en",
    input_fn: Callable[[str], str] = input,
    print_fn: Callable[[str], None] = print,
) -> ExpertInputs:
    """Guided one-question-at-a-time EXPERT input collection with validation & re-ask."""
    lang = "ar" if language == "ar" else "en"

    def pos(name: str) -> Callable[[float], None]:
        def _check(v: float) -> None:
            if not math.isfinite(v) or v <= 0.0:
                raise EngineeringInputError(f"{name} must be > 0.")
        return _check

    def nonneg(name: str) -> Callable[[float], None]:
        def _check(v: float) -> None:
            if not math.isfinite(v) or v < 0.0:
                raise EngineeringInputError(f"{name} must be >= 0.")
        return _check

    def unit_closed(name: str) -> Callable[[float], None]:
        def _check(v: float) -> None:
            if not math.isfinite(v) or v < 0.0 or v > 1.0:
                raise EngineeringInputError(f"{name} must be within [0, 1].")
        return _check

    def unit_open(name: str) -> Callable[[float], None]:
        def _check(v: float) -> None:
            if not math.isfinite(v) or v <= 0.0 or v > 1.0:
                raise EngineeringInputError(f"{name} must be within (0, 1].")
        return _check

    def days_check(v: float) -> None:
        if not math.isfinite(v) or v <= 0.0 or v > 366.0:
            raise EngineeringInputError("days_per_year must be within (0, 366].")

    payload_kg = _prompt_float(
        "Rated payload (kg): ", "الحمولة المقننة (kg): ",
        language=lang, input_fn=input_fn, print_fn=print_fn, validator=pos("rated_payload_kg"),
    )
    empty_car_kg = _prompt_float(
        "Empty car mass (kg): ", "كتلة الكابينة الفارغة (kg): ",
        language=lang, input_fn=input_fn, print_fn=print_fn, validator=pos("empty_car_mass_kg"),
    )
    balance_factor = _prompt_float(
        "Counterweight balance factor [0-1]: ", "معامل توازن ثقل الموازنة [0-1]: ",
        language=lang, input_fn=input_fn, print_fn=print_fn, validator=unit_closed("balance_factor"),
    )
    speed_m_s = _prompt_float(
        "Rated speed (m/s): ", "السرعة المقننة (m/s): ",
        language=lang, input_fn=input_fn, print_fn=print_fn, validator=pos("rated_speed_m_s"),
    )
    accel_time_s = _prompt_float(
        "Acceleration time (s): ", "زمن التسارع (s): ",
        language=lang, input_fn=input_fn, print_fn=print_fn, validator=pos("accel_time_s"),
    )
    cruise_dist_m = _prompt_float(
        "Cruise distance (m): ", "مسافة السرعة الثابتة (m): ",
        language=lang, input_fn=input_fn, print_fn=print_fn, validator=nonneg("cruise_distance_m"),
    )
    shaft_eff = _prompt_float(
        "Shaft efficiency (0-1]: ", "كفاءة العمود/البئر (0-1]: ",
        language=lang, input_fn=input_fn, print_fn=print_fn, validator=unit_open("shaft_efficiency"),
    )
    regen_eff = _prompt_float(
        "Motor/drive regeneration efficiency (0-1]: ", "كفاءة الاسترجاع للمحرك/المغير (0-1]: ",
        language=lang, input_fn=input_fn, print_fn=print_fn, validator=unit_open("regen_efficiency"),
    )
    gravity_m_s2 = _prompt_float(
        "Gravity g (m/s^2, e.g. 9.81): ", "عجلة الجاذبية g (m/s^2، مثل 9.81): ",
        language=lang, input_fn=input_fn, print_fn=print_fn, validator=pos("gravity_m_s2"),
    )

    mix_prompt = (
        "خليط الأحمال (fraction:direction:weight مفصولة بفاصلة، مثل 0:up:0.5, 1:down:0.5): "
        if lang == "ar"
        else "Load mix (fraction:direction:weight comma-separated, e.g. 0:up:0.5, 1:down:0.5): "
    )
    while True:
        try:
            load_mix = _parse_load_mix(input_fn(mix_prompt))
            break
        except (ValueError, EngineeringInputError) as exc:
            err_prefix = "قيمة غير صالحة" if lang == "ar" else "Invalid value"
            print_fn(f"{err_prefix}: {exc}")

    trips_per_day = _prompt_float(
        "Trips per day: ", "عدد الرحلات يومياً: ",
        language=lang, input_fn=input_fn, print_fn=print_fn, validator=pos("trips_per_day"),
    )
    days_per_year = _prompt_float(
        "Operating days per year (0-366]: ", "أيام التشغيل سنوياً (0-366]: ",
        language=lang, input_fn=input_fn, print_fn=print_fn, validator=days_check,
    )
    charge_eff = _prompt_float(
        "Storage charge path efficiency (0-1]: ", "كفاءة مسار الشحن للتخزين (0-1]: ",
        language=lang, input_fn=input_fn, print_fn=print_fn, validator=unit_open("storage_charge_efficiency"),
    )
    discharge_eff = _prompt_float(
        "Storage discharge path efficiency (0-1]: ", "كفاءة مسار التفريغ من التخزين (0-1]: ",
        language=lang, input_fn=input_fn, print_fn=print_fn, validator=unit_open("storage_discharge_efficiency"),
    )
    price = _prompt_float(
        "Optional electricity price per kWh (press Enter to skip): ",
        "سعر الكهرباء لكل kWh (اختياري — اضغط Enter للتخطي): ",
        language=lang, input_fn=input_fn, print_fn=print_fn, validator=nonneg("electricity_price_per_kwh"),
        optional=True,
    )
    currency = "EGP"
    if price is not None:
        cur_prompt = "العملة (مثل EGP): " if lang == "ar" else "Currency (e.g. EGP): "
        raw_cur = input_fn(cur_prompt).strip()
        if raw_cur:
            currency = raw_cur

    cost = _prompt_float(
        "Optional system cost (press Enter to skip): ",
        "تكلفة النظام (اختياري — اضغط Enter للتخطي): ",
        language=lang, input_fn=input_fn, print_fn=print_fn, validator=pos("system_cost"),
        optional=True,
    )

    assert payload_kg is not None and empty_car_kg is not None and balance_factor is not None
    assert speed_m_s is not None and accel_time_s is not None and cruise_dist_m is not None
    assert shaft_eff is not None and regen_eff is not None and gravity_m_s2 is not None
    assert trips_per_day is not None and days_per_year is not None
    assert charge_eff is not None and discharge_eff is not None

    return ExpertInputs(
        rated_payload_kg=payload_kg,
        empty_car_mass_kg=empty_car_kg,
        balance_factor=balance_factor,
        rated_speed_m_s=speed_m_s,
        accel_time_s=accel_time_s,
        cruise_distance_m=cruise_dist_m,
        shaft_efficiency=shaft_eff,
        regen_efficiency=regen_eff,
        gravity_m_s2=gravity_m_s2,
        load_mix=load_mix,
        trips_per_day=trips_per_day,
        days_per_year=days_per_year,
        storage_charge_efficiency=charge_eff,
        storage_discharge_efficiency=discharge_eff,
        electricity_price_per_kwh=price,
        currency=currency,
        system_cost=cost,
    )


def main(
    argv: Sequence[str] | None = None,
    *,
    env: Mapping[str, str] | None = None,
    input_fn: Callable[[str], str] = input,
    print_fn: Callable[[str], None] = print,
) -> int:
    parser = argparse.ArgumentParser(
        prog="python -m engineering.chatbot",
        description="Elevator AI (default mode: prototype; default provider: mock).",
    )
    parser.add_argument(
        "--project-root",
        type=Path,
        default=Path(__file__).resolve().parents[2],
        help="Repository root containing project_manifests/.",
    )
    parser.add_argument(
        "--mode",
        choices=("prototype", "expert"),
        default="prototype",
        help="Chatbot mode (default: prototype).",
    )
    parser.add_argument(
        "--expert-inputs",
        type=Path,
        default=None,
        help="Path to ExpertInputs JSON file (used with --mode expert).",
    )
    parser.add_argument(
        "--lang",
        choices=("en", "ar"),
        default="en",
        help="Language for EXPERT mode prompts and output (default: en).",
    )
    parser.add_argument(
        "--provider",
        choices=("mock", "gemini"),
        default="mock",
        help="LLM provider backend (default: mock).",
    )
    parser.add_argument(
        "--debug-provider",
        action="store_true",
        default=False,
        help="Print safe provider diagnostics (model, URL path without query, request body keys only; never headers or keys).",
    )
    parser.add_argument(
        "--question",
        "-q",
        type=str,
        default=None,
        help="Run a single question non-interactively in prototype mode and exit.",
    )
    args = parser.parse_args(argv)

    try:
        orch = build_default_orchestrator(
            args.project_root,
            provider_name=args.provider,
            env=env,
            debug_provider=args.debug_provider,
        )
    except GeminiConfigError as exc:
        print(f"Configuration error: {exc}", file=sys.stderr)
        return 1

    if args.mode == "expert":
        try:
            if args.expert_inputs is not None:
                expert_inputs = load_expert_inputs_json(args.expert_inputs)
            else:
                expert_inputs = collect_expert_inputs_interactive(
                    language=args.lang,
                    input_fn=input_fn,
                    print_fn=print_fn,
                )
        except (FileNotFoundError, EngineeringInputError, ValueError) as exc:
            print(f"Expert input error: {exc}", file=sys.stderr)
            return 1

        result = orch.run_expert(expert_inputs, language=args.lang)
        print_fn(result.answer)
        return 0

    # PROTOTYPE mode (default — unchanged)
    if args.question is not None:
        result = orch.ask(args.question)
        print_fn(result.answer)
        return 0

    print_fn(f"Elevator AI Prototype (G-180 T3 case study only | provider={args.provider})")
    print_fn("Type your question in English or Arabic. Type 'exit' or 'quit' to stop.")
    while True:
        try:
            user_text = input_fn("\n> ").strip()
        except EOFError:
            break
        if not user_text:
            continue
        if user_text.lower() in {"exit", "quit", "/exit", "/quit"}:
            break
        result = orch.ask(user_text)
        print_fn(result.answer)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
