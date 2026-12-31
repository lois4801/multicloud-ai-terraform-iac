variable "project_id" {
  description = "Google Cloud Platform (GCP) project identifier."
  type        = string
  default     = "synthetic-ai-demo"
}

variable "billing_account_id" {
  description = "Billing account identifier used by the budget alert (placeholder for synthetic demos)."
  type        = string
  default     = "000000-000000-000000"
}

variable "name_prefix" {
  description = "Prefix applied to every resource name."
  type        = string
  default     = "ai-service"
}

variable "environment" {
  description = "Deployment environment name (for example dev, staging, prod)."
  type        = string
  default     = "dev"
}

variable "region" {
  description = "GCP region. Defaults to Montreal for Canadian data residency."
  type        = string
  default     = "northamerica-northeast1"

  validation {
    condition     = contains(["northamerica-northeast1", "northamerica-northeast2", "me-central1", "me-central2"], var.region)
    error_message = "region must be a Canadian (Montreal, Toronto) or Middle East residency region."
  }
}

variable "container_image" {
  description = "Container image for the Artificial Intelligence (AI) microservice."
  type        = string
  default     = "us-docker.pkg.dev/cloudrun/container/hello"
}

variable "container_port" {
  description = "Port exposed by the container."
  type        = number
  default     = 8080
}

variable "cpu" {
  description = "vCPU limit per instance."
  type        = string
  default     = "1"
}

variable "memory" {
  description = "Memory limit per instance."
  type        = string
  default     = "1Gi"
}

variable "min_instances" {
  description = "Minimum instance count."
  type        = number
  default     = 0
}

variable "max_instances" {
  description = "Maximum instance count."
  type        = number
  default     = 4
}

variable "monthly_budget_usd" {
  description = "Monthly cost ceiling in United States dollars (USD) for the budget alert."
  type        = number
  default     = 150

  validation {
    condition     = var.monthly_budget_usd > 0 && var.monthly_budget_usd <= 1000
    error_message = "monthly_budget_usd must be greater than 0 and at most 1000 to enforce the FinOps cost ceiling."
  }
}

variable "labels" {
  description = "Additional labels merged into the required governance labels."
  type        = map(string)
  default     = {}
}

locals {
  required_labels = merge(var.labels, {
    project     = var.name_prefix
    environment = var.environment
    owner       = "platform-engineering"
    cost_center = "ai-platform"
    managed_by  = "terraform"
    data_class  = "synthetic"
  })
}
