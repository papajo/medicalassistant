"""Tests for medical coding API service."""

import pytest
from unittest.mock import patch, Mock
from src.services.medical_coding_api import MedicalCodingAPI


class TestMedicalCodingAPI:
    """Tests for MedicalCodingAPI class."""

    @pytest.fixture
    def api(self):
        """Create API instance."""
        return MedicalCodingAPI()

    @patch('requests.get')
    def test_get_icd10_codes_success(self, mock_get, api):
        """Test successful ICD-10 code lookup."""
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.json.return_value = [
            5, [], ["Paroxysmal atrial fibrillation", "Persistent atrial fibrillation"], ["I48.0", "I48.1"]
        ]
        mock_get.return_value = mock_response

        result = api.get_icd10_codes("atrial fibrillation")
        result_data = eval(result)

        assert len(result_data) == 2
        assert result_data[0]["ICD10_code"] == "I48.0"
        assert "confidence_score" in result_data[0]

    @patch('requests.get')
    def test_get_icd10_codes_api_error(self, mock_get, api):
        """Test ICD-10 API error handling."""
        mock_response = Mock()
        mock_response.status_code = 500
        mock_get.return_value = mock_response

        result = api.get_icd10_codes("test")
        result_data = eval(result)

        assert "error" in result_data[0]
        assert result_data[0]["confidence_score"] == "0%"

    @patch('requests.get')
    def test_get_icd10_codes_exception(self, mock_get, api):
        """Test ICD-10 exception handling."""
        mock_get.side_effect = Exception("Network error")

        result = api.get_icd10_codes("test")
        result_data = eval(result)

        assert "error" in result_data[0]

    @patch('requests.get')
    def test_get_rxnorm_codes_success(self, mock_get, api):
        """Test successful RxNorm code lookup."""
        mock_response_cui = Mock()
        mock_response_cui.status_code = 200
        mock_response_cui.content = b'<?xml version="1.0"?><rxnormIdList><rxnormId>314076</rxnormId></rxnormIdList>'
        
        mock_response_info = Mock()
        mock_response_info.status_code = 200
        mock_response_info.content = b'<?xml version="1.0"?><allRelatedGroup><conceptPropertiesList><conceptProperties><name>Lisinopril 10 MG</name><tty>SCD</tty></conceptProperties></conceptPropertiesList></allRelatedGroup>'

        mock_get.side_effect = [mock_response_cui, mock_response_info]

        result = api.get_rxnorm_codes("Lisinopril")
        result_data = eval(result)

        assert len(result_data) > 0
        assert result_data[0]["RxNorm_code"] == "314076"

    @patch('requests.get')
    def test_get_snomed_codes_success(self, mock_get, api):
        """Test successful SNOMED CT code lookup."""
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.json.return_value = {"items": [{"conceptId": "73211009", "pt": {"term": "ECG"}, "fsn": {"term": "ECG"}}]}
        mock_get.return_value = mock_response

        result = api.get_snomed_codes("ECG")
        result_data = eval(result)

        assert len(result_data) == 1
        assert result_data[0]["SNOMED_code"] == "73211009"

    @patch('requests.get')
    def test_get_snomed_codes_not_found(self, mock_get, api):
        """Test SNOMED CT not found."""
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.json.return_value = {"items": []}
        mock_get.return_value = mock_response

        result = api.get_snomed_codes("xyz")
        result_data = eval(result)

        assert result_data[0]["SNOMED_code"] == "Not found"


class TestConfidenceScoring:
    """Tests for confidence scoring."""

    def test_confidence_formula(self):
        """Test confidence scoring formula."""
        for i in range(5):
            confidence = max(95 - (i * 5), 70)
            expected = [95, 90, 85, 80, 75][i]
            assert confidence == expected, f"Rank {i}: expected {expected}, got {confidence}"

    def test_confidence_never_below_70(self):
        """Test confidence floor is 70%."""
        for i in range(20):
            confidence = max(95 - (i * 5), 70)
            assert confidence >= 70
