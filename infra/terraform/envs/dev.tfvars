# Project ID (required)
project_id = "your-gcp-project-id"

# Region for resources
region = "asia-southeast1"

# Terraform state bucket (must exist)
state_bucket = "your-project-id-terraform-state"

# Artifact Registry repository ID
repo_id = "app"

# Cloud Run service name
service_name = "api-dev"

# Container image (will be updated after first deployment)
# Initially use a placeholder, then update with your actual image
container_image = "gcr.io/cloudrun/hello"
