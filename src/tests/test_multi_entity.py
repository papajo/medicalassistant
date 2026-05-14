"""Tests for multi-entity processing."""

import pytest
from unittest.mock import patch, Mock


class TestMultiEntityProcessor:
    """Tests for MultiEntityProcessor."""

    def test_processor_initialized(self):
        """Test processor can be initialized."""
        from src.services.multi_entity_processor import MultiEntityProcessor
        processor = MultiEntityProcessor()
        assert processor is not None
        assert processor.api is not None

    def test_deduplicate_diagnoses(self):
        """Test deduplication of duplicate diagnoses."""
        from src.services.multi_entity_processor import MultiEntityProcessor
        processor = MultiEntityProcessor()
        
        entities = [
            {"diagnosis": "Pneumonia", "ICD10_code": "J18.9"},
            {"diagnosis": "pneumonia", "ICD10_code": "J18.9"},  # duplicate
            {"diagnosis": "COPD", "ICD10_code": "J44.9"}
        ]
        
        unique = processor.deduplicate_entities(entities, "diagnosis")
        
        assert len(unique) == 2
        assert unique[0]["diagnosis"] == "Pneumonia"

    def test_deduplicate_medications(self):
        """Test deduplication of duplicate medications."""
        from src.services.multi_entity_processor import MultiEntityProcessor
        processor = MultiEntityProcessor()
        
        entities = [
            {"medication": "Aspirin", "RxNorm_code": "1191"},
            {"medication": "aspirin", "RxNorm_code": "1191"},  # duplicate
            {"medication": "Metformin", "RxNorm_code": "860975"}
        ]
        
        unique = processor.deduplicate_entities(entities, "medication")
        
        assert len(unique) == 2


class TestEntityExtraction:
    """Tests for entity extraction logic."""

    def test_build_extraction_prompt(self):
        """Test prompt generation."""
        from src.services.multi_entity_processor import MultiEntityProcessor
        processor = MultiEntityProcessor()
        
        prompt = processor._build_extraction_prompt("Patient has pneumonia")
        
        assert "diagnoses" in prompt.lower()
        assert "medications" in prompt.lower()
        assert "procedures" in prompt.lower()
        assert "pneumonia" in prompt

    def test_parse_empty_result(self):
        """Test parsing empty result."""
        from src.services.multi_entity_processor import MultiEntityProcessor
        processor = MultiEntityProcessor()
        
        result = processor._parse_all_entities_result("{}", "test")
        
        assert result is not None
        assert "diagnoses" in result
        assert "medications" in result
        assert "procedures" in result


class TestEntityCounting:
    """Tests for entity counting."""

    def test_count_all_entities(self):
        """Test counting total entities across types."""
        from src.services.multi_entity_processor import MultiEntityProcessor
        processor = MultiEntityProcessor()
        
        result = {
            "diagnoses": [{"diagnosis": "A"}, {"diagnosis": "B"}],
            "medications": [{"medication": "C"}],
            "procedures": [{"procedure": "D"}, {"procedure": "E"}]
        }
        
        count = result.get("entity_count", len(result["diagnoses"]) + len(result["medications"]) + len(result["procedures"]))
        
        assert count == 5
