resource "azurerm_resource_group" "vm" {
  name     = var.rg_name
  location = var.rg_location

  tags = var.tags
}