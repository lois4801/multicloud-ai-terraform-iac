# Synthetic demonstration root module that composes all three cloud modules.
# No real cloud credentials are required to validate this configuration.

terraform {
  required_version = ">= 1.6.0"
}

provider "aws" {
  region = "ca-central-1"
}

provider "azurerm" {
  features {}
}

provider "google" {
  project = "synthetic-ai-demo"
  region  = "northamerica-northeast1"
}

module "aws_canada" {
  source      = "../../modules/aws-ecs-vpc"
  name_prefix = "ai-service"
  environment = "demo"
  aws_region  = "ca-central-1"
}

module "azure_uae" {
  source      = "../../modules/azure-uae-container-apps"
  name_prefix = "aiservice"
  environment = "demo"
  location    = "uaenorth"
}

module "gcp_canada" {
  source      = "../../modules/gcp-cloud-run"
  name_prefix = "ai-service"
  environment = "demo"
  region      = "northamerica-northeast1"
}
