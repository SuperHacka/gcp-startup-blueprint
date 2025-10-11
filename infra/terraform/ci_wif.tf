# ---------- CI deployer SA ----------
resource "google_service_account" "deployer" {
  account_id   = "ci-deployer"
  display_name = "CI deployer (GitHub OIDC)"
}

# Roles to deploy & push images
resource "google_project_iam_member" "deployer_roles" {
  for_each = toset([
    "roles/run.admin",
    "roles/artifactregistry.writer",
    "roles/cloudbuild.builds.editor"
  ])
  project = var.project_id
  role    = each.value
  member  = "serviceAccount:${google_service_account.deployer.email}"
}

# Allow deployer SA to act as the runtime SA
resource "google_service_account_iam_member" "deployer_sa_user" {
  service_account_id = google_service_account.runtime.name
  role               = "roles/iam.serviceAccountUser"
  member             = "serviceAccount:${google_service_account.deployer.email}"
}

# ---------- Workload Identity Federation ----------
resource "google_iam_workload_identity_pool" "github" {
  workload_identity_pool_id = "github-pool"
  display_name              = "GitHub Actions"
}

resource "google_iam_workload_identity_pool_provider" "github" {
  workload_identity_pool_id          = google_iam_workload_identity_pool.github.workload_identity_pool_id
  workload_identity_pool_provider_id = "github-provider"
  display_name                       = "GitHub OIDC"
  oidc { issuer_uri = "https://token.actions.githubusercontent.com" }

  # Map GitHub OIDC claims -> attributes we will bind on
  attribute_mapping = {
    "google.subject"             = "assertion.sub"
    "attribute.repository"       = "assertion.repository"        # e.g. OWNER/REPO
    "attribute.repository_owner" = "assertion.repository_owner"  # e.g. OWNER
    "attribute.ref"              = "assertion.ref"               # e.g. refs/heads/staging
  }
  # NOTE: do NOT set attribute_condition here.
}

# Bind your repo to impersonate the deployer SA (EDIT OWNER/REPO!)
resource "google_service_account_iam_member" "wif_binding" {
  service_account_id = google_service_account.deployer.name
  role               = "roles/iam.workloadIdentityUser"
  member             = "principalSet://iam.googleapis.com/${google_iam_workload_identity_pool.github.name}/attribute.repository/OWNER/REPO"
}

# ---------- outputs ----------
output "deployer_sa"  { value = google_service_account.deployer.email }
output "wif_provider" { value = google_iam_workload_identity_pool_provider.github.name }
