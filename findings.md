# Research Findings - Free LLM Alternatives

## 1. Ollama (PRIMARY - Recommended)

### Overview
- Local LLM runtime - runs entirely on your machine
- No API costs, no internet required after download
- Privacy-friendly (data never leaves your machine)

### Recommended Models for Medical Coding

| Model | Size | Strengths | Download Command |
|-------|------|-----------|------------------|
| **qwen2.5-coder:7b** | 4.7GB | Excellent code/structured output | `ollama pull qwen2.5-coder:7b` |
| **llama3.2:3b** | 2GB | Good general purpose | `ollama pull llama3.2:3b` |
| **mistral:7b** | 4.1GB | Fast, good reasoning | `ollama pull mistral` |
| **phi3.5:3.8b** | 2.3GB | Lightweight, Microsoft-backed | `ollama pull phi3.5` |

### Integration Approach
```python
# Simple Ollama client
import ollama

response = ollama.chat(
    model='qwen2.5-coder:7b',
    messages=[{
        'role': 'user',
        'content': 'Extract diagnoses from: Patient has Type 2 diabetes...'
    }]
)
```

### Pros
- ✅ Completely free
- ✅ Runs locally (privacy/HIPAA friendly)
- ✅ No rate limits
- ✅ Good structured output with qwen2.5-coder

### Cons
- ❌ Requires local compute (RAM 8GB+ recommended)
- ❌ Initial setup required
- ❌ Smaller models than cloud alternatives

---

## 2. HuggingFace Inference API (FALLBACK)

### Overview
- Free tier: 1000 requests/month
- Large selection of models
- API-based (no local setup)

### Recommended Models

| Model | Type | Use Case |
|-------|------|----------|
| **microsoft/BiomedNLP-PubMedBERT** | Medical | Biomedical text understanding |
| **meta-llama/Llama-3.2-1B** | General | General purpose |
| **Qwen/Qwen2.5-7B-Instruct** | General | Instruction following |

### Integration
```python
from huggingface_hub import InferenceClient

client = InferenceClient("microsoft/BiomedNLP-PubMedBERT")
result = client.text_generation(prompt, max_new_tokens=512)
```

### Pros
- ✅ Large medical-specific models available
- ✅ No local hardware needed
- ✅ Easy API integration

### Cons
- ❌ Rate limits on free tier
- ❌ Data leaves your machine (privacy concern)
- ❌ Token limits per request

---

## 3. LM Studio (Development Alternative)

### Overview
- Desktop GUI for running LLMs
- Easy model management
- Built-in API server

### Use Case
- Development/testing
- Model comparison
- Quick prototyping

---

## 4. OCR Alternatives (Free)

### Current: AWS Bedrock (Paid)
### Alternatives:

| Tool | Type | Cost | Notes |
|------|------|------|-------|
| **Tesseract** | OCR | Free | Good for printed text |
| **PaddleOCR** | OCR | Free | Better accuracy, Chinese support |
| **EasyOCR** | OCR | Free | Deep learning based |
| **PyPDF2** | Text extraction | Free | For text-based PDFs |

**Decision:** Use Tesseract + PyPDF2 as primary, EasyOCR as fallback

---

## 5. Medical APIs (All Free - No Changes Needed)

| API | Endpoint | Auth | Status |
|-----|----------|------|--------|
| ICD-10 (NLM) | `clinicaltables.nlm.nih.gov/api/icd10cm/v3/search` | None | ✅ Working |
| RxNorm (NLM) | `rxnav.nlm.nih.gov/REST/rxcui` | None | ✅ Working |
| SNOMED CT | `browser.ihtsdotools.org/snowstorm` | Optional | ✅ Working |

---

## Architecture Decision: Fallback Chain

```
Request → Ollama (local) → HuggingFace API → NLM APIs only (no LLM)
     │              │              │
     ▼              ▼              ▼
 Success       Success        Success (basic codes only)
     │              │              │
     ▼              ▼              ▼
 Return         Return         Return with warning
```

---

## Implementation Priority

1. **Ollama Integration** - Replace Bedrock calls
2. **Tesseract OCR** - Add to document processor
3. **HuggingFace Fallback** - Add as backup
4. **API Wiring** - Connect FastAPI to processing

---

## Code Changes Required

### Files to Create:
- `src/services/ollama_service.py` - New
- `src/services/huggingface_service.py` - New

### Files to Modify:
- `src/services/bedrock_service.py` → `src/services/llm_service.py` - Refactor
- `src/tools/medical_coding_tools.py` - Update imports
- `src/api/main.py` - Wire to processing
- `.env` - Set default to ollama

### Files to Test:
- All existing tests (15+ test files)
- New integration tests for Ollama
- OCR accuracy tests

---

## Estimated Timeline

| Phase | Duration | Key Deliverable |
|-------|-----------|-----------------|
| Phase 2: Design | 1 day | Architecture finalized |
| Phase 3: Ollama | 2 days | Working local LLM |
| Phase 4: API | 2 days | Production API |
| Phase 5: Deploy | 2 days | Docker + CI/CD |
| Phase 6: Testing | 1 day | 90%+ coverage |
| Phase 7: Docs | 1 day | Complete docs |

**Total: ~9 days for production-ready system**

---

## Open Questions

1. **Model Selection:** Should we use qwen2.5-coder (better at structured output) or llama3.2 (more general)?
   - Recommendation: qwen2.5-coder for medical coding tasks

2. **Privacy Requirements:** Is local-only processing required (HIPAA)?
   - If yes, Ollama only. If no, can add HuggingFace fallback.

3. **Performance:** Is 3-second response time acceptable?
   - With qwen2.5-coder:7b on decent hardware: ~2-5 seconds
   - With smaller model: ~1-2 seconds

4. **Scalability:** Need to handle multiple concurrent requests?
   - Ollama supports concurrent requests
   - May need queue system for high load