output "resource_group_name" {
  description = "Resource group hosting the UAE North deployment."
  value       = azurerm_resource_group.this.name
}

output "container_app_name" {
  description = "Name of the Container App."
  value       = azurerm_container_app.service.name
}

output "key_vault_uri" {
  description = "Key Vault Uniform Resource Identifier (URI); secrets are written out-of-band."
  value       = azurerm_key_vault.this.vault_uri
}

output "private_endpoint_id" {
  description = "Private Endpoint identifier for Key Vault."
  value       = azurerm_private_endpoint.vault.id
}
