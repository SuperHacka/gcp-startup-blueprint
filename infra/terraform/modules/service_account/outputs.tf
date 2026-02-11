output "email" {
  description = "Email address of the service account"
  value       = google_service_account.sa.email
}

output "name" {
  description = "Fully qualified name of the service account"
  value       = google_service_account.sa.name
}

output "id" {
  description = "ID of the service account"
  value       = google_service_account.sa.id
}
