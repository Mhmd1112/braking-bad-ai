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
        if not isinstance(self.name, str) or not self.name.strip():
            raise ValueError("Parameter name is required.")
        if not isinstance(self.provenance, Provenance):
            raise ValueError("Parameter provenance is required.")
        if not isinstance(self.status, ParameterStatus):
            raise ValueError("status must be a ParameterStatus.")
        if self.value is not None and not isinstance(self.value, Quantity):
            raise ValueError("Known parameter value must be a normalized Quantity.")
        if self.status is ParameterStatus.UNKNOWN and self.value is not None:
            raise ValueError("Unknown parameters must not carry a value.")
        if self.status is not ParameterStatus.UNKNOWN and self.value is None:
            raise ValueError("A known parameter must carry a value.")
        uncertainty = self.provenance.uncertainty
        if self.status is ParameterStatus.UNKNOWN and uncertainty is not None:
            raise ValueError("Unknown parameters cannot carry an uncertainty value.")
        if uncertainty is not None and self.value is not None:
            if uncertainty.dimension != self.value.dimension:
                raise ValueError(
                    "Parameter uncertainty dimension must match the parameter value."
                )

    @property
    def is_user_confirmed(self) -> bool:
        return self.provenance.user_confirmed
