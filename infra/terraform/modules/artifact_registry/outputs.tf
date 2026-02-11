output "repository_id" {
  description = "ID of the created repository"
  value       = google_artifact_registry_repository.repo.id
}

output "repository_name" {
  description = "Name of the created repository"
  value       = google_artifact_registry_repository.repo.name
}

output "repository_url" {
  description = "URL of the created repository"
  value       = "${var.location}-docker.pkg.dev/${var.project_id}/${var.repository_id}"
}
