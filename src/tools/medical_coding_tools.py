"""Medical coding tools for ICD-10, RxNorm, and SNOMED CT lookups."""

import json
from strands import tool
from ..services.medical_coding_api import medical_coding_api
from ..services.bedrock_service import bedrock_service


@tool
def get_icd(diagnosis: str) -> str:
    """Get ICD-10 codes for a given diagnosis."""
    try:
        return medical_coding_api.get_icd10_codes(diagnosis)
    except Exception as e:
        try:
            return bedrock_service.lookup_medical_code(diagnosis, "ICD-10", "Find the most appropriate ICD-10 codes")
        except Exception as inner_e:
            return json.dumps({"error": f"Error: {str(e)}. Fallback: {str(inner_e)}", "diagnosis": diagnosis})


@tool
def get_rx(medication: str) -> str:
    """Get RxNorm codes for a given medication."""
    try:
        return medical_coding_api.get_rxnorm_codes(medication)
    except Exception as e:
        try:
            return bedrock_service.lookup_medical_code(medication, "RxNorm", "Find the most appropriate RxNorm codes")
        except Exception as inner_e:
            return json.dumps({"error": f"Error: {str(e)}. Fallback: {str(inner_e)}", "medication": medication})


@tool
def get_snomed(treatment: str) -> str:
    """Get SNOMED CT codes for a given treatment."""
    try:
        return medical_coding_api.get_snomed_codes(treatment)
    except Exception as e:
        try:
            return bedrock_service.lookup_medical_code(treatment, "SNOMED CT", "Find the most appropriate SNOMED CT codes")
        except Exception as inner_e:
            return json.dumps({"error": f"Error: {str(e)}. Fallback: {str(inner_e)}", "treatment": treatment})


@tool
def link_icd(clinical_text: str) -> str:
    """Extract diagnoses from clinical text and link to ICD-10 codes."""
    prompt = f"""Extract all diagnoses from this clinical text and link to ICD-10 codes.
Output format: [{{"diagnosis": "...", "ICD10_code": "...", "description": "...", "confidence_score": "95%"}}]

Clinical text: {clinical_text}"""

    try:
        return bedrock_service.extract_structured_data(prompt, "diagnoses")
    except Exception as e:
        return json.dumps([{"diagnosis": "Error", "ICD10_code": "Error", "error": str(e), "confidence_score": "0%"}])


@tool
def link_rx(clinical_text: str) -> str:
    """Extract medications from clinical text and link to RxNorm codes."""
    prompt = f"""Extract all medications from this clinical text and link to RxNorm codes.
Output format: [{{"medication": "...", "RxNorm_code": "...", "description": "...", "dosage": "...", "frequency": "...", "confidence_score": "95%"}}]

Clinical text: {clinical_text}"""

    try:
        return bedrock_service.extract_structured_data(prompt, "medications")
    except Exception as e:
        return json.dumps([{"medication": "Error", "RxNorm_code": "Error", "error": str(e), "confidence_score": "0%"}])


@tool
def link_snomed(clinical_text: str) -> str:
    """Extract procedures from clinical text and link to SNOMED CT codes."""
    prompt = f"""Extract all procedures from this clinical text and link to SNOMED CT codes.
Output format: [{{"procedure": "...", "SNOMED_code": "...", "description": "...", "confidence_score": "95%"}}]

Clinical text: {clinical_text}"""

    try:
        return bedrock_service.extract_structured_data(prompt, "procedures")
    except Exception as e:
        return json.dumps([{"procedure": "Error", "SNOMED_code": "Error", "error": str(e), "confidence_score": "0%"}])