import json
import unittest
from pathlib import Path

from engineering.contracts.data_contract import (
    ConflictCandidate, ContractValue, CounterweightConvention, EnergyBoundary,
    EnergyFlow, EngineeringBasis, ElevatorInstallation, ExtractionCandidate,
    ExtractionMethod, ExtractionReviewStatus, MotorPowerBasis,
    OperatingConditionBasis, PrototypeDataset, SourceConflict, SourceReference,
    StorageCapacityBasis, SuspensionArrangement, SuspensionConfiguration,
    VoltageBasis, calculation_support, validate_engineering_basis,
    validate_installation,
)
from engineering.contracts.parameter_dictionary import FIELD_DICTIONARY
from engineering.core.parameters import ParameterStatus as Status


def cv(value, unit, status=Status.USER_SUPPLIED, **kwargs):
    return ContractValue(value, unit, status, **kwargs)


class ContractTests(unittest.TestCase):
    def test_field_dictionary_is_read_only(self):
        with self.assertRaises(TypeError):
            FIELD_DICTIONARY["invented.field"] = FIELD_DICTIONARY["building.name"]

    def test_hypothetical_json_example_loads_without_claiming_measured_data(self):
        example = Path("engineering/examples/hypothetical_installation.json").read_text()
        profile = ElevatorInstallation.from_json(example)
        self.assertEqual(profile.parameters["elevator.rated_capacity"].status, Status.ASSUMED_SCENARIO)
        self.assertIsNone(profile.parameters["elevator.car_mass"].value)

    def test_example_round_trip_preserves_units_provenance_and_status(self):
        record = ElevatorInstallation(
            "hypothetical-01", "Hypothetical office lift", {
                "building.floor_count": cv(10, "floor"),
                "building.travel_height": cv(30, "m", uncertainty=0.2, uncertainty_unit="m"),
                "elevator.rated_capacity": cv(630, "kg"),
                "elevator.rated_speed": cv(1.6, "m/s"),
                "elevator.car_mass": cv(900, "kg"),
                "elevator.counterweight_mass": cv(None, "kg", Status.UNKNOWN),
                "elevator.traction_type": cv("traction", "not_applicable"),
                "elevator.suspension_ratio": cv("unknown", "not_applicable"),
                "motor.rated_power": cv(None, "kW", Status.UNKNOWN),
            },
        )
        restored = ElevatorInstallation.from_json(record.to_json())
        self.assertEqual(restored.parameters, record.parameters)
        self.assertNotIn("motor.rated_power", validate_installation(record))
        self.assertIsNone(restored.parameters["motor.rated_power"].value)
        self.assertIsNone(restored.parameters["elevator.counterweight_mass"].value)

    def test_dimensions_accept_convertible_units_and_reject_wrong_units(self):
        ElevatorInstallation("x", "x", {
            "building.travel_height": cv(3000, "cm"),
        })
        with self.assertRaises(ValueError):
            ElevatorInstallation("x", "x", {
                "building.travel_height": cv(3, "kg"),
            })
        with self.assertRaises(ValueError):
            ElevatorInstallation("x", "x", {
                "building.travel_height": cv(3, "furlong"),
            })

    def test_numeric_bounds_are_checked_in_dictionary_units(self):
        with self.assertRaisesRegex(ValueError, "traffic.operating_hours_per_day"):
            ElevatorInstallation("too-many-hours", "Too many hours", {
                "traffic.operating_hours_per_day": cv(2, "fraction"),
            })

        valid_values = (
            ("fraction-hours", 0.5, "fraction"),
            ("canonical-hours", 12, "h/day"),
        )
        for record_id, value, unit in valid_values:
            with self.subTest(record_id=record_id):
                record = ElevatorInstallation(record_id, record_id, {
                    "traffic.operating_hours_per_day": cv(value, unit),
                })
                stored = record.parameters["traffic.operating_hours_per_day"]
                self.assertEqual(stored.value, value)
                self.assertEqual(stored.unit, unit)

        with self.assertRaisesRegex(ValueError, "traffic.operating_hours_per_day"):
            ElevatorInstallation("canonical-overflow", "Too many canonical hours", {
                "traffic.operating_hours_per_day": cv(25, "h/day"),
            })

        # Range validation also applies to extracted candidates and uses the
        # same canonical field-unit basis without rewriting candidate data.
        invalid_candidate = ExtractionCandidate(
            "hours-ocr-invalid", "traffic.operating_hours_per_day",
            "2 fraction", 2, "fraction", SourceReference("schedule.pdf"),
            ExtractionMethod.OCR,
        )
        with self.assertRaisesRegex(ValueError, "traffic.operating_hours_per_day"):
            ElevatorInstallation(
                "candidate-hours-invalid", "Candidate hours invalid", {},
                extraction_candidates=(invalid_candidate,),
            )
        valid_candidate = ExtractionCandidate(
            "hours-ocr-valid", "traffic.operating_hours_per_day",
            "0.5 fraction", 0.5, "fraction", SourceReference("schedule.pdf"),
            ExtractionMethod.OCR,
        )
        candidate_record = ElevatorInstallation(
            "candidate-hours-valid", "Candidate hours valid", {},
            extraction_candidates=(valid_candidate,),
        )
        self.assertEqual(candidate_record.extraction_candidates[0].value, 0.5)
        self.assertEqual(candidate_record.extraction_candidates[0].unit, "fraction")

    def test_payload_fraction_fields_reject_hours_units(self):
        for parameter_id in (
            "elevator.counterweight_balance_fraction",
            "traffic.average_occupancy",
        ):
            with self.subTest(parameter_id=parameter_id), self.assertRaisesRegex(
                ValueError, parameter_id
            ):
                ElevatorInstallation("payload-fraction", "Payload fraction", {
                    parameter_id: cv(12, "h/day"),
                })
            invalid_candidate = ExtractionCandidate(
                f"{parameter_id}-invalid", parameter_id,
                "12 h/day", 12, "h/day", SourceReference("schedule.pdf"),
                ExtractionMethod.OCR,
            )
            with self.subTest(candidate=parameter_id), self.assertRaisesRegex(
                ValueError, parameter_id
            ):
                ElevatorInstallation(
                    "payload-fraction-candidate", "Payload fraction candidate", {},
                    extraction_candidates=(invalid_candidate,),
                )

    def test_operating_hours_accept_fraction_of_day_and_reject_out_of_range(self):
        for value, unit in (
            (0, "fraction"),
            (0.5, "fraction"),
            (1, "fraction"),
            (0, "h/day"),
            (12, "h/day"),
            (24, "h/day"),
        ):
            with self.subTest(value=value, unit=unit):
                record = ElevatorInstallation("hours-range", "Hours range", {
                    "traffic.operating_hours_per_day": cv(value, unit),
                })
                stored = record.parameters["traffic.operating_hours_per_day"]
                self.assertEqual(stored.value, value)
                self.assertEqual(stored.unit, unit)

        for value, unit in (
            (-0.01, "fraction"),
            (1.01, "fraction"),
            (-1, "h/day"),
            (25, "h/day"),
        ):
            with self.subTest(value=value, unit=unit), self.assertRaisesRegex(
                ValueError, "traffic.operating_hours_per_day"
            ):
                ElevatorInstallation("hours-range-invalid", "Hours range invalid", {
                    "traffic.operating_hours_per_day": cv(value, unit),
                })

    def test_measured_and_datasheet_values_need_locatable_sources(self):
        for status in (
            Status.MEASURED, Status.DATASHEET_VERIFIED,
            Status.DERIVED, Status.APPROVED_DEFAULT,
        ):
            with self.subTest(status=status), self.assertRaises(ValueError):
                ElevatorInstallation("x", "x", {
                    "elevator.rated_capacity": cv(630, "kg", status),
                })
        source = SourceReference("capacity datasheet.pdf", page=4, section="Ratings")
        item = cv(630, "kg", Status.DATASHEET_VERIFIED, source=source)
        self.assertEqual(item.source.page, 4)

    def test_unknown_never_becomes_zero_and_status_value_consistency(self):
        with self.assertRaises(ValueError):
            cv(0, "kg", Status.UNKNOWN)
        with self.assertRaises(ValueError):
            cv(None, "kg", Status.USER_SUPPLIED)
        profile = ElevatorInstallation("x", "x", {
            "elevator.counterweight_mass": cv(None, "kg", Status.UNKNOWN),
        })
        self.assertIsNone(profile.parameters["elevator.counterweight_mass"].value)

    def test_limits_types_ranges_choices_dates_and_units(self):
        cases = [
            ("building.floor_count", cv(0, "floor")),
            ("building.floor_count", cv(True, "floor")),
            ("traffic.average_occupancy", cv(1.2, "fraction")),
            ("elevator.traction_type", cv("magic", "not_applicable")),
            ("tariff.effective_from", cv("next year", "not_applicable")),
            ("building.country", cv("Egypt", "kg")),
            ("building.floor_count", cv(10.5, "floor")),
        ]
        for key, value in cases:
            with self.subTest(key=key, value=value), self.assertRaises(ValueError):
                ElevatorInstallation("x", "x", {key: value})
        with self.assertRaises(ValueError):
            ElevatorInstallation("x", "x", {
                "building.travel_height": cv(float("inf"), "m"),
            })

    def test_uncertainty_dimensions_and_source_reference_validation(self):
        with self.assertRaises(ValueError):
            ContractValue(3, "m", Status.USER_SUPPLIED, uncertainty=0.1, uncertainty_unit="kg")
        with self.assertRaises(ValueError):
            ElevatorInstallation("x", "x", {
                "building.travel_height": cv(
                    3, "m", uncertainty=0.1, uncertainty_unit="kg",
                ),
            })
        with self.assertRaises(ValueError):
            SourceReference("doc", page=0)

    def test_numeric_uncertainty_is_rejected_for_categorical_fields(self):
        categorical_values = (
            ("building.name", cv(
                "North building", "not_applicable",
                uncertainty=0.1, uncertainty_unit="kg",
            )),
            ("regeneration.installed", cv(
                True, "not_applicable",
                uncertainty=0.1, uncertainty_unit="1",
            )),
        )
        for parameter_id, item in categorical_values:
            with self.subTest(parameter_id=parameter_id), self.assertRaisesRegex(
                ValueError, "does not support numeric uncertainty"
            ):
                ElevatorInstallation(
                    f"uncertainty-{parameter_id}", "Categorical uncertainty", {
                        parameter_id: item,
                    },
                )

        numeric = ElevatorInstallation("numeric-uncertainty", "Numeric uncertainty", {
            "building.travel_height": cv(
                300, "cm", uncertainty=0.2, uncertainty_unit="m",
            ),
        })
        stored = numeric.parameters["building.travel_height"]
        self.assertEqual((stored.value, stored.unit), (300, "cm"))
        self.assertEqual((stored.uncertainty, stored.uncertainty_unit), (0.2, "m"))

    def test_installation_data_is_read_only_and_input_mapping_is_snapshotted(self):
        original = {"elevator.rated_capacity": cv(630, "kg")}
        profile = ElevatorInstallation("x", "x", original)
        original.clear()
        self.assertIn("elevator.rated_capacity", profile.parameters)
        with self.assertRaises(TypeError):
            profile.parameters["building.floor_count"] = cv(10, "floor")

    def test_prototype_scope_is_separate_and_round_trips(self):
        dataset = PrototypeDataset("prototype-test", "Bench record", {
            "motor.rated_speed": cv(
                1450, "rpm", Status.MEASURED,
                source=SourceReference("lab log.csv", sheet="speed", cell_range="B2"),
            ),
        })
        encoded = dataset.to_json()
        self.assertEqual(json.loads(encoded)["scope"], "project_prototype")
        decoded = PrototypeDataset.from_json(encoded)
        self.assertEqual(decoded.parameters, dataset.parameters)
        with self.assertRaises(ValueError):
            ElevatorInstallation.from_json(encoded)

    def test_no_universal_defaults_are_inserted(self):
        profile = ElevatorInstallation("minimal", "Sparse profile")
        self.assertEqual(profile.parameters, {})
        self.assertIn("elevator.counterweight_mass", validate_installation(profile))
        self.assertEqual(calculation_support(profile)["status"], "data_only_no_engineering_calculations")

    def test_typed_motor_voltage_counterweight_suspension_and_storage_basis(self):
        record = ElevatorInstallation("basis", "Basis test", {
            "motor.rated_power": cv(
                7.5, "kW",
                basis=EngineeringBasis(
                    motor_power_basis=MotorPowerBasis.SHAFT_OUTPUT,
                    operating_condition=OperatingConditionBasis.NAMEPLATE,
                ),
            ),
            "supply.voltage": cv(
                400, "V",
                basis=EngineeringBasis(
                    voltage_basis=VoltageBasis.LINE_TO_LINE,
                    operating_condition=OperatingConditionBasis.RATED,
                ),
            ),
            "elevator.counterweight_mass": cv(
                800, "kg",
                basis=EngineeringBasis(
                    counterweight_convention=CounterweightConvention.MASS_ONLY,
                ),
            ),
            "elevator.suspension_ratio": cv(
                "2:1", "not_applicable",
                basis=EngineeringBasis(
                    suspension=SuspensionConfiguration(
                        SuspensionArrangement.TWO_TO_ONE, 2, 1, rope_count=4,
                    ),
                ),
            ),
            "storage.capacity": cv(
                10, "kWh",
                basis=EngineeringBasis(
                    storage_capacity_basis=StorageCapacityBasis.USABLE,
                ),
            ),
        })
        self.assertEqual(validate_engineering_basis(record), ())
        restored = ElevatorInstallation.from_json(record.to_json())
        self.assertEqual(
            restored.parameters["motor.rated_power"].basis.motor_power_basis,
            MotorPowerBasis.SHAFT_OUTPUT,
        )
        self.assertEqual(
            restored.parameters["elevator.suspension_ratio"].basis.suspension.ratio_numerator,
            2,
        )

    def test_missing_or_unknown_basis_is_reported_not_inferred(self):
        record = ElevatorInstallation("ambiguous", "Ambiguous basis", {
            "motor.rated_power": cv(7.5, "kW"),
            "supply.voltage": cv(230, "V"),
            "elevator.counterweight_mass": cv(900, "kg"),
            "storage.capacity": cv(5, "kWh"),
        })
        issues = validate_engineering_basis(record)
        self.assertEqual(
            {issue.issue for issue in issues},
            {
                "missing_motor_power_basis", "missing_voltage_basis",
                "missing_counterweight_convention", "missing_storage_capacity_basis",
                "missing_operating_condition",
            },
        )
        explicit_unknown = ElevatorInstallation("unknown", "Unknown basis", {
            "motor.rated_power": cv(1, "kW", basis=EngineeringBasis(
                motor_power_basis=MotorPowerBasis.UNKNOWN,
            )),
        })
        self.assertIn(
            "missing_motor_power_basis",
            {issue.issue for issue in validate_engineering_basis(explicit_unknown)},
        )

    def test_suspension_absence_and_explicit_unknown_are_distinct(self):
        no_configuration = ElevatorInstallation(
            "suspension-not-provided", "Suspension not provided", {
                "elevator.suspension_ratio": cv("2:1", "not_applicable"),
            },
        )
        no_configuration_codes = {
            issue.issue for issue in validate_engineering_basis(no_configuration)
        }
        self.assertIn("missing_suspension", no_configuration_codes)
        self.assertNotIn("unknown_suspension_arrangement", no_configuration_codes)

        explicitly_unknown = ElevatorInstallation(
            "suspension-explicitly-unknown", "Suspension explicitly unknown", {
                "elevator.suspension_ratio": cv(
                    "unknown", "not_applicable",
                    basis=EngineeringBasis(suspension=SuspensionConfiguration(
                        SuspensionArrangement.UNKNOWN,
                    )),
                ),
            },
        )
        explicit_issues = validate_engineering_basis(explicitly_unknown)
        self.assertIn(
            "unknown_suspension_arrangement",
            {issue.issue for issue in explicit_issues},
        )
        self.assertNotIn(
            "missing_suspension",
            {issue.issue for issue in explicit_issues},
        )

    def test_voltage_power_and_suspension_metadata_reject_wrong_enum_or_ratio(self):
        with self.assertRaises(ValueError):
            EngineeringBasis(voltage_basis=MotorPowerBasis.SHAFT_OUTPUT)
        with self.assertRaises(ValueError):
            SuspensionConfiguration(SuspensionArrangement.TWO_TO_ONE, 1, 1)

    def test_voltage_alias_round_trip_preserves_legacy_label(self):
        record = ElevatorInstallation("legacy-voltage", "Legacy voltage", {
            "supply.voltage": cv(
                230, "V",
                basis=EngineeringBasis(
                    voltage_basis=VoltageBasis.PHASE_TO_NEUTRAL,
                ),
            ),
        })
        restored = ElevatorInstallation.from_json(record.to_json())
        legacy = restored.parameters["supply.voltage"].basis.voltage_basis
        self.assertEqual(legacy, VoltageBasis.PHASE_TO_NEUTRAL)
        self.assertTrue(legacy.is_line_to_neutral())
        self.assertTrue(VoltageBasis.LINE_TO_NEUTRAL.is_line_to_neutral())
        self.assertFalse(VoltageBasis.LINE_TO_LINE.is_line_to_neutral())
        self.assertFalse(VoltageBasis.DC_BUS.is_line_to_neutral())

    def test_typed_basis_members_reject_unrelated_fields(self):
        cases = (
            ("building.name", "unexpected_motor_power_basis",
             EngineeringBasis(motor_power_basis=MotorPowerBasis.SHAFT_OUTPUT),
             cv("Building", "not_applicable")),
            ("building.name", "unexpected_voltage_basis",
             EngineeringBasis(voltage_basis=VoltageBasis.LINE_TO_NEUTRAL),
             cv("Building", "not_applicable")),
            ("elevator.car_mass", "unexpected_counterweight_convention",
             EngineeringBasis(counterweight_convention=CounterweightConvention.MASS_ONLY),
             cv(900, "kg")),
            ("motor.type", "unexpected_suspension",
             EngineeringBasis(suspension=SuspensionConfiguration(
                 SuspensionArrangement.ONE_TO_ONE, 1, 1,
             )),
             cv("traction", "not_applicable")),
            ("storage.power_rating", "unexpected_storage_capacity_basis",
             EngineeringBasis(storage_capacity_basis=StorageCapacityBasis.USABLE),
             cv(10, "kW")),
            ("tariff.energy_price", "unexpected_energy_boundary",
             EngineeringBasis(energy_boundary=EnergyBoundary.GRID_CONNECTION),
             cv(1.2, "currency/kWh")),
            ("tariff.energy_price", "unexpected_energy_flow",
             EngineeringBasis(energy_flow=EnergyFlow.IMPORT),
             cv(1.2, "currency/kWh")),
            ("building.name", "unexpected_measurement_period",
             EngineeringBasis(
                 measurement_period_start="2026-01-01T00:00:00Z",
                 measurement_period_end="2026-01-02T00:00:00Z",
             ),
             cv("Building", "not_applicable")),
        )
        for parameter_id, issue_name, basis, base_value in cases:
            with self.subTest(parameter_id=parameter_id, issue_name=issue_name):
                item = ContractValue(
                    base_value.value, base_value.unit, base_value.status,
                    basis=basis,
                )
                record = ElevatorInstallation("wrong-basis", "Wrong basis", {
                    parameter_id: item,
                })
                issues = validate_engineering_basis(record)
                self.assertIn(
                    issue_name,
                    {issue.issue for issue in issues},
                )

    def test_electrical_energy_requires_boundary_flow_and_interval(self):
        incomplete = ElevatorInstallation("meter", "Meter data", {
            "electrical.energy_import": cv(12.5, "kWh"),
            "electrical.energy_export": cv(
                2, "kWh", Status.MEASURED,
                source=SourceReference("meter-log.csv", record_id="test-1"),
            ),
        })
        issues = validate_engineering_basis(incomplete)
        self.assertEqual(
            {issue.issue for issue in issues},
            {
                "missing_energy_boundary", "missing_energy_flow",
                "missing_measurement_period", "missing_operating_condition",
            },
        )
        complete = ElevatorInstallation("meter-complete", "Meter data", {
            "electrical.energy_import": cv(
                12.5, "kWh",
                basis=EngineeringBasis(
                    energy_boundary=EnergyBoundary.GRID_CONNECTION,
                    energy_flow=EnergyFlow.IMPORT,
                    operating_condition=OperatingConditionBasis.MEASURED_OPERATING,
                    measurement_period_start="2026-01-01T00:00:00",
                    measurement_period_end="2026-01-02T00:00:00",
                ),
            ),
        })
        self.assertEqual(validate_engineering_basis(complete), ())

    def test_counterweight_balance_fraction_is_not_inferred(self):
        record = ElevatorInstallation("cw", "Counterweight basis", {
            "elevator.counterweight_mass": cv(
                900, "kg",
                basis=EngineeringBasis(counterweight_convention=
                    CounterweightConvention.CAR_MASS_PLUS_BALANCE_FRACTION_OF_RATED_CAPACITY),
            ),
        })
        self.assertIn(
            "missing_balance_fraction",
            {issue.issue for issue in validate_engineering_basis(record)},
        )

    def test_document_identity_optional_fields_remain_unknown_and_round_trip(self):
        source = SourceReference(
            "motor datasheet.pdf", document_id="doc-17",
            title="Motor data sheet", revision="B", version=None,
            source_date="2025-04-12", page=7, section="Ratings", table="3",
        )
        known = ContractValue(4, "kW", Status.DATASHEET_VERIFIED, source=source)
        restored = ElevatorInstallation.from_json(
            ElevatorInstallation("doc", "Document metadata", {
                "motor.rated_power": known,
            }).to_json()
        ).parameters["motor.rated_power"].source
        self.assertEqual(restored.document_id, "doc-17")
        self.assertIsNone(restored.version)
        self.assertEqual(restored.table, "3")
        with self.assertRaises(ValueError):
            SourceReference("x", source_date="unknown")
        legacy_positional = SourceReference("old source", 2, "section", "sheet", "A1", "row-4")
        self.assertEqual(legacy_positional.page, 2)
        self.assertEqual(legacy_positional.record_id, "row-4")

    def test_conflict_rejects_non_candidate_members_with_value_error(self):
        value = ContractValue(
            630, "kg", Status.DATASHEET_VERIFIED,
            source=SourceReference("lift-datasheet.pdf", document_id="ds-1"),
        )
        valid = ConflictCandidate("candidate-a", "elevator.rated_capacity", value)
        for invalid in (None, "candidate-b", value):
            with self.subTest(invalid=invalid):
                with self.assertRaisesRegex(
                    ValueError, "Conflict candidates must be ConflictCandidate records"
                ):
                    SourceConflict("elevator.rated_capacity", (valid, invalid))

    def test_unresolved_conflicts_keep_both_sources_and_block_selection(self):
        first = ContractValue(
            630, "kg", Status.DATASHEET_VERIFIED,
            source=SourceReference("lift-datasheet.pdf", document_id="ds-1", revision="A"),
        )
        second = ContractValue(
            650, "kg", Status.DATASHEET_VERIFIED,
            source=SourceReference("commissioning-sheet.xlsx", sheet="Capacity", cell_range="B4"),
        )
        conflict = SourceConflict("elevator.rated_capacity", (
            ConflictCandidate("candidate-a", "elevator.rated_capacity", first),
            ConflictCandidate("candidate-b", "elevator.rated_capacity", second),
        ))
        record = ElevatorInstallation(
            "conflict", "Conflicting source example", {},
            conflicts=(conflict,),
        )
        decoded = ElevatorInstallation.from_json(record.to_json())
        self.assertIsNone(decoded.conflicts[0].selected_candidate_id)
        self.assertEqual(
            [c.value.value for c in decoded.conflicts[0].candidates],
            [630, 650],
        )
        with self.assertRaises(ValueError):
            ElevatorInstallation(
                "silent-choice", "Must not pick silently",
                {"elevator.rated_capacity": first},
                conflicts=(conflict,),
            )
        bad_resolution = SourceConflict(
            "elevator.rated_capacity", conflict.candidates,
            selected_candidate_id="candidate-a", resolution_note="Selected",
            resolved_by="reviewer", resolved_at="2026-06-01",
        )
        with self.assertRaises(ValueError):
            ElevatorInstallation(
                "conflict-mismatch", "Selected value must agree",
                {"elevator.rated_capacity": second},
                conflicts=(bad_resolution,),
            )

    def test_conflict_resolution_requires_explicit_candidate_and_rationale(self):
        a = ContractValue(
            630, "kg", Status.DATASHEET_VERIFIED,
            source=SourceReference("a.pdf"),
        )
        b = ContractValue(
            650, "kg", Status.DATASHEET_VERIFIED,
            source=SourceReference("b.pdf"),
        )
        with self.assertRaises(ValueError):
            SourceConflict(
                "elevator.rated_capacity",
                (ConflictCandidate("a", "elevator.rated_capacity", a),
                 ConflictCandidate("b", "elevator.rated_capacity", b)),
                selected_candidate_id="a",
            )
        resolved = SourceConflict(
            "elevator.rated_capacity",
            (ConflictCandidate("a", "elevator.rated_capacity", a),
             ConflictCandidate("b", "elevator.rated_capacity", b)),
            selected_candidate_id="a", resolution_note="Current approved nameplate",
            resolved_by="review engineer", resolved_at="2026-06-01",
        )
        record = ElevatorInstallation(
            "resolved", "Resolved conflict", {"elevator.rated_capacity": a},
            conflicts=(resolved,),
        )
        self.assertEqual(
            ElevatorInstallation.from_json(record.to_json()).conflicts[0].selected_candidate_id,
            "a",
        )

    def test_extraction_is_an_unpromoted_candidate_and_round_trips_review_state(self):
        candidate = ExtractionCandidate(
            "ocr-1", "motor.rated_power", "7.5 kW", 7.5, "kW",
            SourceReference(
                "scan.pdf", document_id="scan-1", page=3, table="2",
            ),
            ExtractionMethod.OCR, tool_name="sample OCR",
        )
        record = ElevatorInstallation(
            "ingest-review", "Unreviewed extraction", {},
            extraction_candidates=(candidate,),
        )
        decoded = ElevatorInstallation.from_json(record.to_json())
        self.assertEqual(decoded.extraction_candidates[0].review_status,
                         ExtractionReviewStatus.PENDING)
        self.assertNotIn("motor.rated_power", decoded.parameters)
        reviewed = ExtractionCandidate(
            "ocr-2", "motor.rated_power", "7.5 kW", 7.5, "kW",
            candidate.source, ExtractionMethod.OCR,
            ExtractionReviewStatus.ACCEPTED, "sample OCR", "reviewer",
            "2026-06-01T12:30:00", "Text and table location checked.",
        )
        accepted_but_not_promoted = ElevatorInstallation(
            "ingest-reviewed", "Reviewed candidate remains separate", {},
            extraction_candidates=(reviewed,),
        )
        self.assertNotIn("motor.rated_power", accepted_but_not_promoted.parameters)
        with self.assertRaises(ValueError):
            ExtractionCandidate(
                "bad", "motor.rated_power", "7.5 kW", 7.5, "kW",
                candidate.source, ExtractionMethod.OCR,
                ExtractionReviewStatus.ACCEPTED,
            )
        spreadsheet_candidate = ExtractionCandidate(
            "excel-1", "elevator.counterweight_mass", "not legible", None, "kg",
            SourceReference("lab.xlsx", sheet="prototype", cell_range="D7"),
            ExtractionMethod.EXCEL_CELL,
        )
        prototype = PrototypeDataset(
            "prototype-evidence", "Prototype-only extraction evidence", {},
            extraction_candidates=(spreadsheet_candidate,),
        )
        self.assertEqual(prototype.scope, "project_prototype")
        self.assertIsNone(prototype.extraction_candidates[0].value)
        with self.assertRaises(ValueError):
            ElevatorInstallation(
                "invalid-extraction", "Invalid parsed count", {},
                extraction_candidates=(ExtractionCandidate(
                    "floor-count-ocr", "building.floor_count", "2.5", 2.5,
                    "floor", candidate.source, ExtractionMethod.OCR,
                ),),
            )

    def test_v1_0_load_and_explicit_migration_preserve_unknown_basis(self):
        legacy_json = json.dumps({
            "schema_version": "1.0",
            "scope": "general_installation",
            "record_id": "legacy-1",
            "name": "Legacy record",
            "parameters": {
                "motor.rated_power": {
                    "value": 5.5, "unit": "kW", "status": "User Supplied",
                    "source": None, "uncertainty": None,
                    "uncertainty_unit": None, "user_confirmed": False, "note": "",
                },
            },
        })
        old = ElevatorInstallation.from_json(legacy_json)
        self.assertEqual(old.schema_version, "1.0")
        self.assertIsNone(old.parameters["motor.rated_power"].basis.motor_power_basis)
        self.assertEqual(json.loads(old.to_json()), json.loads(legacy_json))
        self.assertEqual(old.schema_version, "1.0")
        upgraded = old.migrate_to_v1_1()
        self.assertEqual(upgraded.schema_version, "1.1")
        self.assertEqual(old.schema_version, "1.0")
        self.assertIsNone(upgraded.parameters["motor.rated_power"].basis.motor_power_basis)
        self.assertIn("basis", json.loads(upgraded.to_json())["parameters"]["motor.rated_power"])

    def test_v1_0_prototype_load_serialization_and_explicit_migration(self):
        legacy_json = json.dumps({
            "schema_version": "1.0",
            "scope": "project_prototype",
            "record_id": "legacy-prototype-1",
            "name": "Legacy prototype record",
            "parameters": {
                "motor.rated_power": {
                    "value": 5.5, "unit": "kW", "status": "User Supplied",
                    "source": None, "uncertainty": None,
                    "uncertainty_unit": None, "user_confirmed": False, "note": "",
                },
            },
        })

        original = PrototypeDataset.from_json(legacy_json)
        self.assertEqual(original.schema_version, "1.0")
        self.assertEqual(original.scope, "project_prototype")
        self.assertIsNone(
            original.parameters["motor.rated_power"].basis.motor_power_basis
        )
        self.assertEqual(json.loads(original.to_json()), json.loads(legacy_json))

        migrated = original.migrate_to_v1_1()
        self.assertEqual(migrated.schema_version, "1.1")
        self.assertIsNone(
            migrated.parameters["motor.rated_power"].basis.motor_power_basis
        )
        migrated_value = json.loads(migrated.to_json())["parameters"]["motor.rated_power"]
        self.assertIsNone(migrated_value["basis"]["motor_power_basis"])

        self.assertEqual(original.schema_version, "1.0")
        self.assertEqual(json.loads(original.to_json()), json.loads(legacy_json))

    def test_json_rejects_unrecognized_document_parameter_and_basis_keys(self):
        record = ElevatorInstallation("strict-json", "Strict JSON", {
            "building.name": cv("Hypothetical building", "not_applicable"),
        })

        unknown_document_key = json.loads(record.to_json())
        unknown_document_key["future_document_field"] = "not silently ignored"
        with self.assertRaisesRegex(ValueError, "contract document.*unrecognized"):
            ElevatorInstallation.from_json(json.dumps(unknown_document_key))

        unknown_parameter_key = json.loads(record.to_json())
        unknown_parameter_key["parameters"]["building.name"]["future_value_field"] = "unknown"
        with self.assertRaisesRegex(ValueError, "parameter value.*unrecognized"):
            ElevatorInstallation.from_json(json.dumps(unknown_parameter_key))

        unknown_basis_key = json.loads(record.to_json())
        unknown_basis_key["parameters"]["building.name"]["basis"]["future_basis_field"] = "unknown"
        with self.assertRaisesRegex(ValueError, "basis metadata.*unrecognized"):
            ElevatorInstallation.from_json(json.dumps(unknown_basis_key))

    def test_json_rejects_present_malformed_falsey_basis_values(self):
        record_document = json.loads(ElevatorInstallation(
            "malformed-basis", "Malformed basis", {
                "building.name": cv("Hypothetical building", "not_applicable"),
            },
        ).to_json())
        for malformed_basis in ([], "", 0, False, None):
            with self.subTest(basis=malformed_basis):
                document = json.loads(json.dumps(record_document))
                document["parameters"]["building.name"]["basis"] = malformed_basis
                with self.assertRaisesRegex(ValueError, "basis metadata must be a JSON object"):
                    ElevatorInstallation.from_json(json.dumps(document))

    def test_v1_1_document_round_trips_all_supported_evidence_without_loss(self):
        first = cv(
            630, "kg", Status.DATASHEET_VERIFIED,
            source=SourceReference("lift-data.pdf", document_id="capacity-doc", page=4),
        )
        second = cv(
            650, "kg", Status.DATASHEET_VERIFIED,
            source=SourceReference("commissioning.xlsx", sheet="Ratings", cell_range="B4"),
        )
        conflict = SourceConflict("elevator.rated_capacity", (
            ConflictCandidate("capacity-a", "elevator.rated_capacity", first),
            ConflictCandidate("capacity-b", "elevator.rated_capacity", second),
        ))
        extraction = ExtractionCandidate(
            "motor-ocr-1", "motor.rated_power", "7.5 kW", 7.5, "kW",
            SourceReference("motor-scan.pdf", document_id="motor-doc", page=2),
            ExtractionMethod.OCR, tool_name="test OCR",
        )
        record = ElevatorInstallation(
            "round-trip-v11", "V1.1 round-trip example",
            {
                "building.travel_height": cv(
                    3000, "cm", uncertainty=20, uncertainty_unit="cm",
                    source=SourceReference(
                        "survey.xlsx", document_id="survey-1", revision="A",
                        sheet="Levels", cell_range="C2",
                    ),
                    basis=EngineeringBasis(
                        operating_condition=OperatingConditionBasis.MEASURED_OPERATING,
                    ),
                ),
            },
            conflicts=(conflict,),
            extraction_candidates=(extraction,),
        )
        serialized = record.to_json()
        restored = ElevatorInstallation.from_json(serialized)
        self.assertEqual(json.loads(restored.to_json()), json.loads(serialized))


if __name__ == "__main__":
    unittest.main()
