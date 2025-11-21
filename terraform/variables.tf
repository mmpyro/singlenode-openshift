variable "vm" {
  description = "Name of the virtual machine"
  type        = string
}

variable "rg_name" {
  description = "Name of the resource group"
  type        = string
}

variable "rg_location" {
  description = "Location of the resource group"
  type        = string
  default     = "East US"
}

variable "username" {
  description = "Username for the VM admin"
  type        = string
  default     = "openshift"
}

variable "vm_subnet_address" {
  description = "Address space for the VM subnet"
  type        = string
  default     = "10.0.0.0/18"
}

variable "my_ip_address" {
  description = "IP address for security rules"
  type        = string
}

variable "vm_size" {
  description = "Size of the virtual machine"
  type        = string
  default     = "Standard_D32ds_v6"
}

variable "vm_disk_size" {
  description = "Size of the VM disk in GB"
  type        = number
  default     = 500
}

variable "ports" {
  description = "Map of ports for network security rules"
  type = map(object({
    name = string
    port = string
    ip   = string
  }))
  default = {
    "100" = { name = "ssh", port = "22", ip = "YOUR_IP_ADDRESS" }
    "101" = { name = "https", port = "443", ip = "YOUR_IP_ADDRESS" }
    "102" = { name = "openshift", port = "8443", ip = "YOUR_IP_ADDRESS" }
  }
}

variable "subscription_id" {
  description = "Azure subscription ID"
  type        = string
}

variable "ssh_public_key" {
  description = "SSH public key for VM access"
  type        = string
}

variable "tags" {
  description = "Tags to apply to resources"
  type        = map(string)
  default     = {}
}