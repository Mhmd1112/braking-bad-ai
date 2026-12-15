"""Scenario storage/comparison with input provenance retained."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from engineering.core.parameters import Parameter


@dataclass
class Scenario:
    name: str
    description: str = ""
    inputs: dict[str, Parameter] = field(default_factory=dict)
    assumptions: list[str] = field(default_factory=list)
    results: dict[str, Any] = field(default_factory=dict)

    def __post_init__(self) -> None:
        if not self.name.strip():
            raise ValueError("Scenario name is required.")
        if not self.assumptions:
            self.assumptions.append("Hypothetical scenario; not a measured result.")

    def add_input(self, parameter: Parameter) -> None:
        self.inputs[parameter.name] = parameter

    def record_result(self, name: str, value: Any, unit: str, equation: str) -> None:
        self.results[name] = {
            "value": value, "unit": unit, "equation": equation,
            "classification": "scenario calculation",
        }


class ScenarioManager:
    def __init__(self) -> None:
        self._scenarios: dict[str, Scenario] = {}

    def add(self, scenario: Scenario) -> None:
        if scenario.name in self._scenarios:
            raise ValueError(f"Scenario already exists: {scenario.name}")
        self._scenarios[scenario.name] = scenario

    def get(self, name: str) -> Scenario:
        try:
            return self._scenarios[name]
        except KeyError as exc:
            raise KeyError(f"Unknown scenario: {name}") from exc

    def compare(self, result_name: str) -> dict[str, Any]:
        comparison: dict[str, Any] = {}
        for name, scenario in self._scenarios.items():
            if result_name in scenario.results:
                comparison[name] = scenario.results[result_name]
        return comparison

    def all(self) -> tuple[Scenario, ...]:
        return tuple(self._scenarios.values())
