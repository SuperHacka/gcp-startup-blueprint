# Service URL
output "service_url" {
  description = "URL of the deployed Cloud Run service"
  value       = module.cloud_run.service_url
}

# Service name
output "service_name" {
  description = "Name of the Cloud Run service"
  value       = module.cloud_run.service_name
}

# Artifact Registry repository URL
output "artifact_registry_url" {
  description = "URL of the Artifact Registry repository"
  value       = module.artifact_registry.repository_url
}

# Runtime service account
output "runtime_sa_email" {
  description = "Email of the runtime service account"
  value       = module.runtime_sa.email
}
