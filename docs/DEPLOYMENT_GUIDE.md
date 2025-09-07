# SatyaBodh Deployment Guide

This guide covers deploying SatyaBodh across different environments: development, staging, and production.

## Table of Contents

1. [Prerequisites](#prerequisites)
2. [Local Development Setup](#local-development-setup)
3. [Google Cloud Production Deployment](#google-cloud-production-deployment)
4. [CI/CD Pipeline Setup](#cicd-pipeline-setup)
5. [Environment Configuration](#environment-configuration)
6. [Database Setup](#database-setup)
7. [Monitoring and Logging](#monitoring-and-logging)
8. [Security Configuration](#security-configuration)
9. [Scaling Configuration](#scaling-configuration)
10. [Troubleshooting](#troubleshooting)

## Prerequisites

### Required Software
- **Docker & Docker Compose** (v20.0+)
- **Terraform** (v1.0+)
- **kubectl** (latest stable)
- **Google Cloud SDK** (gcloud CLI)
- **Node.js** (18.x LTS)
- **Python** (3.9+)
- **PostgreSQL** (14+)
- **Redis** (6.x+)

### Required Accounts & Services
- Google Cloud Project with billing enabled
- Domain name for production (optional for development)
- SendGrid account for email notifications
- Aadhaar API access (for production)

## Local Development Setup

### 1. Clone and Setup Environment

```bash
git clone https://github.com/yourusername/satyabodh.git
cd satyabodh

# Create environment files
cp .env.example .env.local
cp frontend/.env.example frontend/.env.local
cp backend/.env.example backend/.env.local
```

### 2. Configure Environment Variables

**`.env.local`:**
```env
ENVIRONMENT=development
DEBUG=true

# Database
DATABASE_URL=postgresql://satyabodh:password@localhost:5432/satyabodh_dev
REDIS_URL=redis://localhost:6379

# Authentication
JWT_SECRET=your-dev-jwt-secret
JWT_EXPIRY=3600

# External APIs
AADHAAR_API_URL=https://api.uidai.gov.in/sandbox
AADHAAR_API_KEY=sandbox_key
PIB_FACT_CHECK_URL=https://api.pib.gov.in/factcheck

# File Storage
UPLOAD_PATH=./uploads
MAX_FILE_SIZE=100MB

# Email
SENDGRID_API_KEY=your-sendgrid-api-key
FROM_EMAIL=noreply@localhost

# ML Models
MODEL_PATH=./models
HUGGINGFACE_TOKEN=your-huggingface-token
```

### 3. Start Development Environment

```bash
# Start services with Docker Compose
docker-compose -f docker-compose.dev.yml up -d

# Install dependencies
npm install --prefix frontend
pip install -r backend/requirements.txt

# Run database migrations
cd backend && python manage.py migrate

# Create superuser
python manage.py createsuperuser

# Start development servers
npm run dev --prefix frontend &
cd backend && python manage.py runserver 0.0.0.0:8000 &
```

### 4. Verify Development Setup

```bash
# Check API health
curl http://localhost:8000/health

# Check frontend
curl http://localhost:3000

# Check database connection
cd backend && python manage.py shell -c "from django.db import connection; print('DB Connected:', connection.ensure_connection())"
```

## Google Cloud Production Deployment

### 1. Setup Google Cloud Project

```bash
# Authenticate with Google Cloud
gcloud auth login
gcloud auth application-default login

# Set project
gcloud config set project your-satyabodh-project-id
gcloud config set compute/region asia-south1
gcloud config set compute/zone asia-south1-a

# Enable required APIs
gcloud services enable \
  container.googleapis.com \
  sql.googleapis.com \
  redis.googleapis.com \
  storage.googleapis.com \
  secretmanager.googleapis.com \
  monitoring.googleapis.com \
  logging.googleapis.com
```

### 2. Setup Service Accounts

```bash
# Create service accounts
gcloud iam service-accounts create satyabodh-app \
  --description="Service account for SatyaBodh application" \
  --display-name="SatyaBodh App"

gcloud iam service-accounts create satyabodh-terraform \
  --description="Service account for Terraform deployments" \
  --display-name="SatyaBodh Terraform"

# Grant permissions
gcloud projects add-iam-policy-binding your-satyabodh-project-id \
  --member="serviceAccount:satyabodh-app@your-satyabodh-project-id.iam.gserviceaccount.com" \
  --role="roles/cloudsql.client"

gcloud projects add-iam-policy-binding your-satyabodh-project-id \
  --member="serviceAccount:satyabodh-app@your-satyabodh-project-id.iam.gserviceaccount.com" \
  --role="roles/storage.objectAdmin"

# Download service account keys
gcloud iam service-accounts keys create ./credentials/satyabodh-app.json \
  --iam-account=satyabodh-app@your-satyabodh-project-id.iam.gserviceaccount.com
```

### 3. Configure Terraform Variables

Create `terraform/terraform.tfvars`:

```hcl
# Project Configuration
project_id = "your-satyabodh-project-id"
region     = "asia-south1"
zone       = "asia-south1-a"

# Environment
environment = "production"

# Domain Configuration
domain_name = "satyabodh.in"
api_domain  = "api.satyabodh.in"

# Database Configuration
database_tier = "db-custom-2-4096"
database_disk_size = 100

# GKE Configuration
gke_initial_node_count = 3
gke_min_nodes = 1
gke_max_nodes = 10
machine_type = "e2-standard-4"

# GPU Configuration (for ML workloads)
gpu_enabled = true
gpu_type = "nvidia-tesla-t4"
gpu_count = 1

# Storage Configuration
storage_class = "STANDARD"
bucket_versioning = true

# Security Configuration
enable_private_cluster = true
authorized_networks = [
  {
    cidr_block = "0.0.0.0/0"
    display_name = "All"
  }
]

# Monitoring
enable_monitoring = true
notification_channels = ["your-email@domain.com"]
```

### 4. Deploy Infrastructure

```bash
cd terraform

# Initialize Terraform
terraform init

# Plan deployment
terraform plan -var-file="terraform.tfvars"

# Apply infrastructure changes
terraform apply -var-file="terraform.tfvars"

# Get GKE credentials
gcloud container clusters get-credentials satyabodh-cluster --region=asia-south1
```

### 5. Configure Kubernetes Secrets

```bash
# Database credentials
kubectl create secret generic satyabodh-db-secret \
  --from-literal=host="YOUR_CLOUD_SQL_HOST" \
  --from-literal=username="satyabodh" \
  --from-literal=password="YOUR_DB_PASSWORD" \
  --from-literal=database="satyabodh_prod"

# Redis credentials
kubectl create secret generic satyabodh-redis-secret \
  --from-literal=url="redis://YOUR_REDIS_HOST:6379"

# JWT and API secrets
kubectl create secret generic satyabodh-app-secrets \
  --from-literal=jwt-secret="YOUR_PRODUCTION_JWT_SECRET" \
  --from-literal=sendgrid-api-key="YOUR_SENDGRID_KEY" \
  --from-literal=aadhaar-api-key="YOUR_AADHAAR_KEY" \
  --from-literal=huggingface-token="YOUR_HUGGINGFACE_TOKEN"

# Service account key
kubectl create secret generic satyabodh-gcp-credentials \
  --from-file=key.json=./credentials/satyabodh-app.json
```

### 6. Deploy Applications

```bash
# Build and push Docker images
docker build -t gcr.io/your-satyabodh-project-id/satyabodh-backend:latest -f backend/Dockerfile backend/
docker build -t gcr.io/your-satyabodh-project-id/satyabodh-frontend:latest -f frontend/Dockerfile frontend/

docker push gcr.io/your-satyabodh-project-id/satyabodh-backend:latest
docker push gcr.io/your-satyabodh-project-id/satyabodh-frontend:latest

# Deploy to Kubernetes
kubectl apply -f k8s/namespace.yaml
kubectl apply -f k8s/configmap.yaml
kubectl apply -f k8s/backend-deployment.yaml
kubectl apply -f k8s/frontend-deployment.yaml
kubectl apply -f k8s/services.yaml
kubectl apply -f k8s/ingress.yaml

# Apply database migrations
kubectl exec -it deployment/satyabodh-backend -- python manage.py migrate
```

## CI/CD Pipeline Setup

### GitHub Actions Workflow (`.github/workflows/deploy.yml`)

```yaml
name: Deploy to Production

on:
  push:
    branches: [main]
  pull_request:
    branches: [main]

env:
  PROJECT_ID: your-satyabodh-project-id
  GKE_CLUSTER: satyabodh-cluster
  GKE_ZONE: asia-south1

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      
      - name: Setup Python
        uses: actions/setup-python@v4
        with:
          python-version: '3.9'
      
      - name: Setup Node.js
        uses: actions/setup-node@v3
        with:
          node-version: '18'
      
      - name: Install Python dependencies
        run: |
          cd backend
          pip install -r requirements.txt
          pip install -r requirements-test.txt
      
      - name: Install Node dependencies
        run: |
          cd frontend
          npm install
      
      - name: Run Python tests
        run: |
          cd backend
          pytest --cov=. --cov-report=xml
      
      - name: Run Node tests
        run: |
          cd frontend
          npm test
      
      - name: Upload coverage reports
        uses: codecov/codecov-action@v3

  deploy:
    if: github.ref == 'refs/heads/main'
    needs: test
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      
      - name: Setup Google Cloud CLI
        uses: google-github-actions/setup-gcloud@v1
        with:
          service_account_key: ${{ secrets.GCP_SA_KEY }}
          project_id: ${{ env.PROJECT_ID }}
      
      - name: Configure Docker
        run: gcloud --quiet auth configure-docker
      
      - name: Get GKE credentials
        run: |
          gcloud container clusters get-credentials "$GKE_CLUSTER" --zone "$GKE_ZONE"
      
      - name: Build and Push Images
        run: |
          # Backend
          docker build -t gcr.io/"$PROJECT_ID"/satyabodh-backend:$GITHUB_SHA -f backend/Dockerfile backend/
          docker push gcr.io/"$PROJECT_ID"/satyabodh-backend:$GITHUB_SHA
          
          # Frontend
          docker build -t gcr.io/"$PROJECT_ID"/satyabodh-frontend:$GITHUB_SHA -f frontend/Dockerfile frontend/
          docker push gcr.io/"$PROJECT_ID"/satyabodh-frontend:$GITHUB_SHA
      
      - name: Deploy to GKE
        run: |
          # Update image tags
          kubectl set image deployment/satyabodh-backend satyabodh-backend=gcr.io/"$PROJECT_ID"/satyabodh-backend:$GITHUB_SHA
          kubectl set image deployment/satyabodh-frontend satyabodh-frontend=gcr.io/"$PROJECT_ID"/satyabodh-frontend:$GITHUB_SHA
          
          # Wait for rollout
          kubectl rollout status deployment/satyabodh-backend
          kubectl rollout status deployment/satyabodh-frontend
      
      - name: Run post-deployment tests
        run: |
          # Wait for services to be ready
          kubectl wait --for=condition=available --timeout=300s deployment/satyabodh-backend
          kubectl wait --for=condition=available --timeout=300s deployment/satyabodh-frontend
          
          # Run smoke tests
          ./scripts/smoke-tests.sh
```

## Environment Configuration

### Production Environment Variables

Store sensitive values in Google Secret Manager:

```bash
# Create secrets
echo -n "your-production-jwt-secret" | gcloud secrets create jwt-secret --data-file=-
echo -n "your-sendgrid-api-key" | gcloud secrets create sendgrid-api-key --data-file=-
echo -n "your-aadhaar-api-key" | gcloud secrets create aadhaar-api-key --data-file=-

# Grant access to service account
gcloud secrets add-iam-policy-binding jwt-secret \
  --member="serviceAccount:satyabodh-app@your-satyabodh-project-id.iam.gserviceaccount.com" \
  --role="roles/secretmanager.secretAccessor"
```

### Configuration Management

Use Kubernetes ConfigMaps for non-sensitive configuration:

```yaml
apiVersion: v1
kind: ConfigMap
metadata:
  name: satyabodh-config
  namespace: satyabodh
data:
  ENVIRONMENT: "production"
  DEBUG: "false"
  API_VERSION: "v1"
  MAX_FILE_SIZE: "100MB"
  RATE_LIMIT_REQUESTS: "100"
  RATE_LIMIT_WINDOW: "3600"
  DEFAULT_LANGUAGE: "en"
  SUPPORTED_LANGUAGES: "en,hi,bn,ta,te,ml,gu,mr,pa,or"
  ML_MODEL_CACHE_TTL: "86400"
  ANALYSIS_TIMEOUT: "300"
```

## Database Setup

### Cloud SQL Configuration

```sql
-- Create production database
CREATE DATABASE satyabodh_prod;
CREATE USER satyabodh WITH PASSWORD 'your-secure-password';
GRANT ALL PRIVILEGES ON DATABASE satyabodh_prod TO satyabodh;

-- Create read replica user
CREATE USER satyabodh_readonly WITH PASSWORD 'your-readonly-password';
GRANT SELECT ON ALL TABLES IN SCHEMA public TO satyabodh_readonly;
```

### Database Migrations

```bash
# Run migrations in production
kubectl exec -it deployment/satyabodh-backend -- python manage.py migrate

# Create initial data
kubectl exec -it deployment/satyabodh-backend -- python manage.py loaddata initial_data.json

# Create superuser (interactive)
kubectl exec -it deployment/satyabodh-backend -- python manage.py createsuperuser
```

### Backup Strategy

```bash
# Automated backup script
#!/bin/bash
BACKUP_DATE=$(date +%Y%m%d_%H%M%S)
BUCKET_NAME="satyabodh-backups"

# Create backup
gcloud sql export sql satyabodh-db-instance \
  gs://$BUCKET_NAME/database_backup_$BACKUP_DATE.sql \
  --database=satyabodh_prod

# Upload media files backup
gsutil -m rsync -r -d gs://satyabodh-uploads gs://$BUCKET_NAME/uploads_backup_$BACKUP_DATE/
```

## Monitoring and Logging

### Application Monitoring

Configure monitoring with Google Cloud Monitoring:

```yaml
# monitoring/uptime-check.yaml
apiVersion: monitoring.coreos.com/v1
kind: ServiceMonitor
metadata:
  name: satyabodh-monitor
spec:
  selector:
    matchLabels:
      app: satyabodh-backend
  endpoints:
  - port: metrics
    interval: 30s
    path: /metrics
```

### Logging Configuration

```python
# backend/settings/production.py
LOGGING = {
    'version': 1,
    'disable_existing_loggers': False,
    'formatters': {
        'json': {
            'format': '{"level": "%(levelname)s", "time": "%(asctime)s", "message": "%(message)s", "module": "%(module)s"}',
        },
    },
    'handlers': {
        'console': {
            'class': 'logging.StreamHandler',
            'formatter': 'json',
        },
        'stackdriver': {
            'class': 'google.cloud.logging.handlers.CloudLoggingHandler',
            'client': google.cloud.logging.Client(),
        },
    },
    'loggers': {
        'django': {
            'handlers': ['console', 'stackdriver'],
            'level': 'INFO',
        },
        'satyabodh': {
            'handlers': ['console', 'stackdriver'],
            'level': 'DEBUG',
        },
    },
}
```

### Alert Policies

```bash
# Create alert policy for high error rate
gcloud alpha monitoring policies create \
  --policy-from-file=monitoring/high-error-rate-policy.yaml

# Create alert policy for high latency
gcloud alpha monitoring policies create \
  --policy-from-file=monitoring/high-latency-policy.yaml
```

## Security Configuration

### Network Security

```bash
# Configure firewall rules
gcloud compute firewall-rules create satyabodh-allow-internal \
  --allow tcp:80,tcp:443,tcp:8000,tcp:3000 \
  --source-ranges 10.0.0.0/8 \
  --description "Allow internal traffic"

# Configure SSL certificates
gcloud compute ssl-certificates create satyabodh-ssl-cert \
  --domains=satyabodh.in,api.satyabodh.in,www.satyabodh.in
```

### Application Security

```python
# backend/settings/production.py
import os

# Security settings
SECURE_SSL_REDIRECT = True
SECURE_HSTS_SECONDS = 31536000
SECURE_HSTS_INCLUDE_SUBDOMAINS = True
SECURE_HSTS_PRELOAD = True
SECURE_CONTENT_TYPE_NOSNIFF = True
SECURE_BROWSER_XSS_FILTER = True
X_FRAME_OPTIONS = 'DENY'

# CORS settings
CORS_ALLOWED_ORIGINS = [
    "https://satyabodh.in",
    "https://www.satyabodh.in",
]

# CSP settings
CSP_DEFAULT_SRC = ("'self'",)
CSP_SCRIPT_SRC = ("'self'", "'unsafe-inline'")
CSP_STYLE_SRC = ("'self'", "'unsafe-inline'")
```

## Scaling Configuration

### Horizontal Pod Autoscaler

```yaml
apiVersion: autoscaling/v2
kind: HorizontalPodAutoscaler
metadata:
  name: satyabodh-backend-hpa
spec:
  scaleTargetRef:
    apiVersion: apps/v1
    kind: Deployment
    name: satyabodh-backend
  minReplicas: 3
  maxReplicas: 20
  metrics:
  - type: Resource
    resource:
      name: cpu
      target:
        type: Utilization
        averageUtilization: 70
  - type: Resource
    resource:
      name: memory
      target:
        type: Utilization
        averageUtilization: 80
```

### Cluster Autoscaler

```bash
# Enable cluster autoscaler
gcloud container clusters update satyabodh-cluster \
  --region=asia-south1 \
  --enable-autoscaling \
  --min-nodes=1 \
  --max-nodes=10
```

## Troubleshooting

### Common Issues

#### 1. Pod Startup Issues
```bash
# Check pod status
kubectl get pods -n satyabodh

# View pod logs
kubectl logs -f deployment/satyabodh-backend -n satyabodh

# Describe pod for events
kubectl describe pod <pod-name> -n satyabodh
```

#### 2. Database Connection Issues
```bash
# Test database connectivity
kubectl exec -it deployment/satyabodh-backend -- python manage.py shell -c "
from django.db import connection
try:
    connection.ensure_connection()
    print('Database connection successful')
except Exception as e:
    print(f'Database connection failed: {e}')
"

# Check Cloud SQL proxy
kubectl logs -f deployment/satyabodh-backend -c cloudsql-proxy
```

#### 3. SSL Certificate Issues
```bash
# Check certificate status
gcloud compute ssl-certificates describe satyabodh-ssl-cert

# View certificate errors
kubectl describe ingress satyabodh-ingress -n satyabodh
```

### Performance Troubleshooting

#### 1. High CPU Usage
```bash
# Check resource usage
kubectl top nodes
kubectl top pods -n satyabodh

# Scale up if needed
kubectl scale deployment satyabodh-backend --replicas=5 -n satyabodh
```

#### 2. Memory Issues
```bash
# Check memory usage
kubectl exec -it deployment/satyabodh-backend -- free -h

# Check for memory leaks
kubectl exec -it deployment/satyabodh-backend -- python -m memory_profiler manage.py
```

### Rollback Procedures

#### 1. Application Rollback
```bash
# View rollout history
kubectl rollout history deployment/satyabodh-backend -n satyabodh

# Rollback to previous version
kubectl rollout undo deployment/satyabodh-backend -n satyabodh

# Rollback to specific revision
kubectl rollout undo deployment/satyabodh-backend --to-revision=2 -n satyabodh
```

#### 2. Database Rollback
```bash
# Restore from backup
gcloud sql import sql satyabodh-db-instance \
  gs://satyabodh-backups/database_backup_20240115_100000.sql \
  --database=satyabodh_prod
```

## Maintenance

### Regular Tasks

#### 1. Update Dependencies
```bash
# Update Python packages
pip-compile requirements.in
pip-compile requirements-dev.in

# Update Node packages
npm update

# Update Docker images
docker pull python:3.9-slim
docker pull node:18-alpine
```

#### 2. Certificate Renewal
```bash
# Check certificate expiry
gcloud compute ssl-certificates describe satyabodh-ssl-cert

# Renew if needed (automatic with managed certificates)
# Manual renewal for self-managed certificates
certbot renew --nginx
```

#### 3. Database Maintenance
```bash
# Vacuum database
kubectl exec -it deployment/satyabodh-backend -- python manage.py dbshell -c "VACUUM ANALYZE;"

# Update statistics
kubectl exec -it deployment/satyabodh-backend -- python manage.py dbshell -c "ANALYZE;"
```

### Disaster Recovery

#### 1. Complete System Recovery
```bash
# Restore infrastructure
cd terraform
terraform apply -var-file="terraform.tfvars"

# Restore database
gcloud sql import sql satyabodh-db-instance \
  gs://satyabodh-backups/database_backup_latest.sql \
  --database=satyabodh_prod

# Restore uploaded files
gsutil -m rsync -r gs://satyabodh-backups/uploads_backup_latest/ gs://satyabodh-uploads/

# Redeploy applications
kubectl apply -f k8s/
```

This deployment guide provides comprehensive instructions for setting up SatyaBodh in production. Always test deployments in a staging environment first, and maintain regular backups of your data and configurations.
