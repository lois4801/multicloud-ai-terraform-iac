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

variable "aws_region" {
  description = "Amazon Web Services (AWS) region. Defaults to Canada Central for Canadian data residency."
  type        = string
  default     = "ca-central-1"

  validation {
    condition     = contains(["ca-central-1", "ca-west-1", "me-central-1"], var.aws_region)
    error_message = "aws_region must be a Canadian (ca-central-1, ca-west-1) or United Arab Emirates (me-central-1) residency region."
  }
}

variable "container_image" {
  description = "Container image for the Artificial Intelligence (AI) microservice."
  type        = string
  default     = "public.ecr.aws/docker/library/python:3.12-slim"
}

variable "container_port" {
  description = "Port exposed by the container."
  type        = number
  default     = 8080
}

variable "task_cpu" {
  description = "Fargate task CPU units (256 = 0.25 vCPU)."
  type        = number
  default     = 512
}

variable "task_memory" {
  description = "Fargate task memory in MiB."
  type        = number
  default     = 1024
}

variable "desired_count" {
  description = "Number of Fargate tasks to run."
  type        = number
  default     = 2
}

variable "vpc_cidr" {
  description = "Classless Inter-Domain Routing (CIDR) block for the Virtual Private Cloud (VPC)."
  type        = string
  default     = "10.40.0.0/16"
}

variable "availability_zones" {
  description = "Two Availability Zones used for private subnets."
  type        = list(string)
  default     = ["ca-central-1a", "ca-central-1b"]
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

variable "budget_alert_email" {
  description = "Email address that receives budget threshold alerts."
  type        = string
  default     = "finops-alerts@example.com"
}

variable "log_retention_days" {
  description = "CloudWatch log retention in days."
  type        = number
  default     = 30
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
