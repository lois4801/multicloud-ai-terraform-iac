variable "name_prefix" {
  description = "Prefix applied to every resource name."
  type        = string
  default     = "aiservice"
}

variable "environment" {
  description = "Deployment environment name (for example dev, staging, prod)."
  type        = string
  default     = "dev"
}

variable "location" {
  description = "Microsoft Azure region. Defaults to UAE North for United Arab Emirates (UAE) data residency."
  type        = string
  default     = "uaenorth"

  validation {
    condition     = contains(["uaenorth", "uaecentral", "canadacentral", "canadaeast"], var.location)
    error_message = "location must be a UAE (uaenorth, uaecentral) or Canadian (canadacentral, canadaeast) residency region."
  }
}

variable "container_image" {
  description = "Container image for the Artificial Intelligence (AI) microservice."
  type        = string
  default     = "mcr.microsoft.com/k8se/quickstart:latest"
}

variable "container_port" {
  description = "Port exposed by the container (ingress is internal to the environment)."
  type        = number
  default     = 8080
}

variable "cpu" {
  description = "vCPU allocated to each replica."
  type        = number
  default     = 0.5
}

variable "memory" {
  description = "Memory allocated to each replica."
  type        = string
  default     = "1Gi"
}

variable "min_replicas" {
  description = "Minimum replica count."
  type        = number
  default     = 1
}

variable "max_replicas" {
  description = "Maximum replica count."
  type        = number
  default     = 3
}

variable "monthly_budget_usd" {
  description = "Monthly cost ceiling in United States dollars (USD) for the resource group budget."
  type        = number
  default     = 150

  validation {
    condition     = var.monthly_budget_usd > 0 && var.monthly_budget_usd <= 1000
    error_message = "monthly_budget_usd must be greater than 0 and at most 1000 to enforce the FinOps cost ceiling."
  }
}

variable "budget_alert_email" {
  description = "Email address that receives budget threshold alerts."
  type        = string
  default     = "finops-alerts@example.com"
}

variable "tags" {
  description = "Additional tags merged into the required governance tags."
  type        = map(string)
  default     = {}
}

locals {
  required_tags = merge(var.tags, {
    Project     = var.name_prefix
    Environment = var.environment
    Owner       = "platform-engineering"
    CostCenter  = "ai-platform"
    ManagedBy   = "terraform"
    DataClass   = "synthetic"
  })
}
