"""Typed engineering parameter records."""

from dataclasses import dataclass
from enum import Enum
from typing import Optional

from engineering.core.provenance import Provenance
from engineering.core.units import Quantity


class ParameterStatus(str, Enum):
    MEASURED = "Measured"
    DATASHEET_VERIFIED = "Datasheet Verified"
    USER_SUPPLIED = "User Supplied"
    DERIVED = "Derived"
    APPROVED_DEFAULT = "Approved Default"
    ASSUMED_SCENARIO = "Assumed Scenario"
    UNKNOWN = "Unknown"


@dataclass(frozen=True)
class Parameter:
    name: str
    value: Optional[Quantity]
    provenance: Provenance
    status: ParameterStatus

    def __post_init__(self) -> None:
        if not self.name.strip():
            raise ValueError("Parameter name is required.")
        if self.status is ParameterStatus.UNKNOWN and self.value is not None:
            raise ValueError("Unknown parameters must not carry a value.")
        if self.status is not ParameterStatus.UNKNOWN and self.value is None:
            raise ValueError("A known parameter must carry a value.")

    @property
    def is_user_confirmed(self) -> bool:
        return self.provenance.user_confirmed
