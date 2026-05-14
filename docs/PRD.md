# Medical Document Processing Assistant - Product Requirements Document

**Version**: 1.0
**Status**: Draft
**Author**: Claude AI
**Date**: 2026-05-14

---

## 1. Executive Summary

### Problem Statement

Healthcare providers spend 2-4 hours daily manually reviewing clinical documents, extracting diagnoses, medications, and procedures, then manually mapping them to standardized medical codes (ICD-10, RxNorm, SNOMED CT). This manual process is error-prone (estimated 7-10% coding error rate) and delays downstream billing, research, and EHR integration.

### Proposed Solution

An AI-powered Medical Document Processing Assistant that automatically extracts clinical entities from medical documents and enriches them with standardized medical codes. The system will leverage LLMs via Amazon Bedrock for intelligent document understanding, with fallback to validated medical terminology APIs for code lookup accuracy.

### Success Criteria

| KPI | Target | Measurement Method |
|-----|--------|-------------------|
| Entity Extraction Accuracy | >= 92% F1 score | Benchmark against 500 annotated clinical notes |
| Coding Precision | >= 95% code match accuracy | Cross-validation with medical coders |
| Processing Time | < 30 seconds per document | P95 latency under load |
| API Fallback Success | >= 99.5% availability | Uptime monitoring |
| User Satisfaction | >= 4.5/5.0 NPS | Post-processing surveys |

---

## 2. User Experience & Functionality

### User Personas

| Persona | Role | Primary Use Case |
|---------|------|------------------|
| **Dr. Sarah Chen** | Emergency Medicine Physician | Rapid triage document processing for incoming patients |
| **Marcus Williams** | Medical Coder | Batch processing of discharge summaries for billing |
| **Dr. Emily Rodriguez** | Clinical Researcher | Extracting structured data from clinical notes for studies |
| **IT Admin Lisa Park** | Hospital Systems Administrator | API integration with existing EHR infrastructure |

### User Stories

#### Story 1: Clinical Note Analysis
**As a** physician
**I want to** paste a clinical note and instantly receive structured diagnoses with ICD-10 codes
**So that** I can verify coding accuracy before submission and reduce administrative burden

**Acceptance Criteria:**
- [ ] Text input up to 10,000 characters processed within 15 seconds
- [ ] Returns structured JSON with diagnosis, ICD-10 code, description, confidence score
- [ ] Supports multiple diagnoses in single note
- [ ] Handles ambiguous or partial information gracefully with confidence indicators

#### Story 2: Document Processing
**As a** medical coder
**I want to** upload PDF documents (discharge summaries, pathology reports)
**So that** I can extract and code all billable entities automatically

**Acceptance Criteria:**
- [ ] Accepts PDF, JPEG, PNG, TIFF formats up to 50MB
- [ ] Extracts text from scanned/image-based documents via OCR
- [ ] Returns complete entity list with all three code systems (ICD-10, RxNorm, SNOMED CT)
- [ ] Maintains original document reference in output for audit trail

#### Story 3: Batch Processing
**As a** medical coder
**I want to** process multiple documents in sequence
**So that** I can handle high-volume coding workflows efficiently

**Acceptance Criteria:**
- [ ] Process up to 100 documents per batch job
- [ ] Progress indication during batch processing
- [ ] Individual error handling - one failure doesn't stop batch
- [ ] Summary report with success/failure counts and aggregate statistics

#### Story 4: API Integration
**As an** IT Administrator
**I want to** integrate this tool with our EHR system via REST API
**So that** document processing happens automatically within clinical workflows

**Acceptance Criteria:**
- [ ] RESTful API endpoint for document submission
- [ ] JSON response format compatible with HL7 FHIR standards
- [ ] Authentication via API keys with configurable expiration
- [ ] Rate limiting of 100 requests/minute per API key
- [ ] Webhook notification on job completion

### Non-Goals

The following are explicitly **NOT** in scope for v1.0:

- **EHR System Integration**: Direct connection to Epic/Cerner/Apex is out of scope; API provides FHIR-compatible output for future integration
- **Real-time Clinical Decision Support**: The tool provides coding assistance, not diagnostic recommendations
- **Medical Billing Submission**: No direct claim submission capability; output is for coder review only
- **Multi-language Support**: Initial release is English-only
- **Mobile Interface**: Web/desktop CLI only in v1.0
- **Historical Record Processing**: No retroactive batch processing of legacy records

---

## 3. AI System Requirements

### Tool Requirements

#### Core Tools (Strands Agent Framework)

| Tool | Purpose | Input | Output |
|------|---------|-------|--------|
| `process_document` | Extract text from PDFs/images | File path | Raw text content |
| `get_icd` | Lookup ICD-10 codes by diagnosis term | Diagnosis string | JSON array of matching codes |
| `get_rx` | Lookup RxNorm codes by medication name | Medication string | JSON array of matching codes |
| `get_snomed` | Lookup SNOMED CT codes by procedure term | Procedure string | JSON array of matching codes |
| `link_icd` | Extract diagnoses from text and link to ICD-10 | Clinical text | JSON array of diagnoses with codes |
| `link_rx` | Extract medications from text and link to RxNorm | Clinical text | JSON array of medications with codes |
| `link_snomed` | Extract procedures from text and link to SNOMED CT | Clinical text | JSON array of procedures with codes |
| `file_read` | Read document content for processing | File path | File text content |

#### External API Dependencies

| API | Purpose | Auth Required | SLA Target |
|-----|---------|---------------|------------|
| NLM Clinical Tables (ICD-10) | ICD-10 code lookup | No | 99.9% |
| NLM RxNav (RxNorm) | Medication code lookup | No | 99.9% |
| SNOMED CT Browser | Procedure code lookup | No (basic) | 99.5% |
| Amazon Bedrock (Claude Sonnet) | LLM inference for extraction | AWS IAM | 99.5% |

#### Bedrock Configuration

```python
# Model: anthropic.claude-3-sonnet-20240229-v1:0 (configurable via env)
max_tokens: 4096  # For document extraction
max_tokens: 2048  # For structured data extraction
temperature: 0.1   # Low temperature for deterministic outputs
```

### Evaluation Strategy

#### Entity Extraction Quality

| Metric | Target | Benchmark Dataset |
|--------|--------|-------------------|
| Precision | >= 0.90 | 500 annotated clinical notes |
| Recall | >= 0.90 | 500 annotated clinical notes |
| F1 Score | >= 0.92 | 500 annotated clinical notes |
| Entity Type Accuracy | >= 95% | Per entity type (diagnosis/medication/procedure) |

#### Code Assignment Quality

| Metric | Target | Validation Method |
|--------|--------|-------------------|
| Code Correctness | >= 95% | Medical coder cross-validation |
| Code Completeness | >= 98% | Automated completeness check |
| Confidence Calibration | >= 0.85 | Brier score on confidence vs accuracy |

#### Regression Testing

- **Daily Smoke Tests**: Run sample document through all processing paths
- **Weekly Benchmark**: Full 500-document benchmark with trend tracking
- **Pre-deploy Validation**: All KPIs must meet targets before production release

---

## 4. Technical Specifications

### Architecture Overview

```
┌─────────────────────────────────────────────────────────────────────────┐
│                           User Interface Layer                          │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐  ┌──────────────┐  │
│  │  CLI Tool   │  │  Web API    │  │  Batch Job  │  │  Webhook     │  │
│  │  (main.py)  │  │  (FastAPI)  │  │  Processor  │  │  Notifier    │  │
│  └──────┬──────┘  └──────┬──────┘  └──────┬──────┘  └──────┬───────┘  │
└─────────┼────────────────┼────────────────┼────────────────┼──────────┘
          │                │                │                │
          └────────────────┴────────┬──────┴────────────────┘
                                     │
┌────────────────────────────────────┼───────────────────────────────────┐
│                        Agent Orchestration Layer                       │
│                           ┌─────────┴─────────┐                        │
│                           │   Medical Agent   │                        │
│                           │   (Strands)       │                        │
│                           └─────────┬─────────┘                        │
└─────────────────────────────────────┼───────────────────────────────────┘
                                      │
┌─────────────────────────────────────┼───────────────────────────────────┐
│                           Tool Layer                                    │
│  ┌──────────────┐ ┌──────────────┐ ┌──────────────┐ ┌───────────────┐  │
│  │   Document   │ │    ICD-10    │ │    RxNorm    │ │   SNOMED CT   │  │
│  │  Processor   │ │   Lookup     │ │   Lookup     │ │    Lookup      │  │
│  └──────────────┘ └──────────────┘ └──────────────┘ └───────────────┘  │
│         │                │              │                │           │
└─────────┼────────────────┼──────────────┼────────────────┼────────────┘
          │                │              │                │
┌─────────┼────────────────┼──────────────┼────────────────┼────────────┐
│         │        External Service Layer │                │             │
│         │    ┌─────────────┬─────────────┴──────────────┐ │             │
│         │    │   Amazon   │                             │ │             │
│         │    │   Bedrock  │                             │ │             │
│         │    └─────────────┘                             │ │             │
│         │                                                 │ │             │
│    ┌────┴────┐  ┌──────────────┐ ┌──────────────┐ ┌─────┴───────────┐  │
│    │  PyPDF   │  │ NLM Clinical │ │ NLM RxNav    │ │ SNOMED Browser  │  │
│    │ (fallback│  │   Tables     │ │              │ │     API         │  │
│    └──────────┘  └──────────────┘ └──────────────┘ └────────────────┘  │
│                                                                         │
└─────────────────────────────────────────────────────────────────────────┘
```

### Component Responsibilities

#### Medical Agent (`main.py`)
- Orchestrates tool selection and execution flow
- Maintains conversation context for multi-turn interactions
- Aggregates results from multiple coding tools
- Formats final output for user consumption

#### Document Processor (`document_processor.py`)
- Validates input file types and sizes
- Routes to Bedrock (OCR/images) or PyPDF (text PDFs)
- Handles encoding and formatting of extracted text
- Returns raw text or structured error

#### Medical Coding Tools (`medical_coding_tools.py`)
- Primary: External medical terminology APIs
- Fallback: Bedrock LLM inference for code assignment
- All tools return JSON-serialized results
- Includes confidence scores for downstream decision-making

### Data Models

#### Document Processing Response
```json
{
  "status": "success",
  "document_id": "uuid-v4",
  "extracted_text": "...",
  "entities": {
    "diagnoses": [...],
    "medications": [...],
    "procedures": [...]
  },
  "processing_metadata": {
    "model_used": "bedrock/claude-sonnet",
    "processing_time_ms": 2340,
    "fallback_used": false
  }
}
```

#### Entity Schema (Diagnosis Example)
```json
{
  "diagnosis": "Atrial fibrillation",
  "ICD10_code": "I48.0",
  "description": "Paroxysmal atrial fibrillation",
  "confidence_score": "95%",
  "source_api": "NLM Clinical Tables",
  "alternative_codes": [
    {"code": "I48.1", "description": "Persistent atrial fibrillation"}
  ]
}
```

### Integration Points

#### REST API Endpoints

| Method | Endpoint | Purpose |
|--------|----------|---------|
| POST | `/api/v1/documents/process` | Submit document for processing |
| GET | `/api/v1/documents/{id}/status` | Check processing status |
| GET | `/api/v1/documents/{id}/result` | Retrieve processing results |
| POST | `/api/v1/batch/jobs` | Submit batch processing job |
| GET | `/api/v1/batch/jobs/{id}` | Get batch job status |

#### Authentication

- **API Keys**: Primary authentication method
- **Key Format**: `mdp_key_{uuid}` with SHA-256 hash stored
- **Expiration**: Configurable (default 90 days)
- **Scopes**: `read`, `write`, `batch`, `admin`

#### Webhook Configuration

```json
{
  "url": "https://client.system/webhook",
  "events": ["document.completed", "document.failed", "batch.completed"],
  "secret": "client-provided-signing-secret",
  "retry_policy": {
    "max_attempts": 3,
    "backoff": "exponential"
  }
}
```

### Security & Privacy

#### Data Handling

| Data Type | Handling | Compliance |
|-----------|----------|------------|
| Medical Text | Processed in-memory, not persisted | HIPAA Safe Harbor |
| Document Files | Temporary storage, deleted after processing | HIPAA Safe Harbor |
| API Keys | Hashed storage, transmitted via TLS only | OWASP |
| Processing Logs | Anonymized, no PHI retained | HIPAA §164.514(b) |

#### Security Controls

- **Encryption**: TLS 1.3 for all API communications
- **Authentication**: API keys with SHA-256 hashing
- **Authorization**: Role-based access control (RBAC)
- **Audit Logging**: Immutable log of all API calls
- **Rate Limiting**: Per-key and per-IP limits
- **Input Validation**: Strict schema validation on all inputs

#### HIPAA Compliance Checklist

- [ ] Business Associate Agreement (BAA) with AWS
- [ ] PHI never logged or persisted beyond processing
- [ ] De-identification of any data used for system improvement
- [ ] Access controls and audit logging enabled
- [ ] Encryption at rest and in transit

---

## 5. Risks & Roadmap

### Phased Rollout

#### Phase 1: MVP (Weeks 1-4)
**Goal**: Single-user CLI tool with core functionality

Deliverables:
- Document processing (PDF, image OCR)
- Single-diagnosis extraction with ICD-10
- Basic CLI interface
- Unit tests (>80% coverage)

Success Criteria:
- Process sample document end-to-end
- Code accuracy >= 85%
- No P0/P1 bugs

#### Phase 1.1: Enhanced CLI (Weeks 5-6)
**Goal**: Full multi-entity extraction

Deliverables:
- All three code systems (ICD-10, RxNorm, SNOMED CT)
- Batch processing for CLI
- Improved error handling
- Performance optimization

Success Criteria:
- P95 latency < 30 seconds
- All KPIs at 90% of targets

#### Phase 2: API Layer (Weeks 7-10)
**Goal**: Production-ready REST API

Deliverables:
- FastAPI endpoints with OpenAPI docs
- API key authentication
- Rate limiting
- Webhook notifications
- Health check endpoints

Success Criteria:
- 99.9% API availability
- All non-goals remain out of scope

#### Phase 2.1: API Security Hardening (Weeks 11-12)
**Goal**: Enterprise-ready security

Deliverables:
- OAuth 2.0 integration (optional)
- IP allowlisting
- Enhanced audit logging
- Penetration testing

Success Criteria:
- Pass security audit
- HIPAA compliance documentation

#### Phase 3: Scale & Optimize (Weeks 13-16)
**Goal**: Production deployment ready

Deliverables:
- Load testing and optimization
- Auto-scaling infrastructure
- Comprehensive monitoring/alerting
- Documentation and runbooks

Success Criteria:
- All KPIs at 100% of targets
- Zero critical vulnerabilities

### Technical Risks

| Risk | Likelihood | Impact | Mitigation |
|------|------------|--------|------------|
| **External API downtime** | Medium | High | Bedrock fallback with explicit confidence degradation |
| **Bedrock latency spikes** | Low | Medium | Async processing with timeout/retry |
| **OCR quality issues** | Medium | Medium | Multi-pass extraction with confidence scoring |
| **Code accuracy below target** | Medium | High | Confidence thresholds with manual review flagging |
| **HIPAA compliance gap** | Low | Critical | Early legal review and BAA setup |
| **Cost overruns (Bedrock)** | Medium | Medium | Request caching, batch optimization, cost alerts |

### Monitoring & Observability

#### Key Metrics

| Metric | Alert Threshold | Dashboard |
|--------|-----------------|-----------|
| API Availability | < 99.5% | Primary dashboard |
| P95 Latency | > 30 seconds | Performance dashboard |
| Error Rate | > 5% | Error tracking dashboard |
| Bedrock Cost | > 150% of budget | Cost monitoring |
| Code Accuracy | < 90% | Quality dashboard |

---

## 6. Appendix

### A. Reference Documentation

- [Strands Agents Framework](https://github.com/strands-agents/strands-sdk)
- [NLM Clinical Tables API - ICD-10](https://clinicaltables.nlm.nih.gov/apidoc/icd10cm/v3/doc.html)
- [NLM RxNav API](https://lhncbc.nlm.nih.gov/RxNav/APIs/RxNormAPIs.html)
- [SNOMED CT Browser API](https://browser.ihtsdotools.org/)
- [Amazon Bedrock - Claude Sonnet](https://docs.aws.amazon.com/bedrock/)

### B. Glossary

| Term | Definition |
|------|------------|
| **ICD-10** | International Classification of Diseases, 10th Revision - diagnosis codes |
| **RxNorm** | Normalized naming system for clinical drugs - medication codes |
| **SNOMED CT** | Systematized Nomenclature of Medicine - Clinical Terms - procedure codes |
| **FHIR** | Fast Healthcare Interoperability Resources - healthcare data standard |
| **PHI** | Protected Health Information - HIPAA-defined health data |
| **BAA** | Business Associate Agreement - HIPAA compliance contract |

### C. Self-Evaluation Criteria

This PRD will be rated against the following 5-star criteria:

1. **Completeness** - All schema sections present and filled
2. **Measurability** - All requirements have concrete, testable metrics
3. **Feasibility** - Scope is achievable within defined constraints
4. **Clarity** - Unambiguous language, no jargon without definition
5. **Actionability** - A developer could implement from this document alone