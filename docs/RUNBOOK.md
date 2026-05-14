# Medical Document Processing Assistant - Operations Runbook

**Version**: 1.0
**Last Updated**: 2026-05-14

---

## Table of Contents

1. [Quick Reference](#quick-reference)
2. [Deployment](#deployment)
3. [Monitoring](#monitoring)
4. [Troubleshooting](#troubleshooting)
5. [Incident Response](#incident-response)
6. [Runbook Commands](#runbook-commands)

---

## Quick Reference

| Item | Value |
|------|-------|
| API Base URL | `https://api.medical-doc-processing.example.com` |
| Health Check | `GET /health` |
| API Docs | `GET /docs` |
| Region | `us-east-1` |
| AWS Service | Amazon Bedrock (Claude Sonnet) |

---

## Deployment

### Initial Setup

```bash
# Clone and setup
git clone <repository>
cd medical-document-processing-assistant

# Create environment
uv venv
source .venv/bin/activate
uv pip install -e .

# Configure AWS
cp .env.example .env
# Edit .env with production credentials

# Run tests
python -m pytest src/tests/ -v
```

### Production Deployment

```bash
# Using Docker
docker build -t medical-doc-processing:latest .
docker run -d --name mdp-api \
  -p 8000:8000 \
  --env-file .env \
  medical-doc-processing:latest

# Using Docker Compose
docker-compose up -d
```

### Scaling Configuration

```yaml
# docker-compose.yml (example)
services:
  api:
    deploy:
      replicas: 3
      resources:
        limits:
          cpus: '2'
          memory: 4G
      restart_policy:
        condition: on-failure
```

---

## Monitoring

### Key Metrics

| Metric | Alert Threshold | Dashboard |
|--------|-----------------|-----------|
| API Availability | < 99.5% | Primary |
| P95 Latency | > 30s | Performance |
| Error Rate | > 5% | Errors |
| Bedrock Cost | > 150% budget | Cost |
| Code Accuracy | < 90% | Quality |

### Accessing Metrics

```bash
# Via API
curl https://api.example.com/api/v1/metrics

# Via health endpoint
curl https://api.example.com/health
```

### Health Checks

```bash
# Check API health
curl https://api.example.com/health

# Expected response:
{
  "status": "healthy",
  "version": "1.0.0",
  "timestamp": "2026-05-14T..."
}
```

---

## Troubleshooting

### Common Issues

#### 1. API Returns 500 Error

**Symptoms**: API returns HTTP 500

**Diagnosis**:
```bash
# Check logs
docker logs mdp-api

# Check health
curl https://api.example.com/health
```

**Resolution**:
1. Check AWS credentials
2. Verify Bedrock model availability
3. Check network connectivity

#### 2. Slow Response Times

**Symptoms**: Latency > 30 seconds

**Diagnosis**:
```bash
# Check current latency
time curl -w "%{time_total}\n" https://api.example.com/health
```

**Resolution**:
1. Check Bedrock service status
2. Review concurrent request count
3. Scale horizontally if needed

#### 3. Rate Limit Errors

**Symptoms**: HTTP 429 errors

**Diagnosis**:
```bash
# Check rate limit headers
curl -I https://api.example.com/api/v1/documents/process
```

**Resolution**:
1. Implement exponential backoff
2. Use batch endpoint for large workloads
3. Request rate limit increase

#### 4. Medical Code Lookup Failures

**Symptoms**: Empty or error responses for coding

**Diagnosis**:
```bash
# Test API connectivity
curl https://clinicaltables.nlm.nih.gov/api/icd10cm/v3/search?terms=diabetes
```

**Resolution**:
1. Check external API availability
2. Verify internet connectivity
3. Fallback to Bedrock should trigger automatically

---

## Incident Response

### Severity Levels

| Severity | Response Time | Examples |
|----------|---------------|-----------|
| Critical (P0) | 15 minutes | Complete outage, data breach |
| High (P1) | 1 hour | Major feature broken, significant latency |
| Medium (P2) | 4 hours | Minor feature broken |
| Low (P3) | 24 hours | Cosmetic issues, documentation |

### Incident Checklist

- [ ] Acknowledge incident
- [ ] Assess impact and severity
- [ ] Notify stakeholders
- [ ] Begin investigation
- [ ] Implement fix
- [ ] Verify resolution
- [ ] Document post-incident

### Contact Information

| Role | Contact |
|------|---------|
| On-call Engineer | TBD |
| Engineering Lead | TBD |
| Security Team | TBD |

---

## Runbook Commands

### Start/Stop Services

```bash
# Start API
python -m src.api.main

# Start with uvicorn
uvicorn src.api.main:app --host 0.0.0.0 --port 8000 --workers 4

# Stop (Docker)
docker stop mdp-api

# Restart
docker restart mdp-api
```

### Log Viewing

```bash
# Docker logs
docker logs -f mdp-api

# Last 100 lines
docker logs --tail 100 mdp-api

# Follow logs
docker logs -f mdp-api
```

### Database Operations

```bash
# (Future - when database implemented)
# Backup
# pg_dump mdp > backup.sql

# Restore
# psql mdp < backup.sql
```

### Performance Testing

```bash
# Basic load test with Apache Bench
ab -n 1000 -c 10 https://api.example.com/health

# With curl
for i in {1..100}; do
  curl -w "%{time_total}\n" -o /dev/null -s https://api.example.com/health
done
```

### Metrics Collection

```bash
# Run benchmark
python -m pytest src/tests/ -v --benchmark

# Coverage report
python -m pytest src/tests/ --cov=src --cov-report=html
```

### Emergency Procedures

```bash
# Rollback to previous version
git checkout <previous-tag>
docker build -t mdp-api:rollback .
docker stop mdp-api
docker run -d --name mdp-api mdp-api:rollback

# Enable maintenance mode
# (Configure load balancer to show maintenance page)

# Emergency scale
docker-compose up -d --scale api=10
```

---

## Maintenance Windows

| Window | Duration | Frequency | Activities |
|--------|-----------|------------|-------------|
| Weekly | 1 hour | Tuesday 2AM | Security patches, updates |
| Monthly | 4 hours | First Sunday | Major updates, scaling |
| Emergency | As needed | N/A | Critical patches |

---

## Backup and Recovery

### Backup Strategy

| Data Type | Frequency | Retention |
|-----------|-----------|------------|
| Code | On push | Indefinite |
| Config | Weekly | 30 days |
| Logs | Continuous | 90 days |
| API Keys | On change | Until revoked |

### Recovery Procedures

**Full System Recovery**:
1. Deploy from last known good commit
2. Restore configuration
3. Verify health checks pass
4. Resume processing

**Partial Recovery**:
1. Identify affected components
2. Replace affected services
3. Verify connectivity

---

## Post-Incident Review

After any P0/P1 incident, complete:

1. **Timeline**: What happened and when
2. **Root Cause**: Why it happened
3. **Impact**: What was affected
4. **Resolution**: How it was fixed
5. **Prevention**: How to prevent recurrence
6. **Action Items**: Tasks to improve

---

*This runbook is maintained by the Engineering team. Update as needed.*
