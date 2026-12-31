# Google Cloud Platform (GCP) module: Cloud Run with internal-only ingress, Secret Manager, a Serverless
# Virtual Private Cloud (VPC) Access connector, Cloud Monitoring alerts, and a billing budget alert.

resource "google_compute_network" "this" {
  name                    = "${var.name_prefix}-${var.environment}-vpc"
  project                 = var.project_id
  auto_create_subnetworks = false
}

resource "google_compute_subnetwork" "connector" {
  name                     = "${var.name_prefix}-${var.environment}-connector"
  project                  = var.project_id
  region                   = var.region
  network                  = google_compute_network.this.id
  ip_cidr_range            = "10.8.0.0/28"
  private_ip_google_access = true
}

resource "google_vpc_access_connector" "this" {
  name    = "${substr(var.name_prefix, 0, 12)}-${var.environment}-cx"
  project = var.project_id
  region  = var.region
  subnet {
    name = google_compute_subnetwork.connector.name
  }
  min_instances = 2
  max_instances = 3
}

resource "google_secret_manager_secret" "model_api_key" {
  secret_id = "${var.name_prefix}-${var.environment}-model-api-key"
  project   = var.project_id
  labels    = local.required_labels

  replication {
    user_managed {
      replicas {
        location = var.region
      }
    }
  }
}

resource "google_service_account" "runtime" {
  account_id   = "${substr(var.name_prefix, 0, 20)}-${var.environment}"
  project      = var.project_id
  display_name = "Cloud Run runtime identity for the AI microservice"
}

resource "google_secret_manager_secret_iam_member" "runtime_access" {
  project   = var.project_id
  secret_id = google_secret_manager_secret.model_api_key.secret_id
  role      = "roles/secretmanager.secretAccessor"
  member    = "serviceAccount:${google_service_account.runtime.email}"
}

resource "google_cloud_run_v2_service" "service" {
  name     = "${var.name_prefix}-${var.environment}"
  project  = var.project_id
  location = var.region
  ingress  = "INGRESS_TRAFFIC_INTERNAL_ONLY"
  labels   = local.required_labels

  template {
    service_account = google_service_account.runtime.email
    labels          = local.required_labels

    scaling {
      min_instance_count = var.min_instances
      max_instance_count = var.max_instances
    }

    vpc_access {
      connector = google_vpc_access_connector.this.id
      egress    = "ALL_TRAFFIC"
    }

    containers {
      image = var.container_image

      ports {
        container_port = var.container_port
      }

      resources {
        limits = {
          cpu    = var.cpu
          memory = var.memory
        }
      }

      env {
        name = "MODEL_API_KEY"
        value_source {
          secret_key_ref {
            secret  = google_secret_manager_secret.model_api_key.secret_id
            version = "latest"
          }
        }
      }
    }
  }
}

resource "google_monitoring_alert_policy" "latency" {
  display_name = "${var.name_prefix}-${var.environment} p95 latency above 1500 ms"
  project      = var.project_id
  combiner     = "OR"

  conditions {
    display_name = "Cloud Run request latency p95"
    condition_threshold {
      filter          = "resource.type = \"cloud_run_revision\" AND resource.labels.service_name = \"${google_cloud_run_v2_service.service.name}\" AND metric.type = \"run.googleapis.com/request_latencies\""
      comparison      = "COMPARISON_GT"
      threshold_value = 1500
      duration        = "300s"

      aggregations {
        alignment_period     = "300s"
        per_series_aligner   = "ALIGN_PERCENTILE_95"
        cross_series_reducer = "REDUCE_MEAN"
      }
    }
  }

  user_labels = local.required_labels
}

resource "google_billing_budget" "monthly" {
  billing_account = var.billing_account_id
  display_name    = "${var.name_prefix}-${var.environment}-monthly"

  budget_filter {
    projects = ["projects/${var.project_id}"]
  }

  amount {
    specified_amount {
      currency_code = "USD"
      units         = tostring(var.monthly_budget_usd)
    }
  }

  threshold_rules {
    threshold_percent = 0.8
  }

  threshold_rules {
    threshold_percent = 1.0
    spend_basis       = "FORECASTED_SPEND"
  }
}
