"""Data models for medical document processing."""

from dataclasses import dataclass, field
from typing import Optional, List
from datetime import datetime


@dataclass
class Diagnosis:
    """Diagnosis entity with ICD-10 coding."""
    diagnosis: str
    icd10_code: str
    description: str
    confidence_score: str
    source_api: Optional[str] = field(default_factory=lambda: "NLM Clinical Tables")
    alternative_codes: List[dict] = field(default_factory=list)


@dataclass
class Medication:
    """Medication entity with RxNorm coding."""
    medication: str
    rxnorm_code: str
    description: str
    confidence_score: str
    dosage: Optional[str] = None
    frequency: Optional[str] = None
    source_api: Optional[str] = field(default_factory=lambda: "NLM RxNav")


@dataclass
class Procedure:
    """Procedure entity with SNOMED CT coding."""
    procedure: str
    snomed_code: str
    description: str
    confidence_score: str
    source_api: Optional[str] = field(default_factory=lambda: "SNOMED CT Browser")


@dataclass
class ProcessingResult:
    """Document processing result."""
    status: str
    document_id: Optional[str] = None
    extracted_text: Optional[str] = None
    diagnoses: List[Diagnosis] = field(default_factory=list)
    medications: List[Medication] = field(default_factory=list)
    procedures: List[Procedure] = field(default_factory=list)
    processing_metadata: dict = field(default_factory=dict)
    error: Optional[str] = None


@dataclass
class DocumentMetadata:
    """Document metadata."""
    file_path: str
    file_name: str
    file_size: int
    file_type: str
    processing_time_ms: Optional[int] = None
    timestamp: datetime = field(default_factory=datetime.now)
