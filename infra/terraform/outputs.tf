output "service_url" {
  value = google_cloud_run_service.api.status[0].url
}
output "registry" {
  value = "${var.region}-docker.pkg.dev/${var.project_id}/${google_artifact_registry_repository.repo.repository_id}"
}
