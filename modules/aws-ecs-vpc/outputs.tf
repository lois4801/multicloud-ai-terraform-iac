output "vpc_id" {
  description = "Identifier of the private VPC."
  value       = aws_vpc.this.id
}

output "private_subnet_ids" {
  description = "Private subnet identifiers hosting the Fargate tasks."
  value       = aws_subnet.private[*].id
}

output "ecs_service_name" {
  description = "Name of the ECS Fargate service."
  value       = aws_ecs_service.service.name
}

output "secret_arn" {
  description = "Amazon Resource Name (ARN) of the Secrets Manager secret container (never the secret value)."
  value       = aws_secretsmanager_secret.model_api_key.arn
}

output "monthly_budget_usd" {
  description = "Configured monthly budget ceiling."
  value       = var.monthly_budget_usd
}
