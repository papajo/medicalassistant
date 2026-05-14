"""Pytest configuration and fixtures."""

import pytest
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))


@pytest.fixture
def sample_clinical_note():
    """Sample clinical note for testing."""
    return """
    Patient presents with chest pain and shortness of breath.
    History of hypertension and diabetes.
    Medications: Lisinopril 10mg daily, Metformin 500mg twice daily.
    ECG shows ST elevation in leads V1-V4.
    Assessment: Acute myocardial infarction.
    Plan: Admit to ICU, start heparin drip, prepare for cath lab.
    """


@pytest.fixture
def sample_diagnosis():
    """Sample diagnosis for testing."""
    return "Atrial fibrillation"


@pytest.fixture
def sample_medication():
    """Sample medication for testing."""
    return "Lisinopril"
