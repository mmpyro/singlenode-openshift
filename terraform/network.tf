resource "azurerm_virtual_network" "vnet_vm" {
  name                = "${var.vm}-network"
  address_space       = ["10.0.0.0/16"]
  location            = azurerm_resource_group.vm.location
  resource_group_name = azurerm_resource_group.vm.name

  tags = var.tags
}

resource "azurerm_subnet" "subnet_vm" {
  name                 = var.vm
  resource_group_name  = azurerm_resource_group.vm.name
  virtual_network_name = azurerm_virtual_network.vnet_vm.name
  address_prefixes     = [var.vm_subnet_address]
}