"""Medical terminology API service for ICD-10, RxNorm, and SNOMED CT."""

import json
import requests
import xml.etree.ElementTree as ET
from typing import List, Dict, Any, Optional
from ..utils.config import config


class MedicalCodingAPI:
    """Service for medical terminology API lookups."""

    def get_icd10_codes(self, diagnosis: str) -> str:
        """
        Get ICD-10 codes for a diagnosis using NLM Clinical Tables API.

        Args:
            diagnosis: Medical diagnosis to look up

        Returns:
            JSON string with matching ICD-10 codes
        """
        params = {
            "terms": diagnosis,
            "sf": "code,name",
            "df": "code,name",
            "maxResults": 5
        }

        try:
            response = requests.get(config.api.icd10_api_url, params=params)

            if response.status_code == 200:
                data = response.json()
                results = []

                if len(data) >= 4:
                    codes = data[3]
                    descriptions = data[2]

                    for i, code in enumerate(codes):
                        if i < len(descriptions):
                            confidence = f"{max(95 - (i * 5), 70)}%"
                            results.append({
                                "diagnosis": diagnosis,
                                "ICD10_code": code,
                                "description": descriptions[i],
                                "confidence_score": confidence
                            })

                return json.dumps(results)
            else:
                return json.dumps([{
                    "diagnosis": diagnosis,
                    "error": f"API error: {response.status_code}",
                    "confidence_score": "0%"
                }])

        except Exception as e:
            return json.dumps([{
                "diagnosis": diagnosis,
                "error": f"Error querying ICD-10 API: {str(e)}",
                "confidence_score": "0%"
            }])

    def get_rxnorm_codes(self, medication: str) -> str:
        """
        Get RxNorm codes for a medication using NLM RxNav API.

        Args:
            medication: Medication name to look up

        Returns:
            JSON string with matching RxNorm codes
        """
        try:
            params = {"name": medication}
            response = requests.get(config.api.rxnorm_api_url, params=params)

            if response.status_code != 200:
                return json.dumps([{
                    "medication": medication,
                    "error": f"API error: {response.status_code}",
                    "confidence_score": "0%"
                }])

            root = ET.fromstring(response.content)
            rxcui_elements = root.findall(".//rxnormId")

            if not rxcui_elements:
                return json.dumps([{
                    "medication": medication,
                    "RxNorm_code": "Not found",
                    "confidence_score": "0%"
                }])

            results = []

            for i, rxcui_element in enumerate(rxcui_elements[:3]):
                rxcui = rxcui_element.text
                info_url = config.api.rxnorm_info_url.format(rxcui=rxcui)
                info_response = requests.get(info_url)

                concept_name = medication
                if info_response.status_code == 200:
                    info_root = ET.fromstring(info_response.content)
                    for concept in info_root.findall(".//conceptProperties"):
                        name_elem = concept.find("name")
                        tty_elem = concept.find("tty")
                        if name_elem and tty_elem and tty_elem.text in ["SCD", "IN", "BN"]:
                            concept_name = name_elem.text
                            break

                confidence = f"{max(95 - (i * 5), 70)}%"
                results.append({
                    "medication": medication,
                    "RxNorm_code": rxcui,
                    "description": concept_name,
                    "confidence_score": confidence
                })

            return json.dumps(results)

        except Exception as e:
            return json.dumps([{
                "medication": medication,
                "error": f"Error querying RxNorm API: {str(e)}",
                "confidence_score": "0%"
            }])

    def get_snomed_codes(self, treatment: str) -> str:
        """Get SNOMED CT codes for a treatment."""
        search_url = f"{config.api.snomed_api_url}/search"

        params = {
            "term": treatment,
            "activeFilter": True,
            "offset": 0,
            "limit": 5,
            "branch": "MAIN/SNOMEDCT-US",
            "language": "en",
            "returnIdField": True,
            "returnFsnField": True,
            "returnPtField": True
        }

        try:
            response = requests.get(search_url, params=params)

            if response.status_code == 200:
                data = response.json()
                results = []

                if "items" in data and data["items"]:
                    for i, item in enumerate(data["items"]):
                        concept_id = item.get("conceptId")
                        fsn = item.get("fsn", {}).get("term", "")
                        pt = item.get("pt", {}).get("term", "")

                        confidence = f"{max(95 - (i * 5), 70)}%"
                        results.append({
                            "procedure": treatment,
                            "SNOMED_code": concept_id,
                            "description": pt or fsn,
                            "confidence_score": confidence
                        })

                    return json.dumps(results)

                return json.dumps([{
                    "procedure": treatment,
                    "SNOMED_code": "Not found",
                    "confidence_score": "0%"
                }])

            return json.dumps([{
                "procedure": treatment,
                "error": f"API error: {response.status_code}",
                "confidence_score": "0%"
            }])

        except Exception as e:
            return json.dumps([{
                "procedure": treatment,
                "error": f"Error querying SNOMED CT API: {str(e)}",
                "confidence_score": "0%"
            }])


medical_coding_api = MedicalCodingAPI()