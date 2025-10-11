variable "project_id" {}
variable "region" { default = "asia-southeast1" }
variable "state_bucket" {}
variable "repo_id" { default = "app" } # Artifact Registry repo
variable "service_name" { default = "api-dev" }
variable "container_image" { # will point to your pushed image later
  default = "gcr.io/cloudrun/hello"
}
