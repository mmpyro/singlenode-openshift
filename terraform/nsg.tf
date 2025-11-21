resource "azurerm_network_security_group" "nsg_vm" {

  name                = "nsg-${var.vm}"
  location            = azurerm_resource_group.vm.location
  resource_group_name = azurerm_resource_group.vm.name

  dynamic "security_rule" {
    for_each = merge(var.ports, { 201 = { name = "httpsSelfReference", port = "443", ip = azurerm_public_ip.vm.ip_address } })
    content {
      name                       = security_rule.value.name
      priority                   = security_rule.key
      direction                  = "Inbound"
      access                     = "Allow"
      protocol                   = "Tcp"
      source_port_range          = "*"
      destination_port_range     = security_rule.value.port
      source_address_prefix      = "${security_rule.value.ip}/32"
      destination_address_prefix = "*"
    }
  }
  tags = var.tags
}

resource "azurerm_subnet_network_security_group_association" "nsg_vm" {
  subnet_id                 = azurerm_subnet.subnet_vm.id
  network_security_group_id = azurerm_network_security_group.nsg_vm.id
}
