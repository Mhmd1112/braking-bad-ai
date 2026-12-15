"""Loader and validator for project_manifests/simple_mode_defaults.json."""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from engineering.core.validation import EngineeringInputError

VALID_DEFAULT_STATUSES: frozenset[str] = frozenset(
    {"APPROVED", "PENDING_OWNER_APPROVAL", "NEEDS_SOURCE"}
)


@dataclass(frozen=True)
class DefaultRow:
    id: str
    value: Any
    low: Any
    high: Any
    unit: str
    source: str
    status: str

    def __post_init__(self) -> None:
        if not isinstance(self.id, str) or not self.id.strip():
            raise EngineeringInputError("DefaultRow.id must be a non-empty string.")
        if self.status not in VALID_DEFAULT_STATUSES:
            raise EngineeringInputError(
                f"DefaultRow '{self.id}' has invalid status {self.status!r}; "
                f"expected one of {sorted(VALID_DEFAULT_STATUSES)}."
            )

    def is_usable(self, *, allow_pending: bool = False) -> bool:
        if self.status == "NEEDS_SOURCE":
            return False
        if self.status == "PENDING_OWNER_APPROVAL" and not allow_pending:
            return False
        if self.value is None or self.low is None or self.high is None:
            return False
        return True


class DefaultsTable:
    """Read-only collection of DefaultRow entries keyed by id."""

    def __init__(self, rows: tuple[DefaultRow, ...]) -> None:
        self._rows = rows
        self._by_id = {row.id: row for row in rows}

    @property
    def rows(self) -> tuple[DefaultRow, ...]:
        return self._rows

    def get(self, row_id: str) -> DefaultRow | None:
        return self._by_id.get(row_id)

    def check_required(
        self,
        required_ids: tuple[str, ...],
        *,
        allow_pending: bool = False,
    ) -> tuple[tuple[str, ...], tuple[str, ...]]:
        """Return (missing_or_unusable_ids, used_pending_ids)."""
        missing: list[str] = []
        pending_used: list[str] = []
        for rid in required_ids:
            row = self._by_id.get(rid)
            if row is None or not row.is_usable(allow_pending=allow_pending):
                missing.append(rid)
            elif row.status == "PENDING_OWNER_APPROVAL":
                pending_used.append(rid)
        return tuple(missing), tuple(pending_used)


def load_defaults_table(path: str | Path) -> DefaultsTable:
    """Load and validate a SIMPLE-mode defaults JSON file."""
    file_path = Path(path)
    if not file_path.is_file():
        raise FileNotFoundError(f"Defaults file not found: {file_path}")
    try:
        data = json.loads(file_path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise EngineeringInputError(f"Invalid JSON in defaults file {file_path}: {exc.msg}") from None

    raw_rows = data.get("rows")
    if not isinstance(raw_rows, list) or not raw_rows:
        raise EngineeringInputError("Defaults JSON must contain a non-empty 'rows' list.")

    rows: list[DefaultRow] = []
    for idx, item in enumerate(raw_rows):
        if not isinstance(item, dict):
            raise EngineeringInputError(f"rows[{idx}] must be a JSON object.")
        for key in ("id", "value", "low", "high", "unit", "source", "status"):
            if key not in item:
                raise EngineeringInputError(f"rows[{idx}] missing required key '{key}'.")
        rows.append(
            DefaultRow(
                id=str(item["id"]),
                value=item["value"],
                low=item["low"],
                high=item["high"],
                unit=str(item["unit"]),
                source=str(item["source"]),
                status=str(item["status"]),
            )
        )
    return DefaultsTable(tuple(rows))
