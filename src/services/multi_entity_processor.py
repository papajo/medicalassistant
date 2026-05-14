"""Multi-entity processing service for extracting all code types simultaneously."""

import json
from typing import List, Dict, Any, Optional
from ..services.medical_coding_api import medical_coding_api
from ..services.bedrock_service import bedrock_service


class MultiEntityProcessor:
    """Processor for extracting all entity types from clinical text."""

    def __init__(self):
        self.api = medical_coding_api
        self.bedrock = bedrock_service

    def extract_all_entities(self, clinical_text: str) -> Dict[str, Any]:
        """
        Extract diagnoses, medications, and procedures from clinical text.

        Args:
            clinical_text: The clinical text to analyze

        Returns:
            Dictionary with diagnoses, medications, procedures, and metadata
        """
        # Use Bedrock to extract all entities in one pass
        prompt = self._build_extraction_prompt(clinical_text)
        
        try:
            result = self.bedrock.extract_structured_data(prompt, "all_entities")
            return self._parse_all_entities_result(result, clinical_text)
        except Exception as e:
            # Fallback to sequential extraction
            return self._sequential_extraction(clinical_text)

    def _build_extraction_prompt(self, clinical_text: str) -> str:
        """Build prompt for extracting all entity types."""
        return f"""
Extract all medical entities from the following clinical text. 
For each entity type, provide a JSON array with the specified fields.

DIAGNOSES:
- Extract all diagnoses, conditions, and diseases
- Format: [{{"diagnosis": "...", "ICD10_code": "...", "description": "...", "confidence_score": "95%"}}]

MEDICATIONS:
- Extract all medications including name, dosage, and frequency
- Format: [{{"medication": "...", "RxNorm_code": "...", "description": "...", "dosage": "...", "frequency": "...", "confidence_score": "95%"}}]

PROCEDURES:
- Extract all procedures, treatments, and clinical actions
- Format: [{{"procedure": "...", "SNOMED_code": "...", "description": "...", "confidence_score": "95%"}}]

Return the complete response with all three arrays.
Clinical text: {clinical_text}
"""

    def _parse_all_entities_result(self, result: str, original_text: str) -> Dict[str, Any]:
        """Parse the Bedrock response into structured entity dict."""
        try:
            import re
            
            # Try to extract JSON arrays from response
            diagnoses = []
            medications = []
            procedures = []
            
            # Look for diagnosis array
            diag_match = re.search(r'diagnoses.*?\[(.*?)\]', result, re.DOTALL | re.IGNORECASE)
            if diag_match:
                try:
                    diagnoses = json.loads(f"[{diag_match.group(1)}]")
                except:
                    diagnoses = []
            
            # Look for medication array
            med_match = re.search(r'medications.*?\[(.*?)\]', result, re.DOTALL | re.IGNORECASE)
            if med_match:
                try:
                    medications = json.loads(f"[{med_match.group(1)}]")
                except:
                    medications = []
            
            # Look for procedure array
            proc_match = re.search(r'procedures.*?\[(.*?)\]', result, re.DOTALL | re.IGNORECASE)
            if proc_match:
                try:
                    procedures = json.loads(f"[{proc_match.group(1)}]")
                except:
                    procedures = []
            
            return {
                "status": "success",
                "diagnoses": diagnoses,
                "medications": medications,
                "procedures": procedures,
                "source": "bedrock",
                "entity_count": len(diagnoses) + len(medications) + len(procedures)
            }
            
        except Exception as e:
            return self._sequential_extraction(original_text)

    def _sequential_extraction(self, clinical_text: str) -> Dict[str, Any]:
        """Fallback: extract entities sequentially using individual APIs."""
        diagnoses = []
        medications = []
        procedures = []
        
        # Extract diagnoses using link_icd
        try:
            icd_result = self.api.get_icd10_codes("")
            # Use Bedrock for extraction if clinical text provided
            icd_result = self.bedrock.extract_structured_data(
                f"Extract diagnoses from: {clinical_text}", "diagnoses"
            )
            diagnoses = self._parse_entity_list(icd_result, "diagnosis", "ICD10_code")
        except:
            pass
        
        # Extract medications
        try:
            rx_result = self.bedrock.extract_structured_data(
                f"Extract medications from: {clinical_text}", "medications"
            )
            medications = self._parse_entity_list(rx_result, "medication", "RxNorm_code")
        except:
            pass
        
        # Extract procedures
        try:
            snomed_result = self.bedrock.extract_structured_data(
                f"Extract procedures from: {clinical_text}", "procedures"
            )
            procedures = self._parse_entity_list(snomed_result, "procedure", "SNOMED_code")
        except:
            pass
        
        return {
            "status": "partial" if diagnoses or medications or procedures else "failed",
            "diagnoses": diagnoses,
            "medications": medications,
            "procedures": procedures,
            "source": "sequential",
            "entity_count": len(diagnoses) + len(medications) + len(procedures)
        }

    def _parse_entity_list(self, result: str, primary_field: str, code_field: str) -> List[Dict]:
        """Parse entity list from JSON result."""
        import re
        entities = []
        
        try:
            # Try direct JSON parse
            parsed = json.loads(result)
            if isinstance(parsed, list):
                entities = parsed
            elif isinstance(parsed, dict) and "items" in parsed:
                entities = parsed["items"]
        except:
            # Try regex extraction
            match = re.search(r'\[(.*?)\]', result, re.DOTALL)
            if match:
                try:
                    entities = json.loads(f"[{match.group(1)}]")
                except:
                    pass
        
        return entities

    def deduplicate_entities(self, entities: List[Dict], entity_type: str) -> List[Dict]:
        """Remove duplicate entities based on name/code."""
        seen = set()
        unique = []
        
        for entity in entities:
            if entity_type == "diagnosis":
                key = entity.get("diagnosis", "").lower()
            elif entity_type == "medication":
                key = entity.get("medication", "").lower()
            else:
                key = entity.get("procedure", "").lower()
            
            if key and key not in seen:
                seen.add(key)
                unique.append(entity)
        
        return unique


multi_entity_processor = MultiEntityProcessor()
