"""Batch processing service for processing multiple documents."""

import os
import json
import uuid
from typing import List, Dict, Any, Optional
from datetime import datetime
from concurrent.futures import ThreadPoolExecutor, as_completed
import time


class BatchJob:
    """Represents a batch processing job."""

    def __init__(self, job_id: str):
        self.job_id = job_id
        self.status = "pending"
        self.total_documents = 0
        self.processed = 0
        self.succeeded = 0
        self.failed = 0
        self.results = []
        self.started_at = None
        self.completed_at = None
        self.errors = []

    def to_dict(self) -> Dict:
        return {
            "job_id": self.job_id,
            "status": self.status,
            "total_documents": self.total_documents,
            "processed": self.processed,
            "succeeded": self.succeeded,
            "failed": self.failed,
            "progress": f"{self.processed}/{self.total_documents}",
            "started_at": self.started_at.isoformat() if self.started_at else None,
            "completed_at": self.completed_at.isoformat() if self.completed_at else None
        }


class BatchProcessor:
    """Service for batch processing multiple documents."""

    def __init__(self, max_workers: int = 5, max_per_batch: int = 100):
        self.max_workers = max_workers
        self.max_per_batch = max_per_batch
        self.jobs: Dict[str, BatchJob] = {}

    def create_job(self, file_paths: List[str]) -> Dict:
        """Create a new batch processing job."""
        if len(file_paths) > self.max_per_batch:
            raise ValueError(f"Maximum {self.max_per_batch} documents per batch")
        
        if not file_paths:
            raise ValueError("No files provided")
        
        job_id = f"batch_{uuid.uuid4().hex[:12]}"
        job = BatchJob(job_id)
        job.total_documents = len(file_paths)
        
        self.jobs[job_id] = job
        
        return job.to_dict()

    def process_job(self, job_id: str, process_func) -> Dict:
        """Process a batch job."""
        if job_id not in self.jobs:
            return {"error": f"Job {job_id} not found"}
        
        job = self.jobs[job_id]
        job.status = "running"
        job.started_at = datetime.now()
        
        file_paths = job.results  # This will be populated when job is created
        
        results = []
        
        with ThreadPoolExecutor(max_workers=self.max_workers) as executor:
            future_to_path = {
                executor.submit(process_func, path): path 
                for path in file_paths
            }
            
            for future in as_completed(future_to_path):
                path = future_to_path[future]
                job.processed += 1
                
                try:
                    result = future.result()
                    job.succeeded += 1
                    results.append({
                        "file": path,
                        "status": "success",
                        "result": result
                    })
                except Exception as e:
                    job.failed += 1
                    job.errors.append({
                        "file": path,
                        "error": str(e)
                    })
                    results.append({
                        "file": path,
                        "status": "failed",
                        "error": str(e)
                    })
        
        job.status = "completed"
        job.completed_at = datetime.now()
        
        return job.to_dict()

    def get_job_status(self, job_id: str) -> Optional[Dict]:
        """Get the status of a batch job."""
        if job_id in self.jobs:
            return self.jobs[job_id].to_dict()
        return None

    def cancel_job(self, job_id: str) -> bool:
        """Cancel a batch job."""
        if job_id in self.jobs:
            job = self.jobs[job_id]
            if job.status == "running":
                job.status = "cancelled"
                job.completed_at = datetime.now()
                return True
        return False

    def generate_summary_report(self, job_id: str) -> Dict:
        """Generate a summary report for a completed job."""
        if job_id not in self.jobs:
            return {"error": "Job not found"}
        
        job = self.jobs[job_id]
        
        return {
            "job_id": job_id,
            "summary": {
                "total": job.total_documents,
                "succeeded": job.succeeded,
                "failed": job.failed,
                "success_rate": f"{(job.succeeded / job.total_documents * 100):.1f}%" if job.total_documents > 0 else "0%",
                "duration_seconds": (job.completed_at - job.started_at).total_seconds() if job.started_at and job.completed_at else 0
            },
            "errors": job.errors[:10],  # First 10 errors
            "status": job.status
        }


# Global batch processor instance
batch_processor = BatchProcessor()
