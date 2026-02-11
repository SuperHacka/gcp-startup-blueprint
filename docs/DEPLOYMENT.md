# Deployment Guide

This guide walks you through deploying the GCP Startup Blueprint to Google Cloud Platform.

## Prerequisites

Before you begin, ensure you have:

- **GCP Account** with billing enabled
- **gcloud CLI** installed and configured
- **Terraform** >= 1.5 installed
- **Git** for version control
- **GitHub Account** (for CI/CD)

## Step 1: GCP Project Setup

### 1.1 Create a New GCP Project

```bash
# Set your project ID
export PROJECT_ID="your-unique-project-id"

# Create the project
gcloud projects create $PROJECT_ID --name="GCP Startup Blueprint"

# Set as active project
gcloud config set project $PROJECT_ID

# Link billing account (replace BILLING_ACCOUNT_ID)
gcloud billing projects link $PROJECT_ID \
  --billing-account=BILLING_ACCOUNT_ID
```

### 1.2 Enable Required APIs

```bash
gcloud services enable \
  run.googleapis.com \
  artifactregistry.googleapis.com \
  cloudbuild.googleapis.com \
  iam.googleapis.com \
  iamcredentials.googleapis.com \
  cloudresourcemanager.googleapis.com
```

## Step 2: Terraform State Bucket

Create a GCS bucket for Terraform state:

```bash
# Choose a unique bucket name
export STATE_BUCKET="${PROJECT_ID}-terraform-state"
export REGION="asia-southeast1"

# Create the bucket
gsutil mb -p $PROJECT_ID -l $REGION gs://$STATE_BUCKET

# Enable versioning
gsutil versioning set on gs://$STATE_BUCKET
```

## Step 3: Configure Terraform

### 3.1 Update Environment Configuration

1. Copy the example file:
   ```bash
   cp infra/terraform/envs/dev.tfvars.example infra/terraform/envs/dev.tfvars
   ```

2. Edit `infra/terraform/envs/dev.tfvars`:
   ```hcl
   project_id      = "your-project-id"
   region          = "asia-southeast1"
   state_bucket    = "your-project-id-terraform-state"
   repo_id         = "app"
   service_name    = "api-dev"
   container_image = "gcr.io/cloudrun/hello"  # Temporary, will update later
   ```

### 3.2 Initialize Terraform

```bash
cd infra/terraform

# Initialize with backend configuration
terraform init \
  -backend-config="bucket=${STATE_BUCKET}" \
  -backend-config="prefix=dev"
```

## Step 4: Deploy Infrastructure

### 4.1 Review Plan

```bash
terraform plan -var-file=envs/dev.tfvars
```

### 4.2 Apply Infrastructure

```bash
terraform apply -var-file=envs/dev.tfvars
```

This creates:
- Artifact Registry repository
- Service accounts (runtime & CI deployer)
- Workload Identity Federation pool & provider
- Cloud Run service (with placeholder image)

### 4.3 Note Important Outputs

```bash
# Save these values
terraform output deployer_sa      # CI deployer service account
terraform output wif_provider     # Workload Identity provider
terraform output artifact_registry_url
```

## Step 5: Configure Workload Identity Federation

### 5.1 Update ci_wif.tf

Edit `infra/terraform/ci_wif.tf` line 52 and replace `OWNER/REPO`:

```hcl
member = "principalSet://iam.googleapis.com/${google_iam_workload_identity_pool.github.name}/attribute.repository/YOUR_GITHUB_USERNAME/gcp-startup-blueprint"
```

### 5.2 Re-apply Terraform

```bash
terraform apply -var-file=envs/dev.tfvars
```

## Step 6: Configure GitHub Secrets

Navigate to your GitHub repository: **Settings → Secrets and variables → Actions**

### 6.1 Add Secrets

> [!IMPORTANT]
> For WIF (Workload Identity Federation), you DON'T need `GCP_SA_KEY`. Only add if using legacy service account keys.

### 6.2 Add Variables

Add these **Repository Variables**:

| Variable | Value | Example |
|----------|-------|---------|
| `PROJECT_ID` | Your GCP project ID | `my-startup-123` |
| `REGION` | Your GCP region | `asia-southeast1` |
| `SERVICE` | Cloud Run service name | `api-dev` |
| `AR_REPO` | Full Artifact Registry path | `asia-southeast1-docker.pkg.dev/my-startup-123/app` |
| `WIF_PROVIDER` | WIF provider name | Get from `terraform output wif_provider` |
| `WIF_SERVICE_ACCOUNT` | Deployer SA email | Get from `terraform output deployer_sa` |

## Step 7: Build and Deploy First Image

### 7.1 Build Locally

```bash
cd ../../api

# Build the image
docker build -t ${REGION}-docker.pkg.dev/${PROJECT_ID}/app/api:v1 .
```

### 7.2 Push to Artifact Registry

```bash
# Configure Docker auth
gcloud auth configure-docker ${REGION}-docker.pkg.dev

# Push image
docker push ${REGION}-docker.pkg.dev/${PROJECT_ID}/app/api:v1
```

### 7.3 Update Cloud Run

```bash
# Update Terraform variable
cd ../infra/terraform

# Update dev.tfvars with new image
# container_image = "asia-southeast1-docker.pkg.dev/PROJECT_ID/app/api:v1"

# Apply
terraform apply -var-file=envs/dev.tfvars
```

## Step 8: Verify Deployment

### 8.1 Get Service URL

```bash
terraform output service_url
```

### 8.2 Test Endpoints

```bash
export SERVICE_URL=$(terraform output -raw service_url)

# Test health
curl $SERVICE_URL/healthz

# Test readiness
curl $SERVICE_URL/readyz

# Test home
curl $SERVICE_URL/
```

## Step 9: Enable CI/CD

### 9.1 Update Workflow

If using Workload Identity Federation, update `.github/workflows/deploy-api-staging.yaml`:

```yaml
- name: Auth to Google Cloud
  uses: google-github-actions/auth@v2
  with:
    workload_identity_provider: ${{ vars.WIF_PROVIDER }}
    service_account: ${{ vars.WIF_SERVICE_ACCOUNT }}
```

### 9.2 Test CI/CD

```bash
# Create and push to staging branch
git checkout -b staging
git push origin staging
```

Monitor the GitHub Actions workflow in your repository.

## Environment Management

### Development Environment

```bash
terraform workspace new dev  # If using workspaces
terraform apply -var-file=envs/dev.tfvars
```

### Production Environment

1. Create `envs/prod.tfvars`
2. Update with production values
3. Deploy:
   ```bash
   terraform workspace new prod
   terraform apply -var-file=envs/prod.tfvars
   ```

## Troubleshooting

### Permission Denied Errors

**Issue**: "Permission denied" when deploying

**Solution**: Ensure deployer service account has necessary roles:
```bash
gcloud projects add-iam-policy-binding $PROJECT_ID \
  --member="serviceAccount:ci-deployer@${PROJECT_ID}.iam.gserviceaccount.com" \
  --role="roles/run.admin"
```

### Workload Identity Federation Not Working

**Issue**: GitHub Actions can't authenticate

**Solution**: Verify WIF configuration:
```bash
# Check pool exists
gcloud iam workload-identity-pools list --location=global

# Check binding
gcloud iam service-accounts get-iam-policy \
  ci-deployer@${PROJECT_ID}.iam.gserviceaccount.com
```

### Image Pull Errors

**Issue**: Cloud Run can't pull image

**Solution**: Grant runtime SA Artifact Registry permissions:
```bash
gcloud artifacts repositories add-iam-policy-binding app \
  --location=$REGION \
  --member="serviceAccount:api-runtime@${PROJECT_ID}.iam.gserviceaccount.com" \
  --role="roles/artifactregistry.reader"
```

### Terraform State Lock

**Issue**: "Error locking state"

**Solution**: 
```bash
# Force unlock (use with caution)
terraform force-unlock LOCK_ID
```

## Next Steps

- **Monitoring**: Set up Cloud Monitoring alerts
- **Logging**: Configure log-based metrics
- **Custom Domain**: Add custom domain to Cloud Run
- **CDN**: Enable Cloud CDN for static assets
- **Database**: Add Cloud SQL or Firestore
- **Secrets**: Use Secret Manager for sensitive data

## Resources

- [Cloud Run Documentation](https://cloud.google.com/run/docs)
- [Terraform Google Provider](https://registry.terraform.io/providers/hashicorp/google/latest/docs)
- [Workload Identity Federation](https://cloud.google.com/iam/docs/workload-identity-federation)
