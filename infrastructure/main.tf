# SatyaBodh Production Infrastructure on Google Cloud Platform
# Terraform configuration for scalable, secure, and compliant deployment

terraform {
  required_version = ">= 1.0"
  required_providers {
    google = {
      source  = "hashicorp/google"
      version = "~> 4.0"
    }
    google-beta = {
      source  = "hashicorp/google-beta"
      version = "~> 4.0"
    }
  }
  
  backend "gcs" {
    bucket = "satyabodh-terraform-state"
    prefix = "production"
  }
}

# Variables
variable "project_id" {
  description = "GCP Project ID"
  type        = string
  default     = "satyabodh-production"
}

variable "region" {
  description = "GCP Region"
  type        = string
  default     = "asia-south1"  # Mumbai region for Indian users
}

variable "environment" {
  description = "Environment name"
  type        = string
  default     = "production"
}

# Provider configuration
provider "google" {
  project = var.project_id
  region  = var.region
}

provider "google-beta" {
  project = var.project_id
  region  = var.region
}

# Data sources
data "google_client_config" "default" {}

# VPC Network
resource "google_compute_network" "satyabodh_vpc" {
  name                    = "satyabodh-vpc"
  auto_create_subnetworks = false
  description             = "SatyaBodh VPC network"
}

resource "google_compute_subnetwork" "satyabodh_subnet" {
  name          = "satyabodh-subnet"
  ip_cidr_range = "10.0.0.0/24"
  region        = var.region
  network       = google_compute_network.satyabodh_vpc.name
  description   = "SatyaBodh main subnet"

  secondary_ip_range {
    range_name    = "gke-pods"
    ip_cidr_range = "10.1.0.0/16"
  }

  secondary_ip_range {
    range_name    = "gke-services"
    ip_cidr_range = "10.2.0.0/20"
  }
}

# Cloud NAT for outbound internet access
resource "google_compute_router" "satyabodh_router" {
  name    = "satyabodh-router"
  region  = var.region
  network = google_compute_network.satyabodh_vpc.id
}

resource "google_compute_router_nat" "satyabodh_nat" {
  name   = "satyabodh-nat"
  router = google_compute_router.satyabodh_router.name
  region = var.region

  nat_ip_allocate_option             = "AUTO_ONLY"
  source_subnetwork_ip_ranges_to_nat = "ALL_SUBNETWORKS_ALL_IP_RANGES"

  log_config {
    enable = true
    filter = "ERRORS_ONLY"
  }
}

# GKE Cluster
resource "google_container_cluster" "satyabodh_gke" {
  name     = "satyabodh-cluster"
  location = var.region

  # Network configuration
  network    = google_compute_network.satyabodh_vpc.name
  subnetwork = google_compute_subnetwork.satyabodh_subnet.name

  # Remove default node pool
  remove_default_node_pool = true
  initial_node_count       = 1

  # IP allocation policy for pods and services
  ip_allocation_policy {
    cluster_secondary_range_name  = "gke-pods"
    services_secondary_range_name = "gke-services"
  }

  # Master configuration
  master_auth {
    client_certificate_config {
      issue_client_certificate = false
    }
  }

  # Network policy
  network_policy {
    enabled = true
  }

  # Private cluster configuration
  private_cluster_config {
    enable_private_nodes    = true
    enable_private_endpoint = false
    master_ipv4_cidr_block  = "172.16.0.0/28"
  }

  # Workload Identity
  workload_identity_config {
    workload_pool = "${var.project_id}.svc.id.goog"
  }

  # Addons
  addons_config {
    horizontal_pod_autoscaling {
      disabled = false
    }
    http_load_balancing {
      disabled = false
    }
    network_policy_config {
      disabled = false
    }
  }

  # Maintenance window
  maintenance_policy {
    daily_maintenance_window {
      start_time = "03:00"  # 3 AM IST
    }
  }
}

# Node pools
resource "google_container_node_pool" "satyabodh_main_pool" {
  name       = "main-pool"
  cluster    = google_container_cluster.satyabodh_gke.name
  location   = var.region
  node_count = 3

  management {
    auto_repair  = true
    auto_upgrade = true
  }

  autoscaling {
    min_node_count = 2
    max_node_count = 10
  }

  node_config {
    machine_type = "e2-standard-4"
    disk_size_gb = 100
    disk_type    = "pd-ssd"

    oauth_scopes = [
      "https://www.googleapis.com/auth/cloud-platform"
    ]

    labels = {
      env        = var.environment
      node-pool  = "main"
      component  = "app"
    }

    tags = ["satyabodh-node"]

    workload_metadata_config {
      mode = "GKE_METADATA"
    }
  }
}

# ML workload node pool with GPUs
resource "google_container_node_pool" "satyabodh_ml_pool" {
  name       = "ml-pool"
  cluster    = google_container_cluster.satyabodh_gke.name
  location   = var.region
  node_count = 1

  management {
    auto_repair  = true
    auto_upgrade = true
  }

  autoscaling {
    min_node_count = 0
    max_node_count = 3
  }

  node_config {
    machine_type = "n1-standard-4"
    disk_size_gb = 200
    disk_type    = "pd-ssd"

    guest_accelerator {
      type  = "nvidia-tesla-t4"
      count = 1
    }

    oauth_scopes = [
      "https://www.googleapis.com/auth/cloud-platform"
    ]

    labels = {
      env        = var.environment
      node-pool  = "ml"
      component  = "ml-processing"
    }

    tags = ["satyabodh-ml-node"]

    taint {
      key    = "ml-workload"
      value  = "true"
      effect = "NO_SCHEDULE"
    }

    workload_metadata_config {
      mode = "GKE_METADATA"
    }
  }
}

# Cloud SQL PostgreSQL instance
resource "google_sql_database_instance" "satyabodh_db" {
  name             = "satyabodh-db"
  database_version = "POSTGRES_14"
  region           = var.region
  deletion_protection = true

  settings {
    tier              = "db-custom-4-16384"  # 4 vCPU, 16GB RAM
    availability_type = "REGIONAL"           # Multi-zone for HA
    disk_type         = "PD_SSD"
    disk_size         = 100
    disk_autoresize   = true

    backup_configuration {
      enabled                        = true
      start_time                     = "02:00"  # 2 AM IST
      location                       = var.region
      point_in_time_recovery_enabled = true
      transaction_log_retention_days = 7
    }

    database_flags {
      name  = "log_checkpoints"
      value = "on"
    }

    database_flags {
      name  = "log_connections"
      value = "on"
    }

    database_flags {
      name  = "log_disconnections"
      value = "on"
    }

    ip_configuration {
      ipv4_enabled    = false
      private_network = google_compute_network.satyabodh_vpc.id
      require_ssl     = true
    }

    maintenance_window {
      day          = 7  # Sunday
      hour         = 3  # 3 AM IST
      update_track = "stable"
    }
  }
}

resource "google_sql_database" "satyabodh_database" {
  name     = "satyabodh"
  instance = google_sql_database_instance.satyabodh_db.name
}

resource "google_sql_user" "satyabodh_user" {
  name     = "satyabodh"
  instance = google_sql_database_instance.satyabodh_db.name
  password = random_password.db_password.result
}

resource "random_password" "db_password" {
  length  = 32
  special = true
}

# Redis instance for caching
resource "google_redis_instance" "satyabodh_redis" {
  name           = "satyabodh-redis"
  tier           = "STANDARD_HA"
  memory_size_gb = 4
  region         = var.region

  authorized_network = google_compute_network.satyabodh_vpc.id
  connect_mode       = "PRIVATE_SERVICE_ACCESS"
  redis_version      = "REDIS_6_X"

  display_name = "SatyaBodh Redis Cache"

  maintenance_policy {
    weekly_maintenance_window {
      day = "SUNDAY"
      start_time {
        hours   = 3
        minutes = 0
      }
    }
  }
}

# Google Cloud Storage buckets
resource "google_storage_bucket" "satyabodh_uploads" {
  name     = "${var.project_id}-uploads"
  location = var.region

  uniform_bucket_level_access = true

  versioning {
    enabled = true
  }

  lifecycle_rule {
    condition {
      age = 90
    }
    action {
      type = "Delete"
    }
  }

  cors {
    origin          = ["https://satyabodh.in"]
    method          = ["GET", "HEAD", "PUT", "POST", "DELETE"]
    response_header = ["*"]
    max_age_seconds = 3600
  }
}

resource "google_storage_bucket" "satyabodh_ml_models" {
  name     = "${var.project_id}-ml-models"
  location = var.region

  uniform_bucket_level_access = true

  versioning {
    enabled = true
  }
}

# Load Balancer with SSL
resource "google_compute_global_address" "satyabodh_ip" {
  name = "satyabodh-ip"
}

resource "google_compute_managed_ssl_certificate" "satyabodh_ssl" {
  name = "satyabodh-ssl"

  managed {
    domains = ["satyabodh.in", "www.satyabodh.in", "api.satyabodh.in"]
  }
}

# Secret Manager for sensitive configuration
resource "google_secret_manager_secret" "db_password" {
  secret_id = "db-password"

  replication {
    automatic = true
  }
}

resource "google_secret_manager_secret_version" "db_password_version" {
  secret      = google_secret_manager_secret.db_password.id
  secret_data = random_password.db_password.result
}

# IAM Service Accounts
resource "google_service_account" "satyabodh_app" {
  account_id   = "satyabodh-app"
  display_name = "SatyaBodh Application Service Account"
  description  = "Service account for SatyaBodh application"
}

resource "google_service_account" "satyabodh_ml" {
  account_id   = "satyabodh-ml"
  display_name = "SatyaBodh ML Service Account"
  description  = "Service account for SatyaBodh ML workloads"
}

# IAM bindings
resource "google_project_iam_member" "satyabodh_app_sql" {
  project = var.project_id
  role    = "roles/cloudsql.client"
  member  = "serviceAccount:${google_service_account.satyabodh_app.email}"
}

resource "google_project_iam_member" "satyabodh_app_storage" {
  project = var.project_id
  role    = "roles/storage.objectAdmin"
  member  = "serviceAccount:${google_service_account.satyabodh_app.email}"
}

resource "google_project_iam_member" "satyabodh_ml_ai" {
  project = var.project_id
  role    = "roles/aiplatform.user"
  member  = "serviceAccount:${google_service_account.satyabodh_ml.email}"
}

# Monitoring and Logging
resource "google_monitoring_notification_channel" "email" {
  display_name = "SatyaBodh Email Alerts"
  type         = "email"
  labels = {
    email_address = "alerts@satyabodh.in"
  }
}

resource "google_monitoring_alert_policy" "high_error_rate" {
  display_name = "High Error Rate"
  combiner     = "OR"

  conditions {
    display_name = "Error rate above 5%"

    condition_threshold {
      filter          = "resource.type=\"gke_container\""
      duration        = "300s"
      comparison      = "COMPARISON_GT"
      threshold_value = 0.05

      aggregations {
        alignment_period   = "60s"
        per_series_aligner = "ALIGN_RATE"
      }
    }
  }

  notification_channels = [google_monitoring_notification_channel.email.name]
}

# Outputs
output "cluster_name" {
  description = "GKE cluster name"
  value       = google_container_cluster.satyabodh_gke.name
}

output "cluster_location" {
  description = "GKE cluster location"
  value       = google_container_cluster.satyabodh_gke.location
}

output "database_connection_name" {
  description = "Database connection name"
  value       = google_sql_database_instance.satyabodh_db.connection_name
  sensitive   = true
}

output "redis_host" {
  description = "Redis host"
  value       = google_redis_instance.satyabodh_redis.host
  sensitive   = true
}

output "load_balancer_ip" {
  description = "Load balancer IP address"
  value       = google_compute_global_address.satyabodh_ip.address
}
