# System Architecture

This document describes the architecture of the GCP Startup Blueprint application.

## Overview

The GCP Startup Blueprint is a cloud-native, serverless application built on Google Cloud Platform. It demonstrates modern best practices for building scalable, secure, and maintainable cloud applications.

## Architecture Diagram

```mermaid
graph TB
    subgraph "GitHub"
        A[GitHub Actions CI/CD]
    end
    
    subgraph "Google Cloud Platform"
        subgraph "Artifact Registry"
            B[Docker Images]
        end
        
        subgraph "Cloud Run"
            C[API Service]
            C1[Auto-scaling Instances]
        end
        
        subgraph "IAM"
            D[Runtime SA]
            E[Deployer SA]
            F[WIF Pool]
        end
        
        subgraph "Storage"
            G[Terraform State Bucket]
        end
    end
    
    subgraph "Users"
        H[HTTP Clients]
    end
    
    A -->|Push Image| B
    A -->|Deploy| C
    A -->|Authenticate via WIF| F
    F -->|Impersonate| E
    B -->|Pull Image| C
    C -->|Run as| D
    H -->|HTTPS| C
    C -->|Scale| C1
    
    style C fill:#4285f4
    style A fill:#2ecc71
    style F fill:#f39c12
```

## Components

### 1. Application Layer

#### Flask API (`api/`)
- **Framework**: Flask with application factory pattern
- **Structure**: Modular design with separation of concerns
  - `config/`: Environment-based configuration
  - `routes/`: API endpoints (blueprints)
  - `services/`: Business logic layer
  - `tests/`: Unit and integration tests

#### Key Features
- **Health Checks**: Liveness, readiness, and detailed health endpoints
- **Logging**: Structured logging with configurable levels
- **Environment Support**: Development, production, and testing configs
- **Testability**: Factory pattern enables easy testing

### 2. Container Layer

#### Docker Image
- **Base**: Python 3.12 slim
- **Build**: Multi-stage for optimal size (~150MB vs 1GB+)
- **Security**: Non-root user (UID 1000)
- **Health**: Built-in health check
- **Performance**: Optimized layer caching

#### Gunicorn Server
- **Workers**: 2 (1 per CPU)
- **Threads**: 4 per worker
- **Timeout**: 0 (streaming support)
- **Logging**: Access and error logs to stdout

### 3. Infrastructure Layer

#### Cloud Run Service
- **Location**: Regional (asia-southeast1)
- **Scaling**: 
  - Min instances: 1 (for faster response)
  - Max instances: 10
  - Concurrency: 80 requests/instance
- **Resources**:
  - CPU: 1 vCPU with startup boost
  - Memory: 512Mi
- **Networking**: Public HTTPS endpoint
- **Health Probes**: 
  - Startup probe: 10 attempts, 5s interval
  - Liveness probe: Every 10s

#### Artifact Registry
- **Format**: Docker
- **Location**: Regional (same as Cloud Run)
- **Access**: IAM-controlled
- **Purpose**: Store application container images

#### Service Accounts

**Runtime Service Account** (`api-runtime`)
- Used by Cloud Run at runtime
- Principle of least privilege
- No roles by default (add as needed)

**Deployer Service Account** (`ci-deployer`)
- Used by CI/CD for deployments
- Roles:
  - `roles/run.admin`: Manage Cloud Run
  - `roles/artifactregistry.writer`: Push images
  - `roles/cloudbuild.builds.editor`: Build images
  - `roles/iam.serviceAccountUser`: Act as runtime SA

### 4. CI/CD Layer

#### Workload Identity Federation
- **Provider**: GitHub OIDC
- **Benefits**:
  - No service account keys to manage
  - Attribute-based access control
  - Automatic key rotation
- **Attributes Mapped**:
  - Repository: `OWNER/REPO`
  - Branch: `refs/heads/BRANCH`
  - Owner: `OWNER`

#### GitHub Actions Workflow
```mermaid
graph LR
    A[Push to staging] --> B[Checkout Code]
    B --> C[Auth via WIF]
    C --> D[Build Docker Image]
    D --> E[Push to AR]
    E --> F[Deploy to Cloud Run]
    F --> G[Smoke Test]
    
    style A fill:#2ecc71
    style G fill:#3498db
```

**Stages**:
1. **Trigger**: Push to staging branch
2. **Authenticate**: WIF to impersonate deployer SA
3. **Build**: Docker image with commit SHA tag
4. **Push**: Image to Artifact Registry
5. **Deploy**: Update Cloud Run with new image
6. **Verify**: Health check smoke test

### 5. Terraform Modules

#### Module Structure
```
modules/
├── artifact_registry/  # Docker repository
├── cloud_run/         # Serverless compute
└── service_account/   # IAM principals
```

**Benefits**:
- **Reusability**: Same module for dev/prod
- **Consistency**: Standardized configurations
- **Maintainability**: Changes in one place
- **Testability**: Test modules independently

## Data Flow

### Request Flow
1. Client sends HTTPS request
2. Cloud Run load balancer routes to instance
3. Gunicorn worker handles request
4. Flask routes to appropriate blueprint
5. Service layer processes business logic
6. Response returned through stack

### Deployment Flow
1. Developer pushes code to GitHub
2. GitHub Actions triggered
3. Authenticate via WIF
4. Build Docker image
5. Push to Artifact Registry
6. Deploy to Cloud Run
7. Cloud Run pulls new image
8. Health checks verify deployment
9. Traffic shifted to new revision

## Security Architecture

### Defense in Depth

**Layer 1: Container**
- Non-root user
- Minimal base image
- No unnecessary packages
- Regular updates

**Layer 2: Cloud Run**
- IAM-based authorization
- VPC connector support (future)
- Binary authorization (future)
- Ingress controls

**Layer 3: IAM**
- Service account per component
- Workload Identity Federation
- No service account keys
- Least privilege principle

**Layer 4: Network**
- HTTPS only (enforced)
- Cloud Armor (future)
- DDoS protection (built-in)

## Performance Optimizations

### Cold Start Mitigation
- **Minimum instances**: 1 (keeps container warm)
- **CPU boost**: Enabled for faster startup
- **Optimized image**: Multi-stage build reduces size
- **Execution environment**: gen2 (faster)

### Scaling Strategy
- **Concurrency**: 80 requests per instance
- **Max instances**: 10 (cost control)
- **CPU allocation**: Always allocated (not idle)
- **Request timeout**: 300s (streaming support)

### Image Optimization
- Multi-stage build: ~150MB final image
- Layer caching: Faster rebuilds
- .dockerignore: Smaller build context

## Cost Optimization

### Cloud Run Pricing
- **Free tier**: 2M requests/month
- **CPU pricing**: Only when handling requests
- **Memory pricing**: Only when allocated
- **Minimum instances**: Balance cost vs latency

### Strategies
1. Set appropriate min instances (0 for dev, 1+ for prod)
2. Right-size CPU/memory limits
3. Use request concurrency effectively
4. Monitor and adjust based on usage

## Monitoring & Observability

### Built-in Logs
- Application logs → Cloud Logging
- Access logs → Cloud Logging
- Error logs → Cloud Logging

### Health Endpoints
- `/healthz`: Liveness (is service up?)
- `/readyz`: Readiness (can service handle traffic?)
- `/health`: Detailed system information

### Future Enhancements
- Cloud Trace for distributed tracing
- Cloud Monitoring for metrics
- Error Reporting for exception tracking
- Alerting policies for incidents

## Scalability

### Current Capacity
- **Requests/instance**: 80 concurrent
- **Max instances**: 10
- **Theoretical max**: 800 concurrent requests
- **Auto-scaling**: Based on CPU & concurrency

### Horizontal Scaling
Cloud Run automatically scales based on:
- Request concurrency
- CPU utilization
- Custom metrics (future)

### Vertical Scaling
Adjust per-instance resources:
- CPU: 1-8 vCPU
- Memory: 256Mi-32Gi

## Future Enhancements

### Planned Features
- **Database**: Cloud SQL PostgreSQL
- **Caching**: Cloud Memorystore (Redis)
- **CDN**: Cloud CDN for static assets
- **Custom Domain**: Custom domain with SSL
- **VPC**: Private networking
- **Secrets**: Secret Manager integration
- **Authentication**: Firebase Auth or Identity Platform
- **API Gateway**: Cloud Endpoints or API Gateway

### Infrastructure Improvements
- Multi-region deployment
- Blue-green deployments
- Canary releases
- Load testing automation
- Disaster recovery plan
