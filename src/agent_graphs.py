"""Predefined agent graph configurations for medical workflows."""

MEDICAL_PROCESSING_GRAPH = {
    "name": "medical_processing",
    "description": "Document processing pipeline with parallel entity extraction",
    "nodes": [
        {"id": "intake", "agent": "document_processor", "tools": ["process_document"]},
        {"id": "icd_extract", "agent": "icd_coder", "tools": ["get_icd", "link_icd"]},
        {"id": "rx_extract", "agent": "rx_coder", "tools": ["get_rx", "link_rx"]},
        {"id": "snomed_extract", "agent": "snomed_coder", "tools": ["get_snomed", "link_snomed"]},
        {"id": "synthesize", "agent": "synthesizer", "tools": []},
    ],
    "edges": [
        {"from": "intake", "to": "icd_extract"},
        {"from": "intake", "to": "rx_extract"},
        {"from": "intake", "to": "snomed_extract"},
        {"from": "icd_extract", "to": "synthesize"},
        {"from": "rx_extract", "to": "synthesize"},
        {"from": "snomed_extract", "to": "synthesize"},
    ],
}

AGENT_GRAPHS = {
    "medical_processing": MEDICAL_PROCESSING_GRAPH,
}
