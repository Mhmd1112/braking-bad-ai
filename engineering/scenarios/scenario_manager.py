"""Scenario storage with immutable public views and semantic result comparison."""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from types import MappingProxyType
from typing import Any

from engineering.core.parameters import Parameter
from engineering.core.units import normalize


def _identifier(value: Any, label: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{label} must be a non-empty string.")
    if value != value.strip():
        raise ValueError(f"{label} must not contain leading or trailing whitespace.")
    return value


def _result_record(
    name: str,
    value: Any,
    unit: str,
    equation: str,
    result_type: str | None,
    *,
    allow_legacy_untyped: bool = False,
) -> Mapping[str, Any]:
    _identifier(name, "Result name")
    if not isinstance(equation, str) or not equation.strip():
        raise ValueError("Result equation/definition is required.")
    if result_type is None and not allow_legacy_untyped:
        raise ValueError("A non-empty result_type is required for new results.")
    if result_type is not None:
        _identifier(result_type, "result_type")
    quantity = normalize(value, unit)
    return MappingProxyType({
        "value": quantity.original_value,
        "unit": quantity.original_unit,
        "si_value": quantity.si_value,
        "si_unit": quantity.si_unit,
        "dimension": quantity.dimension,
        "equation": equation,
        "result_type": result_type,
        "classification": "scenario calculation",
    })


class Scenario:
    """A scenario with controlled writes and read-only views of stored data.

    Constructor argument order remains compatible with the original V1
    dataclass: name, description, inputs, assumptions, results.
    """

    def __init__(
        self,
        name: str,
        description: str = "",
        inputs: Mapping[str, Parameter] | None = None,
        assumptions: Sequence[str] | None = None,
        results: Mapping[str, Mapping[str, Any]] | None = None,
    ) -> None:
        _identifier(name, "Scenario name")
        if not isinstance(description, str):
            raise ValueError("Scenario description must be text.")
        if inputs is None:
            inputs = {}
        if not isinstance(inputs, Mapping):
            raise ValueError("Scenario inputs must be a mapping.")
        copied_inputs: dict[str, Parameter] = {}
        for key, parameter in inputs.items():
            _identifier(key, "Scenario input name")
            if not isinstance(parameter, Parameter) or key != parameter.name:
                raise ValueError("Scenario input keys must match Parameter names.")
            copied_inputs[key] = parameter

        if assumptions is None:
            normalized_assumptions = ("Hypothetical scenario; not a measured result.",)
        else:
            if isinstance(assumptions, (str, bytes)) or not isinstance(assumptions, Sequence):
                raise ValueError("Scenario assumptions must be a sequence of non-empty strings.")
            if any(not isinstance(item, str) or not item.strip() for item in assumptions):
                raise ValueError("Scenario assumptions must be non-empty text entries.")
            normalized_assumptions = tuple(assumptions) or (
                "Hypothetical scenario; not a measured result.",
            )

        copied_results: dict[str, Mapping[str, Any]] = {}
        if results is not None:
            if not isinstance(results, Mapping):
                raise ValueError("Scenario results must be a mapping.")
            for key, record in results.items():
                _identifier(key, "Result name")
                if not isinstance(record, Mapping):
                    raise ValueError("Initial scenario result records must be mappings.")
                if key in copied_results:
                    raise ValueError(f"Duplicate initial result: {key}")
                copied_results[key] = _result_record(
                    key,
                    record.get("value"),
                    record.get("unit"),
                    record.get("equation"),
                    record.get("result_type"),
                    allow_legacy_untyped=True,
                )

        self._name = name
        self._description = description
        self._inputs: Mapping[str, Parameter] = MappingProxyType(copied_inputs)
        self._assumptions = normalized_assumptions
        self._results: Mapping[str, Mapping[str, Any]] = MappingProxyType(copied_results)

    @property
    def name(self) -> str:
        return self._name

    @property
    def description(self) -> str:
        return self._description

    @property
    def inputs(self) -> Mapping[str, Parameter]:
        return self._inputs

    @property
    def assumptions(self) -> tuple[str, ...]:
        return self._assumptions

    @property
    def results(self) -> Mapping[str, Mapping[str, Any]]:
        return self._results

    def add_input(self, parameter: Parameter) -> None:
        if not isinstance(parameter, Parameter):
            raise ValueError("Scenario input must be a Parameter.")
        _identifier(parameter.name, "Scenario input name")
        if parameter.name in self._inputs:
            raise ValueError(f"Scenario input already exists: {parameter.name}")
        updated = dict(self._inputs)
        updated[parameter.name] = parameter
        self._inputs = MappingProxyType(updated)

    def record_result(
        self,
        name: str,
        value: Any,
        unit: str,
        equation: str,
        *,
        result_type: str | None = None,
    ) -> None:
        _identifier(name, "Result name")
        if name in self._results:
            raise ValueError(f"Scenario result already exists: {name}")
        record = _result_record(name, value, unit, equation, result_type)
        updated = dict(self._results)
        updated[name] = record
        self._results = MappingProxyType(updated)


class ScenarioManager:
    def __init__(self) -> None:
        self._scenarios: Mapping[str, Scenario] = MappingProxyType({})

    def add(self, scenario: Scenario) -> None:
        if not isinstance(scenario, Scenario):
            raise ValueError("Only Scenario instances can be added.")
        if scenario.name in self._scenarios:
            raise ValueError(f"Scenario already exists: {scenario.name}")
        updated = dict(self._scenarios)
        updated[scenario.name] = scenario
        self._scenarios = MappingProxyType(updated)

    def get(self, name: str) -> Scenario:
        _identifier(name, "Scenario name")
        try:
            return self._scenarios[name]
        except KeyError as exc:
            raise KeyError(f"Unknown scenario: {name}") from exc

    def compare(self, result_name: str) -> Mapping[str, Mapping[str, Any]]:
        _identifier(result_name, "Result name")
        matching: dict[str, Mapping[str, Any]] = {}
        dimensions: set[str] = set()
        semantic_types: set[str] = set()
        for name, scenario in self._scenarios.items():
            if result_name in scenario.results:
                result = scenario.results[result_name]
                result_type = result["result_type"]
                if not isinstance(result_type, str) or not result_type.strip():
                    raise ValueError(
                        f"Result {result_name!r} in scenario {name!r} has no "
                        "semantic result_type and cannot be compared."
                    )
                dimensions.add(result["dimension"])
                semantic_types.add(result_type)
                matching[name] = result
        if len(dimensions) > 1:
            raise ValueError(f"Cannot compare incompatible result dimensions: {result_name}")
        if len(semantic_types) > 1:
            raise ValueError(f"Cannot compare incompatible result types: {result_name}")
        comparison = {
            scenario_name: MappingProxyType({
                **result,
                "comparison_value": result["si_value"],
                "comparison_unit": result["si_unit"],
            })
            for scenario_name, result in matching.items()
        }
        return MappingProxyType(comparison)

    def all(self) -> tuple[Scenario, ...]:
        return tuple(self._scenarios.values())
