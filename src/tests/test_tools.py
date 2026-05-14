"""Tests for individual tools."""

import pytest
from unittest.mock import patch, Mock
import os


class TestProcessDocumentTool:
    """Tests for process_document tool."""

    def test_process_document_is_tool(self):
        """Test process_document is a valid Strands tool."""
        from src.tools.document_processor import process_document
        assert hasattr(process_document, '__name__')

    def test_nonexistent_file_returns_error(self):
        """Test nonexistent file returns error."""
        from src.tools.document_processor import process_document
        
        result = process_document("/nonexistent/path/file.pdf")
        
        assert "error" in result.lower()

    def test_supported_formats_list(self):
        """Test all supported formats are defined."""
        from src.utils.config import config
        
        expected = (".pdf", ".jpg", ".jpeg", ".png", ".tiff", ".bmp")
        assert config.processing.supported_formats == expected


class TestMedicalCodingTools:
    """Tests for medical coding tools."""

    @patch('src.services.medical_coding_api.requests.get')
    def test_get_icd_calls_api(self, mock_get):
        """Test get_icd calls the API."""
        from src.tools.medical_coding_tools import get_icd
        
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.json.return_value = [5, [], ["Test"], ["A00"]]
        mock_get.return_value = mock_response
        
        get_icd("test diagnosis")
        
        mock_get.assert_called_once()

    @patch('src.services.medical_coding_api.requests.get')
    def test_get_rx_calls_api(self, mock_get):
        """Test get_rx calls the API."""
        from src.tools.medical_coding_tools import get_rx
        
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.content = b'<rxnormIdList><rxnormId>123</rxnormId></rxnormIdList>'
        mock_get.return_value = mock_response
        mock_get.side_effect = [mock_response, mock_response]
        
        get_rx("aspirin")
        
        assert mock_get.call_count >= 1


class TestLinkTools:
    """Tests for link_* tools."""

    def test_link_icd_accepts_text(self):
        """Test link_icd accepts clinical text."""
        from src.tools.medical_coding_tools import link_icd
        
        try:
            result = link_icd("Patient has hypertension")
            assert result is not None
        except TypeError:
            pytest.fail("link_icd should accept a string argument")

    def test_link_rx_accepts_text(self):
        """Test link_rx accepts clinical text."""
        from src.tools.medical_coding_tools import link_rx
        
        try:
            result = link_rx("Patient takes Metformin")
            assert result is not None
        except TypeError:
            pytest.fail("link_rx should accept a string argument")

    def test_link_snomed_accepts_text(self):
        """Test link_snomed accepts clinical text."""
        from src.tools.medical_coding_tools import link_snomed
        
        try:
            result = link_snomed("ECG performed")
            assert result is not None
        except TypeError:
            pytest.fail("link_snomed should accept a string argument")


class TestToolOutputFormat:
    """Tests for tool output format."""

    @patch('src.services.medical_coding_api.requests.get')
    def test_get_icd_output_is_json(self, mock_get):
        """Test get_icd returns valid JSON string."""
        from src.tools.medical_coding_tools import get_icd
        
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.json.return_value = [5, [], ["Test"], ["A00"]]
        mock_get.return_value = mock_response
        
        result = get_icd("test")
        
        import json
        try:
            parsed = json.loads(result)
            assert isinstance(parsed, list)
        except json.JSONDecodeError:
            pytest.fail("get_icd should return valid JSON")
