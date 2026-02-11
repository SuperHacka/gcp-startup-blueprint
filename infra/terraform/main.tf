terraform {
  backend "gcs" {}
  required_version = ">= 1.5"
  
  required_providers {
    google = {
      source  = "hashicorp/google"
      version = "~> 5.0"
    }
  }
}

provider "google" {
  project = var.project_id
  region  = var.region
}

# Enable required APIs
resource "google_project_service" "services" {
  for_each = toset([
    "run.googleapis.com",
    "artifactregistry.googleapis.com",
    "cloudbuild.googleapis.com",
    "iam.googleapis.com",
  ])
  project            = var.project_id
  service            = each.value
  disable_on_destroy = false
}

# Artifact Registry for container images
module "artifact_registry" {
  source = "./modules/artifact_registry"

  project_id    = var.project_id
  location      = var.region
  repository_id = var.repo_id
  format        = "DOCKER"
  description   = "Container images for ${var.service_name}"

  depends_on = [google_project_service.services]
}

# Runtime service account for Cloud Run
module "runtime_sa" {
  source = "./modules/service_account"

  project_id   = var.project_id
  account_id   = "api-runtime"
  display_name = "Cloud Run runtime service account"
  description  = "Service account used by Cloud Run service at runtime"
  
  # Add any necessary runtime permissions here
  project_roles = []
}

# Cloud Run service
module "cloud_run" {
  source = "./modules/cloud_run"

  project_id            = var.project_id
  region                = var.region
  service_name          = var.service_name
  container_image       = var.container_image
  service_account_email = module.runtime_sa.email

  # Resource limits
  cpu_limit    = "1"
  memory_limit = "512Mi"

  # Scaling configuration
  min_instances         = 1
  max_instances         = 10
  container_concurrency = 80

  # Performance optimizations
  cpu_boost       = true
  timeout_seconds = 300

  # Public access
  allow_unauthenticated = true

  # Environment variables
  env_vars = {
    ENV = "development"
  }

  depends_on = [
    google_project_service.services,
    module.artifact_registry
  ]
}
