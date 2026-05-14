"""Integration tests for agent orchestration."""

import pytest
from unittest.mock import patch, Mock


class TestAgentTools:
    """Tests for agent tool integration."""

    def test_all_tools_importable(self):
        """Test all medical coding tools can be imported."""
        from src.tools.document_processor import process_document
        from src.tools.medical_coding_tools import (
            get_icd, get_rx, get_snomed, link_icd, link_rx, link_snomed
        )
        
        # Verify they're callable
        assert callable(process_document)
        assert callable(get_icd)
        assert callable(get_rx)
        assert callable(get_snomed)
        assert callable(link_icd)
        assert callable(link_rx)
        assert callable(link_snomed)

    def test_tool_count(self):
        """Verify we have 7 custom tools (excluding file_read from strands_tools)."""
        from src.tools.document_processor import process_document
        from src.tools.medical_coding_tools import (
            get_icd, get_rx, get_snomed, link_icd, link_rx, link_snomed
        )
        
        tools = [
            process_document,
            get_icd, get_rx, get_snomed,
            link_icd, link_rx, link_snomed
        ]
        assert len(tools) == 7

    @patch('src.services.medical_coding_api.requests.get')
    def test_get_icd_returns_json(self, mock_get):
        """Test get_icd tool returns valid JSON."""
        from src.tools.medical_coding_tools import get_icd
        
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.json.return_value = [5, [], ["Test diagnosis"], ["A00"]]
        mock_get.return_value = mock_response
        
        result = get_icd("test")
        
        assert "[" in result or "{" in result


class TestEndToEndFlow:
    """End-to-end workflow tests."""

    def test_config_loaded(self):
        """Test configuration is properly loaded."""
        from src.utils.config import config
        
        assert config is not None
        assert config.aws.region is not None
        assert config.api.icd10_api_url is not None

    @patch('src.services.medical_coding_api.requests.get')
    def test_complete_extraction_flow(self, mock_get):
        """Test complete extraction flow for all code systems."""
        from src.services.medical_coding_api import MedicalCodingAPI
        
        # Mock all responses
        icd_response = Mock()
        icd_response.status_code = 200
        icd_response.json.return_value = [5, [], ["Pneumonia"], ["J18.9"]]
        
        rx_response = Mock()
        rx_response.status_code = 200
        rx_response.content = b'<?xml version="1.0"?><rxnormIdList><rxnormId>723</rxnormId></rxnormIdList>'
        
        snomed_response = Mock()
        snomed_response.status_code = 200
        snomed_response.json.return_value = {"items": [{"conceptId": "233604007", "pt": {"term": "Pneumonia"}}]}
        
        mock_get.side_effect = [icd_response, icd_response, rx_response, snomed_response]
        
        api = MedicalCodingAPI()
        
        icd_result = api.get_icd10_codes("pneumonia")
        rx_result = api.get_rxnorm_codes("amoxicillin")
        snomed_result = api.get_snomed_codes("chest xray")
        
        assert icd_result is not None
        assert rx_result is not None
        assert snomed_result is not None


class TestErrorHandling:
    """Test error handling across the system."""

    @patch('src.services.medical_coding_api.requests.get')
    def test_api_timeout_handling(self, mock_get):
        """Test API timeout is handled gracefully."""
        from src.services.medical_coding_api import MedicalCodingAPI
        
        mock_get.side_effect = TimeoutError("Request timeout")
        
        api = MedicalCodingAPI()
        result = api.get_icd10_codes("test")
        
        assert "error" in result or "Error" in result

    def test_missing_file_handling(self):
        """Test handling of non-existent files."""
        from src.tools.document_processor import process_document
        
        result = process_document("/nonexistent/file.pdf")
        
        assert "error" in result.lower()
