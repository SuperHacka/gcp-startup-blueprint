terraform {
  backend "gcs" {} # no variables here
  required_providers { google = { source = "hashicorp/google", version = "~> 5.0" } }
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
    "cloudbuild.googleapis.com"
  ])
  project            = var.project_id
  service            = each.value
  disable_on_destroy = false
}

# Docker registry (regional Artifact Registry)
resource "google_artifact_registry_repository" "repo" {
  location      = var.region
  repository_id = var.repo_id
  format        = "DOCKER"
  depends_on    = [google_project_service.services]
}

# Runtime service account for Cloud Run
resource "google_service_account" "runtime" {
  account_id   = "api-runtime"
  display_name = "Cloud Run runtime"
}

# Cloud Run service (starts on a placeholder image)
resource "google_cloud_run_service" "api" {
  name     = var.service_name
  location = var.region
  template {
    spec {
      service_account_name = google_service_account.runtime.email
      containers {
        image = var.container_image
        resources { limits = { cpu = "1", memory = "512Mi" } }
      }
      container_concurrency = 80
    }
    metadata {
      annotations = {
        "autoscaling.knative.dev/minScale" = "1"
        "autoscaling.knative.dev/maxScale" = "10"
      }
    }
  }
  traffic {
    percent         = 100
    latest_revision = true
  }
  depends_on = [google_project_service.services]
}

# Public invoke for demo (remove later if fronting with API Gateway)
resource "google_cloud_run_service_iam_member" "public_invoker" {
  location = var.region
  service  = google_cloud_run_service.api.name
  role     = "roles/run.invoker"
  member   = "allUsers"
}
