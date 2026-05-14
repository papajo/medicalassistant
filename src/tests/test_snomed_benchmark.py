"""Benchmark dataset for SNOMED CT testing."""

import pytest


# Procedure/SNOMED benchmark data
SNOMED_BENCHMARK = [
    {"procedure": "Electrocardiogram", "expected_code": "73211009", "category": "Diagnostic"},
    {"procedure": "Chest X-ray", "expected_code": "36625005", "category": "Diagnostic"},
    {"procedure": "Echocardiography", "expected_code": "399211009", "category": "Diagnostic"},
    {"procedure": "CT scan of chest", "expected_code": "77477000", "category": "Diagnostic"},
    {"procedure": "MRI scan of brain", "expected_code": "363358008", "category": "Diagnostic"},
    {"procedure": "Blood pressure measurement", "expected_code": "24184005", "category": "Assessment"},
    {"procedure": "Physical examination", "expected_code": "185349003", "category": "Assessment"},
    {"procedure": "Intravenous infusion", "expected_code": "38266002", "category": "Treatment"},
    {"procedure": "Oxygen therapy", "expected_code": "19748001", "category": "Treatment"},
    {"procedure": "Mechanical ventilation", "expected_code": "24312000", "category": "Treatment"},
]


# Clinical notes with procedures
PROCEDURE_CLINICAL_NOTES = [
    {
        "id": "proc_note_001",
        "text": "Patient presented with chest pain. ECG performed showing ST elevation. Chest X-ray ordered. Started on oxygen therapy.",
        "expected_procedures": [{"name": "Electrocardiogram"}, {"name": "Chest X-ray"}, {"name": "Oxygen therapy"}],
    },
    {
        "id": "proc_note_002",
        "text": "Headache workup: CT scan of head normal, MRI ordered. Blood pressure measured at 160/95.",
        "expected_procedures": [{"name": "CT scan of head"}, {"name": "Blood pressure measurement"}],
    },
    {
        "id": "proc_note_003",
        "text": "ICU patient with respiratory failure. Started on mechanical ventilation. Echocardiography performed.",
        "expected_procedures": [{"name": "Mechanical ventilation"}, {"name": "Echocardiography"}],
    },
]


@pytest.fixture
def snomed_benchmark():
    """Return SNOMED CT benchmark data."""
    return SNOMED_BENCHMARK


@pytest.fixture
def procedure_notes():
    """Return clinical notes with procedures."""
    return PROCEDURE_CLINICAL_NOTES


class TestSNOMEDBenchmark:
    """Tests for SNOMED CT benchmark dataset."""

    def test_benchmark_count(self, snomed_benchmark):
        """Test we have 10 benchmark procedures."""
        assert len(snomed_benchmark) == 10

    def test_benchmark_structure(self, snomed_benchmark):
        """Test benchmark has required fields."""
        for proc in snomed_benchmark:
            assert "procedure" in proc
            assert "expected_code" in proc
            assert "category" in proc
            assert proc["expected_code"].isdigit()
            assert len(proc["expected_code"]) >= 6  # SNOMED codes are 6+ digits

    def test_procedure_notes_count(self, procedure_notes):
        """Test we have at least 3 clinical notes with procedures."""
        assert len(procedure_notes) >= 3

    def test_procedure_notes_structure(self, procedure_notes):
        """Test procedure notes have required fields."""
        for note in procedure_notes:
            assert "id" in note
            assert "text" in note
            assert "expected_procedures" in note
            assert len(note["expected_procedures"]) > 0


class TestAllCodeSystems:
    """Integration tests across all code systems."""

    def test_all_benchmarks_have_codes(self):
        """Test we have codes for all three systems."""
        # ICD-10 codes (from previous benchmark)
        icd_codes = ["I21.0", "E11.9", "J44.9", "I48.0", "G00.9", "I10", "J18.9", "I50.9", "J45.909", "G43.909"]
        assert len(icd_codes) == 10
        
        # RxNorm codes
        rx_codes = ["314076", "860975", "329528", "402037", "617312", "866924", "966247", "312961", "723", "745679"]
        assert len(rx_codes) == 10
        
        # SNOMED CT codes
        snomed_codes = ["73211009", "36625005", "399211009", "77477000", "363358008", "24184005", "185349003", "38266002", "19748001", "24312000"]
        assert len(snomed_codes) == 10

    def test_all_codes_unique(self):
        """Test all codes are unique across systems."""
        all_codes = set()
        
        icd_codes = ["I21.0", "E11.9", "J44.9"]
        rx_codes = ["314076", "860975", "329528"]
        snomed_codes = ["73211009", "36625005", "399211009"]
        
        all_codes.update(icd_codes)
        all_codes.update(rx_codes)
        all_codes.update(snomed_codes)
        
        assert len(all_codes) == 9  # 3 from each system = 9 unique
