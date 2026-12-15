"""Case-study-only reproduction utilities for the G-180 T3 analytical report."""

from engineering.case_study.g180_t3_report_model import (
    DEFAULT_ASSUMPTIONS_AND_LIMITATIONS,
    G180_T3_REPORTED_CASES,
    G180_T3_REPORTED_INPUTS,
    MODEL_BOUNDARY,
    MODEL_EVIDENCE_CLASS,
    MODEL_SCOPE,
    CaseGrossRegenResult,
    CaseStudyModelInputs,
    MeanGrossRegenResult,
    compute_equal_weight_mean_gross_regen,
    compute_trip_gross_regen,
)

__all__ = [
    "CaseGrossRegenResult",
    "CaseStudyModelInputs",
    "DEFAULT_ASSUMPTIONS_AND_LIMITATIONS",
    "G180_T3_REPORTED_CASES",
    "G180_T3_REPORTED_INPUTS",
    "MODEL_BOUNDARY",
    "MODEL_EVIDENCE_CLASS",
    "MODEL_SCOPE",
    "MeanGrossRegenResult",
    "compute_equal_weight_mean_gross_regen",
    "compute_trip_gross_regen",
]
