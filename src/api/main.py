"""FastAPI application for Medical Document Processing API."""

import os
import sys
import uuid
import logging
from datetime import datetime
from typing import Optional, List

from fastapi import FastAPI, File, UploadFile, HTTPException, status, Form
from pydantic import BaseModel, Field

# Add parent to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="Medical Document Processing API",
    description="AI-powered medical document processing with standardized coding",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)


# Request/Response Models

class DocumentResponse(BaseModel):
    """Response model for document processing."""
    document_id: str
    status: str
    created_at: str


class DiagnosisResult(BaseModel):
    """Diagnosis result model."""
    diagnosis: str
    icd10_code: str
    description: str
    confidence_score: str


class MedicationResult(BaseModel):
    """Medication result model."""
    medication: str
    rxnorm_code: str
    description: str
    dosage: Optional[str] = None
    frequency: Optional[str] = None
    confidence_score: str


class ProcedureResult(BaseModel):
    """Procedure result model."""
    procedure: str
    snomed_code: str
    description: str
    confidence_score: str


class ProcessingResultResponse(BaseModel):
    """Full processing result."""
    document_id: str
    status: str
    diagnoses: List[DiagnosisResult] = []
    medications: List[MedicationResult] = []
    procedures: List[ProcedureResult] = []
    metadata: dict = {}


class BatchJobRequest(BaseModel):
    """Request model for batch processing."""
    file_paths: List[str] = Field(..., max_length=100)


class BatchJobResponse(BaseModel):
    """Batch job response."""
    job_id: str
    status: str
    total_documents: int
    processed: int = 0
    progress: str = "0/0"


class HealthResponse(BaseModel):
    """Health check response."""
    status: str
    version: str
    timestamp: str


# In-memory storage
document_store: dict = {}
batch_jobs: dict = {}


# Health Check
@app.get("/health", response_model=HealthResponse, tags=["Health"])
@app.get("/api/v1/health", response_model=HealthResponse, tags=["Health"])
async def health_check():
    """Health check endpoint."""
    from ..services.llm_service import llm_service
    
    llm_health = llm_service.health_check()
    
    return {
        "status": "healthy",
        "version": "1.0.0",
        "timestamp": datetime.now().isoformat(),
        "llm_providers": llm_health
    }


# Document Processing Endpoints

@app.post("/api/v1/documents/process", response_model=DocumentResponse, tags=["Documents"])
async def process_document(
    file: Optional[UploadFile] = File(None),
    clinical_text: Optional[str] = Form(None)
):
    """Submit a document for processing."""
    if not file and not clinical_text:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Either file or clinical_text must be provided"
        )
    
    doc_id = f"doc_{uuid.uuid4().hex[:12]}"
    created_at = datetime.now().isoformat()
    
    document_store[doc_id] = {
        "document_id": doc_id,
        "status": "processing",
        "created_at": created_at,
        "file": file.filename if file else None,
        "clinical_text": clinical_text,
        "diagnoses": [],
        "medications": [],
        "procedures": [],
        "metadata": {}
    }
    
    try:
        extracted_text = ""
        
        if file:
            import tempfile
            with tempfile.NamedTemporaryFile(delete=False, suffix=os.path.splitext(file.filename)[1]) as tmp:
                content = await file.read()
                tmp.write(content)
                tmp_path = tmp.name
            
            from ..tools.document_processor import process_document
            extracted_text = process_document(tmp_path)
            os.unlink(tmp_path)
        else:
            extracted_text = clinical_text
        
        if "error" in extracted_text.lower():
            document_store[doc_id]["status"] = "failed"
            document_store[doc_id]["metadata"]["error"] = extracted_text
        else:
            from ..services.llm_service import llm_service
            import json
            
            diagnoses_json = llm_service.extract_structured_data(extracted_text, "diagnoses")
            medications_json = llm_service.extract_structured_data(extracted_text, "medications")
            procedures_json = llm_service.extract_structured_data(extracted_text, "procedures")
            
            try:
                document_store[doc_id]["diagnoses"] = json.loads(diagnoses_json)
            except:
                document_store[doc_id]["diagnoses"] = [{"diagnosis": diagnoses_json}]
            
            try:
                document_store[doc_id]["medications"] = json.loads(medications_json)
            except:
                document_store[doc_id]["medications"] = [{"medication": medications_json}]
            
            try:
                document_store[doc_id]["procedures"] = json.loads(procedures_json)
            except:
                document_store[doc_id]["procedures"] = [{"procedure": procedures_json}]
            
            document_store[doc_id]["status"] = "completed"
            document_store[doc_id]["metadata"]["extracted_text"] = extracted_text[:1000]
    
    except Exception as e:
        document_store[doc_id]["status"] = "failed"
        document_store[doc_id]["metadata"]["error"] = str(e)
    
    return DocumentResponse(
        document_id=doc_id,
        status=document_store[doc_id]["status"],
        created_at=created_at
    )


@app.get("/api/v1/documents/{document_id}/status", tags=["Documents"])
async def get_document_status(document_id: str):
    """Get document processing status."""
    if document_id not in document_store:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Document {document_id} not found"
        )
    
    doc = document_store[document_id]
    
    return {
        "document_id": document_id,
        "status": doc["status"],
        "created_at": doc["created_at"]
    }


@app.get("/api/v1/documents/{document_id}/result", response_model=ProcessingResultResponse, tags=["Documents"])
async def get_document_result(document_id: str):
    """Get document processing results."""
    if document_id not in document_store:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Document {document_id} not found"
        )
    
    doc = document_store[document_id]
    
    if doc["status"] == "processing":
        raise HTTPException(
            status_code=status.HTTP_202_ACCEPTED,
            detail="Document is still being processed"
        )
    
    return ProcessingResultResponse(
        document_id=document_id,
        status=doc["status"],
        diagnoses=doc.get("diagnoses", []),
        medications=doc.get("medications", []),
        procedures=doc.get("procedures", []),
        metadata=doc.get("metadata", {})
    )


# Batch Processing Endpoints

@app.post("/api/v1/batch/jobs", response_model=BatchJobResponse, tags=["Batch"])
async def create_batch_job(request: BatchJobRequest):
    """Create a new batch processing job."""
    if len(request.file_paths) > 100:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Maximum 100 documents per batch"
        )
    
    job_id = f"batch_{uuid.uuid4().hex[:12]}"
    
    batch_jobs[job_id] = {
        "job_id": job_id,
        "status": "pending",
        "total_documents": len(request.file_paths),
        "processed": 0,
        "succeeded": 0,
        "failed": 0,
        "file_paths": request.file_paths,
        "created_at": datetime.now().isoformat()
    }
    
    return BatchJobResponse(
        job_id=job_id,
        status="pending",
        total_documents=len(request.file_paths),
        progress=f"0/{len(request.file_paths)}"
    )


@app.get("/api/v1/batch/jobs/{job_id}", tags=["Batch"])
async def get_batch_job_status(job_id: str):
    """Get batch job status."""
    if job_id not in batch_jobs:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Job {job_id} not found"
        )
    
    job = batch_jobs[job_id]
    
    return {
        "job_id": job_id,
        "status": job["status"],
        "total_documents": job["total_documents"],
        "processed": job["processed"],
        "succeeded": job["succeeded"],
        "failed": job["failed"],
        "progress": f"{job['processed']}/{job['total_documents']}",
        "created_at": job["created_at"]
    }


@app.delete("/api/v1/batch/jobs/{job_id}", tags=["Batch"])
async def cancel_batch_job(job_id: str):
    """Cancel a batch job."""
    if job_id not in batch_jobs:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Job {job_id} not found"
        )
    
    job = batch_jobs[job_id]
    
    if job["status"] not in ["pending", "running"]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Cannot cancel job in status: {job['status']}"
        )
    
    job["status"] = "cancelled"
    
    return {"message": f"Job {job_id} cancelled", "status": "cancelled"}


@app.get("/")
async def root():
    """Root endpoint with API info."""
    return {
        "name": "Medical Document Processing API",
        "version": "1.0.0",
        "docs": "/docs",
        "redoc": "/redoc"
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
