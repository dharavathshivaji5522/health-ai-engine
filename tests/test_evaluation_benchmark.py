import pytest
from scripts.evaluate_pipeline import (
    evaluate_classification,
    evaluate_terminology,
    evaluate_entity_extraction,
    evaluate_validation_and_safety,
    evaluate_fhir_conformance,
    run_evaluation,
)


def test_benchmark_classification_accuracy():
    metrics = evaluate_classification()
    assert metrics["accuracy"] >= 0.85, f"Classification accuracy below threshold: {metrics['accuracy']}"
    assert metrics["total_samples"] >= 7


def test_benchmark_terminology_normalization_rate():
    metrics = evaluate_terminology()
    assert metrics["accuracy"] >= 0.90, f"Terminology normalization rate below threshold: {metrics['accuracy']}"
    assert metrics["correct_mappings"] >= 18


def test_benchmark_entity_extraction_f1():
    metrics = evaluate_entity_extraction()
    assert metrics["overall_f1"] >= 0.95, f"Entity extraction F1 below threshold: {metrics['overall_f1']}"
    assert metrics["patient_identification_accuracy"] == 1.0


def test_benchmark_validation_and_safety_checks():
    metrics = evaluate_validation_and_safety()
    assert metrics["valid_case_passed"] is True
    assert metrics["outlier_detection_active"] is True


def test_benchmark_fhir_conformance_and_bundle():
    metrics = evaluate_fhir_conformance()
    assert metrics["fhir_bundle_valid"] is True
    assert metrics["conversion_success_rate"] == 1.0
    assert "Patient" in metrics["resources_generated"]
    assert "MedicationRequest" in metrics["resources_generated"]
    assert "Observation" in metrics["resources_generated"]


def test_full_pipeline_composite_benchmark():
    res = run_evaluation()
    assert res["composite_score"] >= 95.0, f"Composite score below 95: {res['composite_score']}"
