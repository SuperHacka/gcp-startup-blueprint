# Quick Start Guide

Get your GCP Startup Blueprint running in 5 minutes!

## Prerequisites Checklist

- [ ] Google Cloud Platform account with billing enabled
- [ ] gcloud CLI installed
- [ ] Python 3.12+
- [ ] Docker Desktop (for local testing)
- [ ] GitHub account

## 🚀 5-Minute Local Setup

```bash
# 1. Clone the repo
git clone https://github.com/YOUR_USERNAME/gcp-startup-blueprint.git
cd gcp-startup-blueprint

# 2. Setup Python environment
cd api
python -m venv venv
venv\Scripts\activate  # Windows
# source venv/bin/activate  # macOS/Linux

# 3. Install dependencies
pip install -r requirements.txt

# 4. Run the app
python app.py

# 5. Test it!
curl http://localhost:8080/healthz
```

## 🌐 Deploy to GCP (First Time)

### Step 1: GCP Project Setup (5 min)
```bash
export PROJECT_ID="your-unique-project-id"
gcloud projects create $PROJECT_ID
gcloud config set project $PROJECT_ID

# Enable billing (replace with your billing ID)
gcloud billing projects link $PROJECT_ID --billing-account=BILLING_ID

# Enable APIs
gcloud services enable run.googleapis.com \
  artifactregistry.googleapis.com \
  cloudbuild.googleapis.com \
  iam.googleapis.com
```

### Step 2: Create State Bucket (2 min)
```bash
export STATE_BUCKET="${PROJECT_ID}-terraform-state"
gsutil mb -l asia-southeast1 gs://$STATE_BUCKET
gsutil versioning set on gs://$STATE_BUCKET
```

### Step 3: Deploy Infrastructure (3 min)
```bash
cd infra/terraform

# Update dev.tfvars with your project ID
# Edit: project_id = "your-project-id"

# Initialize and apply
terraform init -backend-config="bucket=${STATE_BUCKET}"
terraform apply -var-file=envs/dev.tfvars
```

### Step 4: Build & Deploy (5 min)
```bash
# Configure Docker
gcloud auth configure-docker asia-southeast1-docker.pkg.dev

# Build and push
cd ../../api
docker build -t asia-southeast1-docker.pkg.dev/${PROJECT_ID}/app/api:v1 .
docker push asia-southeast1-docker.pkg.dev/${PROJECT_ID}/app/api:v1

# Update Terraform with new image
cd ../infra/terraform
# Edit dev.tfvars: container_image = "asia-southeast1-docker.pkg.dev/PROJECT_ID/app/api:v1"
terraform apply -var-file=envs/dev.tfvars

# Get your URL!
terraform output service_url
```

## 🤖 Enable CI/CD (10 min)

### GitHub Secrets/Variables

**Add to Settings → Secrets and variables → Actions:**

| Type | Name | Value |
|------|------|-------|
| Variable | `PROJECT_ID` | Your GCP project ID |
| Variable | `REGION` | `asia-southeast1` |
| Variable | `SERVICE` | `api-dev` |
| Variable | `AR_REPO` | `asia-southeast1-docker.pkg.dev/PROJECT_ID/app` |
| Variable | `WIF_PROVIDER` | From `terraform output wif_provider` |
| Variable | `WIF_SERVICE_ACCOUNT` | From `terraform output deployer_sa` |

### Update WIF Binding

Edit `infra/terraform/ci_wif.tf` line 52:
```hcl
member = "principalSet://iam.googleapis.com/${google_iam_workload_identity_pool.github.name}/attribute.repository/YOUR_USERNAME/gcp-startup-blueprint"
```

Apply: `terraform apply -var-file=envs/dev.tfvars`

### Test CI/CD
```bash
git checkout -b staging
git push origin staging
# Watch GitHub Actions!
```

## 📚 Full Documentation

- **Complete Deployment**: [docs/DEPLOYMENT.md](docs/DEPLOYMENT.md)
- **Architecture Deep Dive**: [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)
- **Development Guide**: [docs/DEVELOPMENT.md](docs/DEVELOPMENT.md)

## 🆘 Common Issues

**Port already in use?**
```bash
# Windows
netstat -ano | findstr :8080
taskkill /PID <PID> /F
```

**Docker not starting?**
- Ensure Docker Desktop is running
- Try: `docker system prune -a`

**Terraform errors?**
- Check you've replaced all placeholder values
- Ensure billing is enabled
- Verify APIs are enabled

## ✅ What's Included

✨ **Modular Flask API** - Production-ready structure  
✨ **Optimized Docker** - 85% smaller images  
✨ **Terraform Modules** - Reusable infrastructure  
✨ **CI/CD Pipeline** - GitHub Actions automation  
✨ **Comprehensive Tests** - Unit tests with pytest  
✨ **Security** - WIF, non-root containers  
✨ **Documentation** - Complete guides

## 🎯 Next Steps

1. ✅ Get it running locally
2. ✅ Deploy to GCP
3. ✅ Enable CI/CD
4. 🚀 Add your business logic!
5. 🚀 Customize for your needs
6. 🚀 Scale to multiple services

---

**Need Help?** Check [docs/DEPLOYMENT.md](docs/DEPLOYMENT.md#troubleshooting)
