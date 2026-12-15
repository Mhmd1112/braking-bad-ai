"""Evidence/provenance records shared by calculations and scenarios."""

from dataclasses import dataclass
from typing import Optional

from engineering.core.units import Quantity


@dataclass(frozen=True)
class Provenance:
    source: str
    note: str = ""
    user_confirmed: bool = False
    uncertainty: Optional[Quantity] = None
