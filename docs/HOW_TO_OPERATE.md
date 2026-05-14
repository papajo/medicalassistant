# Medical Document Processing Assistant - How to Operate

## Prerequisites

1. **AWS Account** with Bedrock access (Claude Sonnet model)
2. **Python 3.10+** 
3. **uv** package manager

## Quick Start

### 1. Setup Environment

```bash
# Navigate to project directory
cd medical-document-processing-assistant

# Create virtual environment
uv venv
source .venv/bin/activate

# Install dependencies
uv pip install -e .
```

### 2. Configure AWS Credentials

We recommend using AWS profiles (via `aws configure` or `aws sso login`) rather than hardcoding credentials.

Create `.env` file in project root:

```bash
# Copy example
cp .env.example .env

# Edit with your AWS region and profile
# Required:
AWS_REGION=us-east-1

# Optional (defaults to 'default' profile if not specified):
AWS_PROFILE=your_aws_profile_name

# Optional (defaults provided):
# BEDROCK_MODEL_ID=anthropic.claude-3-sonnet-20240229-v1:0
```

### 3. Run the Application

```bash
# Interactive CLI mode
python src/main.py
```

### 4. Sample Workflow

Choose option **3** to process the sample clinical note:

```
Enter choice (1-4): 3
```

Expected output will include:
- Diagnoses with ICD-10 codes
- Medications with RxNorm codes  
- Procedures with SNOMED CT codes
- Confidence scores for each entity

## Running Tests

```bash
# Activate environment
source .venv/bin/activate

# Run all tests
python -m pytest src/tests/ -v

# Run with coverage
python -m pytest src/tests/ --cov=src --cov-report=term-missing
```

Current test results: **64 tests passing**

## Testing Individual Components

### Test Configuration
```bash
python -m pytest src/tests/test_config.py -v
```

### Test Medical Coding APIs
```bash
python -m pytest src/tests/test_medical_coding_api.py -v
```

### Test Agent Integration
```bash
python -m pytest src/tests/test_agent_integration.py -v
```

## Project Structure

```
medical-document-processing-assistant/
├── src/
│   ├── main.py                 # CLI entry point
│   ├── tools/                  # Strands tools
│   │   ├── document_processor.py
│   │   └── medical_coding_tools.py
│   ├── services/               # Business logic
│   │   ├── bedrock_service.py
│   │   ├── medical_coding_api.py
│   │   ├── multi_entity_processor.py
│   │   └── batch_processor.py
│   ├── models/                 # Data models
│   │   └── schemas.py
│   ├── utils/                  # Utilities
│   │   └── config.py
│   └── tests/                  # Test suite (64 tests)
├── docs/
│   ├── PRD.md                 # Product Requirements
│   ├── TASKS.md                # Implementation Tasks
│   └── HOW_TO_OPERATE.md       # This file
├── pyproject.toml
├── requirements.txt
└── .env.example
```

## API Endpoints (Coming in Phase 2)

Once Phase 2 is implemented:

| Method | Endpoint | Purpose |
|--------|----------|---------|
| POST | `/api/v1/documents/process` | Process document |
| GET | `/api/v1/documents/{id}/status` | Check status |
| GET | `/api/v1/documents/{id}/result` | Get results |
| POST | `/api/v1/batch/jobs` | Submit batch |
| GET | `/api/v1/batch/jobs/{id}` | Batch status |

## Troubleshooting

### "No module named 'src'"
```bash
# Ensure you're in the project root and venv is active
cd medical-document-processing-assistant
source .venv/bin/activate
```

### AWS Credentials Error
- Verify you are logged into the correct AWS profile (`aws sso login` or `aws configure`)
- Check `AWS_PROFILE` and `AWS_REGION` in `.env`
- Ensure region is correct and Bedrock is enabled

### Bedrock Model Not Available
```bash
# Check available models in your region
aws bedrock list-foundation-models --region us-east-1
```

### Tests Failing
```bash
# Update dependencies
uv pip install -e .

# Reinstall test dependencies
uv pip install pytest pytest-cov pytest-mock
```

## Next Steps

1. **Test the CLI** - Run `python src/main.py` and try all options
2. **Run Test Suite** - Verify all 64 tests pass
3. **Try Custom Input** - Option 2 lets you enter clinical notes
4. **Process Documents** - Option 1 for PDF/image processing (requires AWS creds)

## Development Commands Summary

```bash
# Setup
uv venv && source .venv/bin/activate
uv pip install -e .

# Run
python src/main.py

# Test
python -m pytest src/tests/ -v

# With coverage
python -m pytest src/tests/ --cov=src --cov-report=term-missing

# Lint (if configured)
ruff check src/
```
