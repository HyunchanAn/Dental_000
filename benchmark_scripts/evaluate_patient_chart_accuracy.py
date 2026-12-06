"""
Patient-level integrated dental chart accuracy evaluator (Track C-1).

Compares a clinician-verified HiTL Golden JSON (`dental_core.panorama_hitl.v1`)
against a Dental_Panoramic_Reader SSOT inference report JSON to compute:
  1. Tooth FDI set F1
  2. Per-tooth restoration tag F1 (Crown/Bridge, Implant, Filling, Endodontic (RCT))
  3. Lesion (caries / periapical) FDI attribution F1
  4. Macro-averaged overall_chart_f1
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional, Set, Tuple


def _safe_int(value: Any) -> Optional[int]:
    if value is None:
        return None
    try:
        return int(value)
    except (TypeError, ValueError):
        return None


def normalize_restoration_tag(raw_tag: Any) -> Optional[str]:
    """Normalize restoration tag variants into canonical clinical categories."""
    if not raw_tag:
        return None
    text = str(raw_tag).strip().lower()
    if not text:
        return None
    if "implant" in text:
        return "Implant"
    if "crown" in text or "bridge" in text or "pontic" in text:
        return "Crown/Bridge"
    if "rct" in text or "endodontic" in text or "root canal" in text:
        return "Endodontic (RCT)"
    if "filling" in text or "inlay" in text or "onlay" in text or "restor" in text:
        return "Filling"
    return str(raw_tag).strip()


def normalize_lesion_category(raw_cat: Any) -> Optional[str]:
    if not raw_cat:
        return None
    text = str(raw_cat).strip().lower()
    if "caries" in text:
        return "caries"
    if "periapical" in text:
        return "periapical"
    return None


def compute_set_prf1(gold_set: Set[Any], pred_set: Set[Any]) -> Dict[str, Any]:
    """Compute precision, recall, F1 for two discrete sets (empty-empty -> 1.0)."""
    tp = len(gold_set & pred_set)
    fp = len(pred_set - gold_set)
    fn = len(gold_set - pred_set)

    if len(gold_set) == 0 and len(pred_set) == 0:
        precision = 1.0
        recall = 1.0
        f1 = 1.0
    else:
        precision = tp / (tp + fp) if (tp + fp) > 0 else 0.0
        recall = tp / (tp + fn) if (tp + fn) > 0 else 0.0
        f1 = (2.0 * precision * recall / (precision + recall)) if (precision + recall) > 0 else 0.0

    return {
        "tp": tp,
        "fp": fp,
        "fn": fn,
        "precision": round(precision, 4),
        "recall": round(recall, 4),
        "f1": round(f1, 4),
    }


def _extract_from_golden(golden_doc: Dict[str, Any]) -> Tuple[Set[int], Set[Tuple[int, str]], Set[Tuple[int, str]]]:
    fdis: Set[int] = set()
    restorations: Set[Tuple[int, str]] = set()
    lesions: Set[Tuple[int, str]] = set()

    for t in golden_doc.get("teeth") or []:
        fdi = _safe_int(t.get("fdi", t.get("toothNumber")))
        if fdi is None:
            continue
        fdis.add(fdi)
        for tag in t.get("restoration_tags") or t.get("restorationTags") or []:
            norm = normalize_restoration_tag(tag)
            if norm:
                restorations.add((fdi, norm))

    for les in golden_doc.get("lesions") or []:
        fdi = _safe_int(les.get("fdi", les.get("toothNumber")))
        if fdi is None:
            continue
        cat = normalize_lesion_category(les.get("category") or les.get("label"))
        if cat:
            lesions.add((fdi, cat))
        else:
            norm_rest = normalize_restoration_tag(les.get("label") or les.get("category"))
            if norm_rest:
                restorations.add((fdi, norm_rest))

    return fdis, restorations, lesions


def _is_definite_pred_lesion(box: Dict[str, Any]) -> bool:
    if box.get("clinicianCorrected"):
        return True
    status = box.get("clinicalStatus")
    if status:
        return status == "DEFINITE"
    return float(box.get("confidence", 0.0)) >= 0.45


def _extract_from_pred(pred_report: Dict[str, Any]) -> Tuple[Set[int], Set[Tuple[int, str]], Set[Tuple[int, str]]]:
    # Support both Dental_Panoramic_Reader FinalReportResponse (`findings` key) and HiTL JSON shape
    if "findings" not in pred_report and "teeth" in pred_report:
        return _extract_from_golden(pred_report)

    findings = pred_report.get("findings") or {}
    fdis: Set[int] = set()
    restorations: Set[Tuple[int, str]] = set()
    lesions: Set[Tuple[int, str]] = set()

    for t in findings.get("teeth") or []:
        fdi = _safe_int(t.get("toothNumber", t.get("fdi")))
        if fdi is None:
            continue
        fdis.add(fdi)
        for tag in t.get("restorationTags") or t.get("restoration_tags") or []:
            norm = normalize_restoration_tag(tag)
            if norm:
                restorations.add((fdi, norm))

    for r in findings.get("restorations") or []:
        fdi = _safe_int(r.get("toothNumber", r.get("fdi")))
        norm = normalize_restoration_tag(r.get("type") or r.get("clinical_category"))
        if fdi is not None and norm:
            restorations.add((fdi, norm))

    for c in findings.get("caries") or []:
        if not _is_definite_pred_lesion(c):
            continue
        fdi = _safe_int(c.get("toothNumber", c.get("fdi")))
        if fdi is not None:
            lesions.add((fdi, "caries"))

    for p in findings.get("periapicalLesions") or []:
        if not _is_definite_pred_lesion(p):
            continue
        fdi = _safe_int(p.get("toothNumber", p.get("fdi")))
        if fdi is not None:
            lesions.add((fdi, "periapical"))

    return fdis, restorations, lesions


def evaluate_patient_chart(golden_doc: Dict[str, Any], pred_report: Dict[str, Any]) -> Dict[str, Any]:
    """Evaluate patient-level integrated chart accuracy across FDI, restorations, and lesion attribution."""
    gold_fdis, gold_rest, gold_lesions = _extract_from_golden(golden_doc)
    pred_fdis, pred_rest, pred_lesions = _extract_from_pred(pred_report)

    fdi_metrics = compute_set_prf1(gold_fdis, pred_fdis)
    restoration_metrics = compute_set_prf1(gold_rest, pred_rest)
    lesion_metrics = compute_set_prf1(gold_lesions, pred_lesions)

    overall_chart_f1 = round(
        (fdi_metrics["f1"] + restoration_metrics["f1"] + lesion_metrics["f1"]) / 3.0,
        4,
    )

    return {
        "schema_version": "dental_000.patient_chart_eval.v1",
        "fdi_metrics": fdi_metrics,
        "restoration_metrics": restoration_metrics,
        "lesion_metrics": lesion_metrics,
        "overall_chart_f1": overall_chart_f1,
        "counts": {
            "golden_teeth": len(gold_fdis),
            "pred_teeth": len(pred_fdis),
            "golden_restorations": len(gold_rest),
            "pred_restorations": len(pred_rest),
            "golden_lesions": len(gold_lesions),
            "pred_lesions": len(pred_lesions),
        },
    }


def evaluate_cohort(pairs: Iterable[Tuple[Dict[str, Any], Dict[str, Any]]]) -> Dict[str, Any]:
    per_case: List[Dict[str, Any]] = [evaluate_patient_chart(g, p) for g, p in pairs]
    if not per_case:
        return {
            "num_patients": 0,
            "mean_fdi_f1": 0.0,
            "mean_restoration_f1": 0.0,
            "mean_lesion_f1": 0.0,
            "mean_overall_chart_f1": 0.0,
            "cases": [],
        }
    n = float(len(per_case))
    return {
        "num_patients": len(per_case),
        "mean_fdi_f1": round(sum(c["fdi_metrics"]["f1"] for c in per_case) / n, 4),
        "mean_restoration_f1": round(sum(c["restoration_metrics"]["f1"] for c in per_case) / n, 4),
        "mean_lesion_f1": round(sum(c["lesion_metrics"]["f1"] for c in per_case) / n, 4),
        "mean_overall_chart_f1": round(sum(c["overall_chart_f1"] for c in per_case) / n, 4),
        "cases": per_case,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Evaluate patient-level integrated dental chart accuracy.")
    parser.add_argument("--golden", required=True, help="Path to HiTL Golden JSON file")
    parser.add_argument("--pred", required=True, help="Path to Dental_Panoramic_Reader inference report JSON file")
    parser.add_argument("--output", default=None, help="Optional output path to save evaluation JSON")
    args = parser.parse_args()

    golden_doc = json.loads(Path(args.golden).read_text(encoding="utf-8"))
    pred_report = json.loads(Path(args.pred).read_text(encoding="utf-8"))
    result = evaluate_patient_chart(golden_doc, pred_report)

    serialized = json.dumps(result, ensure_ascii=False, indent=2)
    if args.output:
        Path(args.output).write_text(serialized + "\n", encoding="utf-8")
    print(serialized)


if __name__ == "__main__":
    main()
