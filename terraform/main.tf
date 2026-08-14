# 1. Dedicated Machine Service Account for the Agent Fleet
resource "google_service_account" "fleet_agent" {
  account_id   = "mcp-fleet-agent"
  display_name = "MCP Fleet Client OIDC Identity"
}

# 2. Grant Token Creator role to your user account so you can impersonate it locally
resource "google_service_account_iam_member" "token_creator" {
  service_account_id = google_service_account.fleet_agent.name
  role               = "roles/iam.serviceAccountTokenCreator"
  member             = "user:swapnilkhatnani0@gmail.com"
}

# 3. Cloud Run Service Definition (Secured / No Public Access)
resource "google_cloud_run_v2_service" "mcp_server" {
  name     = "secure-mcp-server"
  location = "us-central1"

  template {
    containers {
      image = "us-central1-docker.pkg.dev/project-3874c58d-45b4-4210-b6c/mcp-registry/secure-mcp-server:latest"
      resources {
        limits = {
          memory = "512Mi"
          cpu    = "1"
        }
      }
    }
  }
}

# 4. IAM Binding: Allow the Fleet Agent SA to invoke the Cloud Run service
resource "google_cloud_run_service_iam_member" "invoker" {
  service  = google_cloud_run_v2_service.mcp_server.name
  location = google_cloud_run_v2_service.mcp_server.location
  role     = "roles/run.invoker"
  member   = "serviceAccount:${google_service_account.fleet_agent.email}"
}
