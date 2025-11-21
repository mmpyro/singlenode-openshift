resource "azurerm_public_ip" "vm" {
  name                = "${var.vm}-ip"
  location            = azurerm_resource_group.vm.location
  resource_group_name = azurerm_resource_group.vm.name
  allocation_method   = "Static"

  tags = var.tags
}