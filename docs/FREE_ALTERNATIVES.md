# Free Alternatives Setup Guide

This project now supports free alternatives to AWS Bedrock for both OCR and LLM tasks.

## Setup

### 1. Install Tesseract OCR (for PDF/image text extraction)

**macOS:**
```bash
brew install tesseract
```

**Ubuntu/Debian:**
```bash
sudo apt-get install tesseract-ocr
```

**Windows:**
Download from: https://github.com/UB-Mannheim/tesseract/wiki

### 2. Install Ollama (for local LLM)

```bash
curl -fsSL https://ollama.com/install.sh | sh
```

Then pull a model:
```bash
ollama pull llama3.2
# or: ollama pull mistral
```

### 3. Start Ollama server

```bash
ollama serve
```

### 4. Configure environment

Copy `.env.example` to `.env`:
```bash
cp .env.example .env
```

The defaults are already set for Ollama:
```
LLM_PROVIDER=ollama
OLLAMA_MODEL=llama3.2
```

## Alternative Providers

### Hugging Face (free tier)
```bash
# Get token from https://huggingface.co/settings/tokens
export HUGGINGFACE_TOKEN=your_token_here
```

In `.env`:
```
LLM_PROVIDER=huggingface
```

### AWS Bedrock (re-enable)
To re-enable AWS Bedrock:
1. Ensure AWS credentials are configured
2. In `.env`:
   ```
   LLM_PROVIDER=bedrock
   AWS_PROFILE=default
   AWS_REGION=us-east-1
   ```

## Cost Comparison

| Provider | OCR Cost | LLM Cost |
|----------|----------|----------|
| Tesseract + Ollama | $0 | $0 |
| HuggingFace API | $0 (free tier) | ~$0.01/1k tokens |
| AWS Bedrock | ~$1.50/1k pages | ~$3/1k tokens |

## Testing

```bash
# Test OCR
python -c "from document_processor import process_document; print(process_document('images/sample.jpg'))"

# Test LLM
python -c "from document_processor import call_llm; print(call_llm('What is 2+2?'))"
```