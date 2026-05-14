"""Benchmark dataset for RxNorm testing."""

import pytest


# Medication benchmark data
RXNORM_BENCHMARK = [
    {"medication": "Lisinopril", "expected_code": "314076", "category": "ACE Inhibitor"},
    {"medication": "Metformin", "expected_code": "860975", "category": "Antidiabetic"},
    {"medication": "Amlodipine", "expected_code": "329528", "category": "Calcium Channel Blocker"},
    {"medication": "Omeprazole", "expected_code": "402037", "category": "Proton Pump Inhibitor"},
    {"medication": "Atorvastatin", "expected_code": "617312", "category": "Statin"},
    {"medication": "Metoprolol", "expected_code": "866924", "category": "Beta Blocker"},
    {"medication": "Levothyroxine", "expected_code": "966247", "category": "Thyroid Hormone"},
    {"medication": "Prednisone", "expected_code": "312961", "category": "Corticosteroid"},
    {"medication": "Amoxicillin", "expected_code": "723", "category": "Antibiotic"},
    {"medication": "Albuterol", "expected_code": "745679", "category": "Bronchodilator"},
]


# Clinical notes with medications
MEDICATION_CLINICAL_NOTES = [
    {
        "id": "med_note_001",
        "text": "Patient is taking Lisinopril 10mg daily for hypertension. Also Metformin 500mg twice daily for diabetes management.",
        "expected_medications": [{"name": "Lisinopril", "dosage": "10mg", "frequency": "daily"}, {"name": "Metformin", "dosage": "500mg", "frequency": "twice daily"}],
    },
    {
        "id": "med_note_002",
        "text": "65-year-old with COPD on Albuterol inhaler PRN, Prednisone 20mg daily, and Omeprazole 20mg daily for reflux.",
        "expected_medications": [{"name": "Albuterol", "frequency": "PRN"}, {"name": "Prednisone", "dosage": "20mg", "frequency": "daily"}, {"name": "Omeprazole", "dosage": "20mg", "frequency": "daily"}],
    },
    {
        "id": "med_note_003",
        "text": "Post-MI patient discharged on Metoprolol 25mg BID, Atorvastatin 80mg daily, Aspirin 81mg daily, Clopidogrel 75mg daily.",
        "expected_medications": [{"name": "Metoprolol", "dosage": "25mg", "frequency": "BID"}, {"name": "Atorvastatin", "dosage": "80mg", "frequency": "daily"}],
    },
]


@pytest.fixture
def rxnorm_benchmark():
    """Return RxNorm benchmark data."""
    return RXNORM_BENCHMARK


@pytest.fixture
def medication_notes():
    """Return clinical notes with medications."""
    return MEDICATION_CLINICAL_NOTES


class TestRxNormBenchmark:
    """Tests for RxNorm benchmark dataset."""

    def test_benchmark_count(self, rxnorm_benchmark):
        """Test we have 10 benchmark medications."""
        assert len(rxnorm_benchmark) == 10

    def test_benchmark_structure(self, rxnorm_benchmark):
        """Test benchmark has required fields."""
        for med in rxnorm_benchmark:
            assert "medication" in med
            assert "expected_code" in med
            assert "category" in med
            assert med["expected_code"].isdigit()

    def test_medication_notes_count(self, medication_notes):
        """Test we have at least 3 clinical notes with medications."""
        assert len(medication_notes) >= 3

    def test_medication_notes_structure(self, medication_notes):
        """Test medication notes have required fields."""
        for note in medication_notes:
            assert "id" in note
            assert "text" in note
            assert "expected_medications" in note
            assert len(note["expected_medications"]) > 0
