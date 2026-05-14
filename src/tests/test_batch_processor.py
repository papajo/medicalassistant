"""Tests for batch processing."""

import pytest
from unittest.mock import patch, Mock


class TestBatchJob:
    """Tests for BatchJob class."""

    def test_job_creation(self):
        """Test batch job can be created."""
        from src.services.batch_processor import BatchJob
        job = BatchJob("test-123")
        
        assert job.job_id == "test-123"
        assert job.status == "pending"
        assert job.total_documents == 0
        assert job.processed == 0

    def test_job_to_dict(self):
        """Test job serialization."""
        from src.services.batch_processor import BatchJob
        job = BatchJob("test-123")
        job.total_documents = 10
        
        data = job.to_dict()
        
        assert data["job_id"] == "test-123"
        assert data["total_documents"] == 10
        assert data["status"] == "pending"


class TestBatchProcessor:
    """Tests for BatchProcessor class."""

    def test_processor_initialized(self):
        """Test batch processor can be initialized."""
        from src.services.batch_processor import BatchProcessor
        processor = BatchProcessor()
        
        assert processor is not None
        assert processor.max_workers == 5
        assert processor.max_per_batch == 100

    def test_create_job(self):
        """Test creating a batch job."""
        from src.services.batch_processor import BatchProcessor
        processor = BatchProcessor()
        
        files = ["/path/to/doc1.pdf", "/path/to/doc2.pdf"]
        job_data = processor.create_job(files)
        
        assert "job_id" in job_data
        assert job_data["total_documents"] == 2
        assert job_data["status"] == "pending"

    def test_create_job_empty_raises(self):
        """Test creating job with empty list raises."""
        from src.services.batch_processor import BatchProcessor
        processor = BatchProcessor()
        
        with pytest.raises(ValueError, match="No files"):
            processor.create_job([])

    def test_create_job_exceeds_limit_raises(self):
        """Test creating job exceeding limit raises."""
        from src.services.batch_processor import BatchProcessor
        processor = BatchProcessor(max_per_batch=5)
        
        files = [f"/path/doc{i}.pdf" for i in range(10)]
        
        with pytest.raises(ValueError, match="Maximum"):
            processor.create_job(files)

    def test_get_job_status_not_found(self):
        """Test getting status of non-existent job."""
        from src.services.batch_processor import BatchProcessor
        processor = BatchProcessor()
        
        result = processor.get_job_status("nonexistent")
        
        assert result is None

    def test_get_job_status_exists(self):
        """Test getting status of existing job."""
        from src.services.batch_processor import BatchProcessor
        processor = BatchProcessor()
        
        files = ["/path/doc1.pdf"]
        job_data = processor.create_job(files)
        job_id = job_data["job_id"]
        
        status = processor.get_job_status(job_id)
        
        assert status is not None
        assert status["job_id"] == job_id

    def test_cancel_job(self):
        """Test cancelling a job."""
        from src.services.batch_processor import BatchProcessor
        processor = BatchProcessor()
        
        files = ["/path/doc1.pdf"]
        job_data = processor.create_job(files)
        job_id = job_data["job_id"]
        
        # Update status to running
        processor.jobs[job_id].status = "running"
        
        result = processor.cancel_job(job_id)
        
        assert result is True
        assert processor.jobs[job_id].status == "cancelled"

    def test_cancel_nonexistent_job(self):
        """Test cancelling non-existent job."""
        from src.services.batch_processor import BatchProcessor
        processor = BatchProcessor()
        
        result = processor.cancel_job("nonexistent")
        
        assert result is False


class TestBatchProcessingWorkflow:
    """Tests for complete batch workflow."""

    def test_job_lifecycle(self):
        """Test complete job lifecycle."""
        from src.services.batch_processor import BatchProcessor
        processor = BatchProcessor()
        
        # Create
        files = ["/path/doc1.pdf", "/path/doc2.pdf"]
        job_data = processor.create_job(files)
        job_id = job_data["job_id"]
        
        # Check status
        status = processor.get_job_status(job_id)
        assert status["status"] == "pending"
        
        # Cancel
        processor.jobs[job_id].status = "running"
        processor.cancel_job(job_id)
        
        status = processor.get_job_status(job_id)
        assert status["status"] == "cancelled"

    def test_summary_report_generation(self):
        """Test summary report generation."""
        from src.services.batch_processor import BatchProcessor, BatchJob
        from datetime import datetime
        
        processor = BatchProcessor()
        
        # Create a completed job
        job = BatchJob("test-summary")
        job.total_documents = 10
        job.succeeded = 8
        job.failed = 2
        job.started_at = datetime.now()
        job.completed_at = datetime.now()
        job.errors = [{"file": "doc1.pdf", "error": "Test error"}]
        
        processor.jobs["test-summary"] = job
        
        summary = processor.generate_summary_report("test-summary")
        
        assert summary["summary"]["total"] == 10
        assert summary["summary"]["succeeded"] == 8
        assert summary["summary"]["failed"] == 2
        assert "80.0%" in summary["summary"]["success_rate"]
        assert len(summary["errors"]) == 1
