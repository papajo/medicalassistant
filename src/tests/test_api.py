"""Tests for FastAPI application."""

import pytest
from fastapi.testclient import TestClient


@pytest.fixture
def client():
    """Create test client."""
    from src.api.main import app
    return TestClient(app)


class TestHealthEndpoints:
    """Tests for health check endpoints."""

    def test_health_check(self, client):
        """Test /health endpoint."""
        response = client.get("/health")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"
        assert data["version"] == "1.0.0"

    def test_api_health_check(self, client):
        """Test /api/v1/health endpoint."""
        response = client.get("/api/v1/health")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"


class TestRootEndpoint:
    """Tests for root endpoint."""

    def test_root_info(self, client):
        """Test root returns API info."""
        response = client.get("/")
        assert response.status_code == 200
        data = response.json()
        assert "name" in data
        assert "version" in data
        assert "docs" in data


class TestDocumentEndpoints:
    """Tests for document endpoints."""

    def test_process_document_with_text(self, client):
        """Test document processing with clinical text."""
        response = client.post(
            "/api/v1/documents/process",
            data={"clinical_text": "Patient has pneumonia"}
        )
        assert response.status_code == 200
        data = response.json()
        assert "document_id" in data
        assert data["status"] in ["processing", "completed"]

    def test_process_document_no_input(self, client):
        """Test document processing with no input returns error."""
        response = client.post("/api/v1/documents/process")
        # FastAPI returns 422 for missing required fields
        assert response.status_code in [400, 422]

    def test_get_document_status_not_found(self, client):
        """Test getting status of non-existent document."""
        response = client.get("/api/v1/documents/nonexistent/status")
        assert response.status_code == 404

    def test_get_document_status_exists(self, client):
        """Test getting status of existing document."""
        create_response = client.post(
            "/api/v1/documents/process",
            data={"clinical_text": "test"}
        )
        doc_id = create_response.json()["document_id"]
        
        status_response = client.get(f"/api/v1/documents/{doc_id}/status")
        assert status_response.status_code == 200
        data = status_response.json()
        assert data["document_id"] == doc_id


class TestBatchEndpoints:
    """Tests for batch processing endpoints."""

    def test_create_batch_job(self, client):
        """Test creating a batch job."""
        response = client.post(
            "/api/v1/batch/jobs",
            json={"file_paths": ["/path/doc1.pdf", "/path/doc2.pdf"]}
        )
        assert response.status_code == 200
        data = response.json()
        assert "job_id" in data
        assert data["total_documents"] == 2

    def test_create_batch_job_exceeds_limit(self, client):
        """Test creating batch job exceeding limit."""
        files = [f"/path/doc{i}.pdf" for i in range(101)]
        response = client.post(
            "/api/v1/batch/jobs",
            json={"file_paths": files}
        )
        # FastAPI validation or custom error
        assert response.status_code in [400, 422]

    def test_get_batch_job_status_not_found(self, client):
        """Test getting status of non-existent job."""
        response = client.get("/api/v1/batch/jobs/nonexistent")
        assert response.status_code == 404

    def test_cancel_batch_job(self, client):
        """Test cancelling a batch job."""
        create_response = client.post(
            "/api/v1/batch/jobs",
            json={"file_paths": ["/path/doc1.pdf"]}
        )
        job_id = create_response.json()["job_id"]
        
        cancel_response = client.delete(f"/api/v1/batch/jobs/{job_id}")
        assert cancel_response.status_code == 200
        assert cancel_response.json()["status"] == "cancelled"


class TestOpenAPISpec:
    """Tests for OpenAPI specification."""

    def test_openapi_docs_available(self, client):
        """Test OpenAPI docs are available."""
        response = client.get("/docs")
        assert response.status_code == 200

    def test_openapi_schema(self, client):
        """Test OpenAPI schema is valid."""
        response = client.get("/openapi.json")
        assert response.status_code == 200
        schema = response.json()
        assert "openapi" in schema
        assert "paths" in schema
        assert "/api/v1/documents/process" in schema["paths"]
        assert "/api/v1/batch/jobs" in schema["paths"]
