terraform {
  required_version = ">= 1.7.0"
  required_providers {
    google = {
      source  = "hashicorp/google"
      version = "~> 5.0"
    }
  }
  backend "gcs" {
    bucket = "project-3874c58d-45b4-4210-b6c-tf-state"
    prefix = "mcp-fleet/state"
  }
}

provider "google" {
  project = "project-3874c58d-45b4-4210-b6c"
  region  = "us-central1"
}
