# Medical Document Processing Assistant - Production Plan

## Project Goal
Transform the prototype Medical Document Processing Assistant into a production-ready application using free/open-source alternatives to paid APIs.

## Current Status: IN PROGRESS - Phase 1 Complete

---

## Phase 1: Discovery & Analysis ✅ COMPLETE

**Completed:**
- [x] Read and analyzed CLAUDE.md, README.md
- [x] Reviewed main.py, src structure, API, tools, services
- [x] Identified key gaps: Bedrock dependency, API not wired, no deployment
- [x] Found free alternatives already planned in .env.example

---

## Phase 2: Design & Architecture

**Status: IN PROGRESS**

### Free LLM Architecture Decision

| Provider | Pros | Cons | Use Case |
|----------|------|------|----------|
| **Ollama** | Free, local, privacy | Limited model size | Primary for production |
| **HuggingFace** | Large models, API tier | Rate limits on free tier | Fallback/backup |
| **LM Studio** | GUI, easy setup | Desktop only | Development |

**Decision:** Use Ollama as primary with HuggingFace inference API as fallback.

### Architecture Components

```
┌─────────────────────────────────────────────────────────────┐
│                    PRESENTATION LAYER                      │
├─────────────────────────────────────────────────────────────┤
│  CLI (main.py)  │  FastAPI (src/api/main.py)  │  Streamlit  │
└─────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────┐
│                    PROCESSING LAYER                         │
├─────────────────────────────────────────────────────────────┤
│  DocumentProcessor  │  MedicalCodingService  │  Agent    │
│  - OCR (Tesseract)  │  - ICD-10 (NLM API)     │  (Strands) │
│  - PDF (PyPDF2)     │  - RxNorm (NLM API)     │            │
│  - Ollama fallback  │  - SNOMED (Browser)    │            │
└─────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────┐
│                    LLM PROVIDER LAYER                       │
├─────────────────────────────────────────────────────────────┤
│  Ollama (local)  │  HuggingFace Inference  │  (Bedrock)  │
│  - qwen2.5-coder │  - Medical models       │  (disabled) │
└─────────────────────────────────────────────────────────────┘
```

### Tasks for Phase 2:

- [ ] Finalize architecture diagram
- [ ] Select specific Ollama model for medical coding
- [ ] Design fallback chain (Ollama → HuggingFace → NLM APIs only)
- [ ] Create API specification (OpenAPI)

---

## Phase 3: Implementation - Free LLM Integration

**Status: PENDING**

### 3.1 Replace Bedrock with Ollama

**Tasks:**
- [ ] Create `src/services/ollama_service.py` - Ollama client wrapper
- [ ] Update `src/services/bedrock_service.py` → `llm_service.py` (unified)
- [ ] Add model selection (qwen2.5-coder:7b for coding tasks)
- [ ] Implement streaming responses
- [ ] Add proper error handling and retries

### 3.2 Add HuggingFace Fallback

**Tasks:**
- [ ] Create `src/services/huggingface_service.py`
- [ ] Implement inference API client
- [ ] Add rate limiting and retry logic
- [ ] Configure free tier limits

### 3.3 Document Processing Enhancement

**Tasks:**
- [ ] Enhance OCR with Tesseract (already in requirements)
- [ ] Add pdf2image for better PDF handling
- [ ] Create preprocessing pipeline
- [ ] Add text cleaning and normalization

---

## Phase 4: API Completion & Production Hardening

**Status: PENDING**

### 4.1 Wire API to Processing

**Tasks:**
- [ ] Connect `/documents/process` to actual processing pipeline
- [ ] Implement async processing with background tasks
- [ ] Add WebSocket for real-time progress
- [ ] Implement proper error responses

### 4.2 Security Hardening

**Tasks:**
- [ ] Add input validation (Pydantic models)
- [ ] Implement rate limiting
- [ ] Add request/response logging
- [ ] Create audit trail for HIPAA
- [ ] Add API key authentication

### 4.3 Error Handling & Reliability

**Tasks:**
- [ ] Implement global exception handler
- [ ] Add retry logic with exponential backoff
- [ ] Create proper error response schemas
- [ ] Add health check with dependency verification

---

## Phase 5: Deployment & DevOps

**Status: PENDING**

### 5.1 Docker Containerization

**Tasks:**
- [ ] Create Dockerfile (multi-stage build)
- [ ] Create docker-compose.yml for local dev
- [ ] Add nginx for reverse proxy
- [ ] Configure health checks

### 5.2 CI/CD Pipeline

**Tasks:**
- [ ] Create GitHub Actions workflow
- [ ] Add linting (ruff, mypy)
- [ ] Add testing (pytest with coverage)
- [ ] Add security scanning (bandit, safety)
- [ ] Configure Docker build and push

### 5.3 Infrastructure

**Tasks:**
- [ ] Create deployment configs (K8s Helm chart optional)
- [ ] Add environment configuration
- [ ] Set up monitoring (Prometheus + Grafana)
- [ ] Configure logging (structured JSON)

---

## Phase 6: Testing & Quality Assurance

**Status: PENDING**

### 6.1 Test Coverage

**Tasks:**
- [ ] Run existing tests, fix failures
- [ ] Add integration tests for API
- [ ] Add end-to-end tests
- [ ] Add performance benchmarks

### 6.2 Medical Coding Accuracy

**Tasks:**
- [ ] Create test dataset with known diagnoses
- [ ] Benchmark ICD-10 accuracy
- [ ] Benchmark RxNorm accuracy
- [ ] Benchmark SNOMED CT accuracy
- [ ] Document accuracy metrics

---

## Phase 7: Documentation & Delivery

**Status: PENDING**

### 7.1 User Documentation

**Tasks:**
- [ ] Update README with new architecture
- [ ] Create quickstart guide
- [ ] Create API documentation (Swagger/OpenAPI)
- [ ] Create deployment guide

### 7.2 Developer Documentation

**Tasks:**
- [ ] Update CLAUDE.md with new patterns
- [ ] Create architecture decision records (ADRs)
- [ ] Add contribution guidelines

---

## Key Decisions Log

| Decision | Date | Rationale |
|----------|------|-----------|
| Use Ollama as primary LLM | - | Free, local, privacy-compliant |
| Keep NLM APIs as fallback | - | Already free, no auth needed |
| Disable Bedrock by default | - | Cost reduction, user opt-in |
| Use FastAPI for API | - | Already in use, production-ready |

---

## Risks & Mitigations

| Risk | Impact | Mitigation |
|------|--------|------------|
| Ollama model quality | Medium | Add HuggingFace fallback |
| OCR accuracy | High | Use multiple methods + manual review |
| HIPAA compliance | High | Add audit logging, encryption |
| Rate limits (HF) | Medium | Cache responses, queue system |

---

## Success Metrics

- [ ] API responds in < 3 seconds (local Ollama)
- [ ] Medical coding accuracy > 90%
- [ ] 100% test pass rate
- [ ] Docker image < 500MB
- [ ] Zero AWS/Bedrock dependencies by default