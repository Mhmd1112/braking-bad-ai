"""Plain-language interview session state for SIMPLE mode (no LLM required)."""

from __future__ import annotations

import math
from dataclasses import dataclass, field
from typing import Any

from engineering.core.validation import EngineeringInputError

SLOT_ORDER: tuple[str, ...] = (
    "persons",
    "floors",
    "usage_level",
    "lift_status",
    "electricity_price_per_kwh",
    "system_cost",
)

_UNKNOWN_TOKENS: frozenset[str] = frozenset(
    {
        "unknown", "idk", "i don't know", "dont know", "don't know", "not sure",
        "skip", "none", "لا أعرف", "لا اعرف", "مش عارف", "معرفش", "لا أعلم", "لا اعلم",
        "غير معروف", "تخطي",
    }
)

_USAGE_MAP: dict[str, str] = {
    "low": "low",
    "منخفض": "low",
    "منخفضة": "low",
    "medium": "medium",
    "متوسط": "medium",
    "متوسطة": "medium",
    "high": "high",
    "مرتفع": "high",
    "مرتفعة": "high",
    "عالي": "high",
}

_LIFT_STATUS_MAP: dict[str, str] = {
    "new": "new",
    "جديد": "new",
    "existing": "existing",
    "قائم": "existing",
    "قديم": "existing",
}

_UNSUPPORTED_LIFT_TERMS: tuple[str, ...] = (
    "hydraulic", "هيدروليك", "هيدروليكي", "escalator", "سلم كهربائي",
    "no counterweight", "بدون ثقل", "screw", "pneumatic",
)

_QUESTIONS_EN: dict[str, str] = {
    "persons": "How many people does the elevator carry (e.g. 8)?",
    "floors": "How many floors does the building have (e.g. 6)?",
    "usage_level": "How busy is the elevator: low, medium, or high?",
    "lift_status": "Is this a new or existing traction elevator?",
    "electricity_price_per_kwh": "What is your electricity price per kWh (e.g. 2 EGP)?",
    "system_cost": "Optional: what is the estimated system cost (or say 'I don't know' to skip payback)?",
}

_QUESTIONS_AR: dict[str, str] = {
    "persons": "كم شخصاً يحمل المصعد (مثلاً 8)؟",
    "floors": "كم عدد أدوار المبنى (مثلاً 6)؟",
    "usage_level": "ما مستوى استخدام المصعد: منخفض، متوسط، أم مرتفع؟",
    "lift_status": "هل هذا مصعد جر جديد أم قائم بالفعل؟",
    "electricity_price_per_kwh": "ما سعر الكهرباء لكل كيلوواط ساعة (مثلاً 2 جنيه)؟",
    "system_cost": "اختياري: ما التكلفة التقديرية للنظام (أو اكتب 'لا أعرف' لتخطي فترة الاسترداد)؟",
}


@dataclass
class SlotState:
    status: str = "missing"  # "missing" | "filled" | "unknown"
    value: Any = None


def map_operating_hours_to_usage(hours: float) -> str:
    """Map operating hours/day transparently: <=4 -> low, >4..10 -> medium, >10 -> high."""
    if not math.isfinite(hours) or hours <= 0.0 or hours > 24.0:
        raise EngineeringInputError("operating_hours_per_day must be finite and between 0 and 24.")
    if hours <= 4.0:
        return "low"
    if hours <= 10.0:
        return "medium"
    return "high"


def derive_floors_from_height(building_height_m: float, floor_height_m: float) -> int:
    """Derive integer floor count from building height in meters and floor_height_m."""
    if not math.isfinite(building_height_m) or building_height_m <= 0.0:
        raise EngineeringInputError("building_height_m must be a finite positive number.")
    if not math.isfinite(floor_height_m) or floor_height_m <= 0.0:
        raise EngineeringInputError("floor_height_m must be a finite positive number.")
    floors = max(2, int(round(building_height_m / floor_height_m)))
    if floors > 100:
        raise EngineeringInputError("Derived floors from building_height_m exceeds maximum (100).")
    return floors


@dataclass
class SimpleSession:
    """Tracks the 6 plain-language slots for a SIMPLE-mode interview."""

    currency: str = "EGP"
    slots: dict[str, SlotState] = field(
        default_factory=lambda: {name: SlotState() for name in SLOT_ORDER}
    )
    building_height_m: float | None = None
    operating_hours_per_day: float | None = None
    derived_notes: list[str] = field(default_factory=list)

    def set_building_height(self, raw_value: Any, *, floor_height_m: float = 3.3) -> int:
        try:
            height = float(raw_value)
        except (TypeError, ValueError):
            raise EngineeringInputError("building_height_m must be a positive number.") from None
        floors = derive_floors_from_height(height, floor_height_m)
        self.building_height_m = height
        self.set_slot("floors", floors)
        self.derived_notes.append(
            f"Derived {floors} floors from building height {height:g} m using {floor_height_m:g} m/floor."
        )
        return floors

    def set_operating_hours(self, raw_value: Any) -> str:
        try:
            hours = float(raw_value)
        except (TypeError, ValueError):
            raise EngineeringInputError("operating_hours_per_day must be a number between 0 and 24.") from None
        usage = map_operating_hours_to_usage(hours)
        self.operating_hours_per_day = hours
        self.set_slot("usage_level", usage)
        self.derived_notes.append(
            f"Mapped {hours:g} operating hours/day to '{usage}' usage level."
        )
        return usage

    def set_slot(self, name: str, raw_value: Any) -> None:
        if name not in self.slots:
            raise EngineeringInputError(f"Unknown SIMPLE-mode slot: {name!r}.")

        if isinstance(raw_value, str):
            low = raw_value.strip().lower()
            if any(term in low for term in _UNSUPPORTED_LIFT_TERMS):
                raise EngineeringInputError(
                    "Unsupported lift type: SIMPLE mode supports counterweighted traction elevators only "
                    "(not hydraulic, non-traction, no-counterweight, or escalators)."
                )
            if not low or low in _UNKNOWN_TOKENS:
                if name in {"persons", "floors", "electricity_price_per_kwh"}:
                    raise EngineeringInputError(
                        f"Slot '{name}' is required and cannot be marked unknown."
                    )
                self.slots[name] = SlotState(status="unknown", value=None)
                return

        if name == "persons":
            try:
                val = int(raw_value)
            except (TypeError, ValueError):
                raise EngineeringInputError("persons must be a positive integer.") from None
            if val <= 0 or val > 50:
                raise EngineeringInputError("persons must be between 1 and 50.")
            self.slots[name] = SlotState(status="filled", value=val)
            return

        if name == "floors":
            try:
                val = int(raw_value)
            except (TypeError, ValueError):
                raise EngineeringInputError("floors must be an integer >= 2.") from None
            if val < 2 or val > 100:
                raise EngineeringInputError("floors must be between 2 and 100.")
            self.slots[name] = SlotState(status="filled", value=val)
            return

        if name == "usage_level":
            key = str(raw_value).strip().lower()
            if key not in _USAGE_MAP:
                raise EngineeringInputError("usage_level must be 'low', 'medium', or 'high'.")
            self.slots[name] = SlotState(status="filled", value=_USAGE_MAP[key])
            return

        if name == "lift_status":
            key = str(raw_value).strip().lower()
            if key not in _LIFT_STATUS_MAP:
                raise EngineeringInputError("lift_status must be 'new' or 'existing'.")
            self.slots[name] = SlotState(status="filled", value=_LIFT_STATUS_MAP[key])
            return

        if name == "electricity_price_per_kwh":
            if isinstance(raw_value, str):
                parts = raw_value.strip().split()
                num_str = parts[0]
                if len(parts) >= 2:
                    self.currency = parts[1]
                raw_num: Any = num_str
            else:
                raw_num = raw_value
            try:
                val = float(raw_num)
            except (TypeError, ValueError):
                raise EngineeringInputError("electricity_price_per_kwh must be a number >= 0.") from None
            if not math.isfinite(val) or val < 0.0:
                raise EngineeringInputError("electricity_price_per_kwh must be finite and >= 0.")
            self.slots[name] = SlotState(status="filled", value=val)
            return

        if name == "system_cost":
            if raw_value is None:
                self.slots[name] = SlotState(status="unknown", value=None)
                return
            try:
                val = float(raw_value)
            except (TypeError, ValueError):
                raise EngineeringInputError("system_cost must be a positive number or unknown.") from None
            if not math.isfinite(val) or val <= 0.0:
                raise EngineeringInputError("system_cost must be finite and > 0.")
            self.slots[name] = SlotState(status="filled", value=val)
            return

    def next_question(self, *, language: str = "en") -> tuple[str, str] | None:
        """Return (slot_name, plain_question) for the next missing slot, or None when ready."""
        q_map = _QUESTIONS_AR if language == "ar" else _QUESTIONS_EN
        for name in SLOT_ORDER:
            if self.slots[name].status == "missing":
                return name, q_map[name]
        return None

    def is_ready(self) -> bool:
        return self.next_question() is None
