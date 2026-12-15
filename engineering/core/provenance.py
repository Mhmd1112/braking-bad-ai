"""Evidence/provenance records shared by calculations and scenarios."""

from dataclasses import dataclass
import math
from typing import Optional

from engineering.core.units import Quantity


@dataclass(frozen=True)
class Provenance:
    source: str
    note: str = ""
    user_confirmed: bool = False
    uncertainty: Optional[Quantity] = None

    def __post_init__(self) -> None:
        if not isinstance(self.source, str) or not self.source.strip():
            raise ValueError("Provenance source is required; identify the actual origin.")
        if not isinstance(self.note, str):
            raise ValueError("Provenance note must be text.")
        if not isinstance(self.user_confirmed, bool):
            raise ValueError("user_confirmed must be bool.")
        if self.uncertainty is not None:
            if not isinstance(self.uncertainty, Quantity):
                raise ValueError("uncertainty must be a normalized Quantity.")
            if self.uncertainty.si_value < 0 or not math.isfinite(self.uncertainty.si_value):
                raise ValueError("Uncertainty must be finite and non-negative.")
