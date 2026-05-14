"""Benchmark dataset for ICD-10 testing."""

import pytest


# Sample clinical notes for benchmarking
BENCHMARK_CLINICAL_NOTES = [
    {
        "id": "note_001",
        "text": "Patient presents with chest pain and shortness of breath. History of hypertension. ECG shows ST elevation in leads V1-V4. Assessment: Acute myocardial infarction.",
        "expected_diagnoses": ["Acute myocardial infarction"],
    },
    {
        "id": "note_002", 
        "text": "67-year-old male with type 2 diabetes, BMI 32, presenting with polydipsia, polyuria, and polyphagia. HbA1c 9.2%. Started on Metformin.",
        "expected_diagnoses": ["Type 2 diabetes mellitus"],
    },
    {
        "id": "note_003",
        "text": "Patient with history of COPD presents with productive cough, wheezing, and dyspnea for 3 days. CT scan shows emphysematous changes.",
        "expected_diagnoses": ["Chronic obstructive pulmonary disease", "Emphysema"],
    },
    {
        "id": "note_004",
        "text": "45-year-old female with palpitations, dizziness, irregular heartbeat. ECG shows irregular rhythm with irregular R-R intervals.",
        "expected_diagnoses": ["Atrial fibrillation"],
    },
    {
        "id": "note_005",
        "text": "Patient admitted with sudden onset severe headache, photophobia, neck stiffness. Lumbar puncture shows opening pressure 250mm H2O, CSF glucose 40mg/dL.",
        "expected_diagnoses": ["Bacterial meningitis"],
    },
]


# ICD-10 code expectations
ICD10_BENCHMARK_CODES = [
    {"diagnosis": "Acute myocardial infarction", "expected_code": "I21.0", "category": "Circulatory"},
    {"diagnosis": "Type 2 diabetes mellitus", "expected_code": "E11.9", "category": "Endocrine"},
    {"diagnosis": "COPD", "expected_code": "J44.9", "category": "Respiratory"},
    {"diagnosis": "Atrial fibrillation", "expected_code": "I48.0", "category": "Circulatory"},
    {"diagnosis": "Bacterial meningitis", "expected_code": "G00.9", "category": "Neurological"},
    {"diagnosis": "Hypertension", "expected_code": "I10", "category": "Circulatory"},
    {"diagnosis": "Pneumonia", "expected_code": "J18.9", "category": "Respiratory"},
    {"diagnosis": "Heart failure", "expected_code": "I50.9", "category": "Circulatory"},
    {"diagnosis": "Asthma", "expected_code": "J45.909", "category": "Respiratory"},
    {"diagnosis": "Migraine", "expected_code": "G43.909", "category": "Neurological"},
]


@pytest.fixture
def benchmark_notes():
    """Return benchmark clinical notes."""
    return BENCHMARK_CLINICAL_NOTES


@pytest.fixture
def benchmark_codes():
    """Return benchmark ICD-10 codes."""
    return ICD10_BENCHMARK_CODES


class TestBenchmarkDataset:
    """Tests for benchmark dataset integrity."""

    def test_benchmark_notes_count(self, benchmark_notes):
        """Test we have at least 5 benchmark notes."""
        assert len(benchmark_notes) >= 5

    def test_benchmark_notes_have_expected_fields(self, benchmark_notes):
        """Test each note has required fields."""
        for note in benchmark_notes:
            assert "id" in note
            assert "text" in note
            assert "expected_diagnoses" in note
            assert len(note["text"]) > 50  # Meaningful text length

    def test_benchmark_codes_count(self, benchmark_codes):
        """Test we have at least 10 benchmark codes."""
        assert len(benchmark_codes) >= 10

    def test_benchmark_codes_have_expected_fields(self, benchmark_codes):
        """Test each code has required fields."""
        for code in benchmark_codes:
            assert "diagnosis" in code
            assert "expected_code" in code
            assert "category" in code
            assert code["expected_code"].startswith(("I", "E", "J", "G"))  # Valid ICD-10 prefix
