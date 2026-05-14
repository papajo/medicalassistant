"""Tests for data models."""

import pytest
from datetime import datetime
from src.models.schemas import Diagnosis, Medication, Procedure, ProcessingResult


class TestDiagnosis:
    def test_diagnosis_creation(self):
        diagnosis = Diagnosis(
            diagnosis="Atrial fibrillation",
            icd10_code="I48.0",
            description="Paroxysmal atrial fibrillation",
            confidence_score="95%"
        )
        assert diagnosis.diagnosis == "Atrial fibrillation"
        assert diagnosis.icd10_code == "I48.0"
        assert diagnosis.confidence_score == "95%"


class TestMedication:
    def test_medication_creation(self):
        medication = Medication(
            medication="Lisinopril",
            rxnorm_code="314076",
            description="Lisinopril 10 MG Oral Tablet",
            dosage="10mg",
            frequency="daily",
            confidence_score="95%"
        )
        assert medication.medication == "Lisinopril"
        assert medication.dosage == "10mg"
        assert medication.frequency == "daily"


class TestProcedure:
    def test_procedure_creation(self):
        procedure = Procedure(
            procedure="ECG",
            snomed_code="73211009",
            description="Electrocardiogram",
            confidence_score="95%"
        )
        assert procedure.procedure == "ECG"
        assert procedure.snomed_code == "73211009"


class TestProcessingResult:
    def test_processing_result_creation(self):
        result = ProcessingResult(
            status="success",
            document_id="test-123",
            extracted_text="Sample text"
        )
        assert result.status == "success"
        assert result.document_id == "test-123"
        assert len(result.diagnoses) == 0
        assert len(result.medications) == 0
        assert len(result.procedures) == 0
