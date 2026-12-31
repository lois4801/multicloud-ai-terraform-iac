output "cloud_run_uri" {
  description = "Uniform Resource Identifier (URI) of the internal Cloud Run service."
  value       = google_cloud_run_v2_service.service.uri
}

output "secret_id" {
  description = "Secret Manager secret identifier (never the secret value)."
  value       = google_secret_manager_secret.model_api_key.secret_id
}

output "vpc_connector_id" {
  description = "Serverless VPC Access connector identifier."
  value       = google_vpc_access_connector.this.id
}
