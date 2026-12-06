"""Unit tests for patient-level integrated chart accuracy evaluator (Track C-1)."""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from benchmark_scripts.evaluate_patient_chart_accuracy import (
    evaluate_cohort,
    evaluate_patient_chart,
    normalize_restoration_tag,
)


def _sample_golden():
    return {
        "schema_version": "dental_core.panorama_hitl.v1",
        "document_id": "HITL-CASE-01",
        "teeth": [
            {"fdi": 16, "restoration_tags": ["Inlay/Onlay"]},
            {"fdi": 26, "restoration_tags": ["Crown/Bridge", "Endodontic (RCT)"]},
            {"fdi": 36, "restoration_tags": ["Implant"]},
            {"fdi": 46, "restoration_tags": []},
        ],
        "lesions": [
            {"fdi": 16, "category": "caries", "label": "Dental Caries"},
            {"fdi": 26, "category": "periapical", "label": "Periapical Lesion"},
        ],
    }


def _sample_pred_exact():
    return {
        "reportId": "REP-01",
        "findings": {
            "teeth": [
                {"toothNumber": 16, "restorationTags": ["Filling"]},
                {"toothNumber": 26, "restorationTags": ["Crown/Bridge", "Endodontic (RCT)"]},
                {"toothNumber": 36, "restorationTags": ["Implant"]},
                {"toothNumber": 46, "restorationTags": []},
            ],
            "restorations": [
                {"toothNumber": 36, "type": "Implant"},
            ],
            "caries": [
                {"toothNumber": 16, "confidence": 0.82, "clinicalStatus": "DEFINITE"},
                # Low-confidence suspected box should be excluded from definite chart metrics
                {"toothNumber": 46, "confidence": 0.30, "clinicalStatus": "REVIEW_REQUIRED"},
            ],
            "periapicalLesions": [
                {"toothNumber": 26, "confidence": 0.75, "clinicalStatus": "DEFINITE"},
            ],
        },
    }


def test_normalize_restoration_tag():
    assert normalize_restoration_tag("Inlay/Onlay") == "Filling"
    assert normalize_restoration_tag("Filling") == "Filling"
    assert normalize_restoration_tag("Crown/Bridge") == "Crown/Bridge"
    assert normalize_restoration_tag("Endodontic (RCT)") == "Endodontic (RCT)"
    assert normalize_restoration_tag("Implant") == "Implant"


def test_evaluate_patient_chart_perfect_match():
    res = evaluate_patient_chart(_sample_golden(), _sample_pred_exact())
    assert res["fdi_metrics"]["f1"] == 1.0
    assert res["restoration_metrics"]["f1"] == 1.0
    assert res["lesion_metrics"]["f1"] == 1.0
    assert res["overall_chart_f1"] == 1.0


def test_evaluate_patient_chart_partial_errors_and_macro_f1():
    golden = _sample_golden()
    pred = _sample_pred_exact()
    # Drop tooth 46 (FN), add false tooth 18 (FP) -> FDI TP=3, FP=1, FN=1 => F1 = 0.75
    pred["findings"]["teeth"] = [
        {"toothNumber": 16, "restorationTags": ["Filling"]},
        {"toothNumber": 26, "restorationTags": ["Crown/Bridge"]},  # missing RCT (FN=1)
        {"toothNumber": 36, "restorationTags": ["Implant"]},
        {"toothNumber": 18, "restorationTags": []},
    ]
    # Misattribute periapical lesion to 36 instead of 26 -> Lesion TP=1, FP=1, FN=1 => F1 = 0.5
    pred["findings"]["periapicalLesions"] = [
        {"toothNumber": 36, "confidence": 0.75, "clinicalStatus": "DEFINITE"},
    ]

    res = evaluate_patient_chart(golden, pred)
    assert res["fdi_metrics"]["f1"] == 0.75
    assert res["restoration_metrics"]["tp"] == 3
    assert res["restoration_metrics"]["fn"] == 1
    assert res["restoration_metrics"]["f1"] == round(2 * 3 / (4 + 3), 4)
    assert res["lesion_metrics"]["f1"] == 0.5
    expected_macro = round((0.75 + res["restoration_metrics"]["f1"] + 0.5) / 3.0, 4)
    assert res["overall_chart_f1"] == expected_macro


def test_evaluate_cohort_averages():
    cohort = evaluate_cohort([(_sample_golden(), _sample_pred_exact())])
    assert cohort["num_patients"] == 1
    assert cohort["mean_overall_chart_f1"] == 1.0
