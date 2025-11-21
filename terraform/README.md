# Terraform Azure CRC Infrastructure

This Terraform project provisions Azure infrastructure for deploying OpenShift Local (CRC) on a Red Hat Enterprise Linux VM.

## Prerequisites

- Terraform CLI installed ([installation guide](https://developer.hashicorp.com/terraform/tutorials/aws-get-started/install-cli))
- Azure CLI installed and authenticated
- Azure subscription with appropriate permissions
- SSH key pair at `./.ssh/id_rsa` and `./.ssh/id_rsa.pub`

## Project Structure

```
crc/terraform/
├── Makefile                 # Convenience commands
├── config.tf                # Azure provider configuration
├── crc-install.yml          # Ansible playbook for CRC installation
├── ip.tf                    # Public IP resource
├── network.tf               # Virtual network and subnet resources
├── nsg.tf                   # Network security group and rules
├── outputs.tf               # Terraform outputs (SSH command, inventory)
├── rg.tf                    # Resource group resource
├── variables.tf             # Input variables with defaults
├── version.tf               # Terraform and provider version constraints
├── vm.tf                    # Virtual machine resource
└── README.md                # This file
```

## Configuration

All infrastructure parameters can be customized via Terraform variables. The following variables are available with their default values:

| Variable | Type | Default | Description |
|----------|------|---------|-------------|
| `vm` | string | - | Virtual machine name |
| `rg_name` | string | - | Azure resource group name |
| `rg_location` | string | `East US` | Azure region for resources |
| `username` | string | `openshift` | VM admin username |
| `vm_subnet_address` | string | `10.0.0.0/18` | Subnet CIDR block |
| `my_ip_address` | string | `YOUR_IP_ADDRESS` | Your IP address (for NSG rules) |
| `vm_size` | string | `Standard_D32ds_v6` | Azure VM size |
| `vm_disk_size` | number | `500` | OS disk size in GB |
| `ports` | map | See variables.tf | Map of ports for network security rules |
| `subscription_id` | string | - | Azure subscription ID |
| `ssh_public_key` | string | - | SSH public key for VM access |
| `tags` | map | `{}` | Tags to apply to resources |

### Setting Configuration Values

#### Option 1: Using terraform.tfvars

Create a `terraform.tfvars` file in the project directory:

```hcl
vm = "my-custom-vm"
rg_name = "my_resource_group"
rg_location = "West US"
username = "myuser"
vm_subnet_address = "10.1.0.0/18"
my_ip_address = "192.168.1.100"
vm_size = "Standard_D16ds_v5"
vm_disk_size = 256
subscription_id = "your-subscription-id"
ssh_public_key = "your-ssh-public-key-here"
```

#### Option 2: Using Command Line

Set variables via command line flags:

```bash
terraform apply \
  -var="vm=my-custom-vm" \
  -var="rg_name=my_resource_group" \
  -var="rg_location=West US" \
  -var="username=myuser" \
  -var="vm_subnet_address=10.1.0.0/18" \
  -var="my_ip_address=192.168.1.100" \
  -var="vm_size=Standard_D16ds_v5" \
  -var="vm_disk_size=256" \
  -var="subscription_id=your-subscription-id" \
  -var="ssh_public_key=your-ssh-public-key-here"
```

#### Option 3: Using Environment Variables

Set variables via environment variables (prefix with `TF_VAR_`):

```bash
export TF_VAR_vm="my-custom-vm"
export TF_VAR_rg_name="my_resource_group"
export TF_VAR_vm_size="Standard_D16ds_v5"
export TF_VAR_vm_disk_size=256
export TF_VAR_subscription_id="your-subscription-id"
export TF_VAR_ssh_public_key="your-ssh-public-key-here"
```

## Quick Start

### 1. Configure Required Variables

Create a `terraform.tfvars` file with your Azure subscription ID and SSH public key:

```hcl
subscription_id = "your-subscription-id-here"
ssh_public_key = "ssh-rsa AAAAB3NzaC1yc2EAAAADAQABAAABAQC..."
vm = "crc-vm"
rg_name = "crc-resource-group"
```

### 2. Initialize Terraform

```bash
terraform init
```

### 3. Preview Changes

```bash
terraform plan
```

### 4. Deploy Infrastructure

```bash
make apply
# or manually:
terraform apply --auto-approve
```

### 5. Complete Setup (All Steps)

```bash
make apply
```

This will deploy the infrastructure and generate the Ansible inventory.

## Available Make Targets

```bash
make help         # Show this help message
make apply        # Deploy infrastructure with auto-approve
make destroy      # Destroy infrastructure and clean up state files
make clean        # Remove Terraform state files
make ansible-ping # Test connectivity to deployed VM
make ansible-install # Run CRC installation playbook
```

## Deployment Workflow

### Full Deployment

```bash
# 1. Configure variables in terraform.tfvars
# Edit terraform.tfvars with your subscription ID, SSH key, etc.

# 2. Initialize Terraform
terraform init

# 3. Preview changes
terraform plan

# 4. Deploy
make apply

# 5. Check outputs
terraform output

# 6. Install CRC on the VM
make ansible-install
```

### Accessing the VM

After deployment, get the SSH command:

```bash
terraform output ssh_login
```

Or manually:

```bash
ssh -i ./.ssh/id_rsa openshift@<public-ip>
```

### Testing Connectivity

```bash
make ansible-ping
```

### Installing CRC

```bash
make ansible-install
```

This runs the `crc-install.yml` Ansible playbook which:
- Extends the disk partition and LVM
- Downloads and installs CRC
- Configures CRC with 28 CPUs, 110GB RAM, 350GB disk
- Sets up HAProxy for API proxy
- Configures firewall rules
- Creates and starts CRC systemd service

## Cleanup

### Destroy Infrastructure

```bash
make destroy
```

This will destroy all resources and clean up state files.

### Clean Local Files

```bash
make clean
```

## Troubleshooting

### Resource Group Already Exists

If you get an error that the resource group already exists, either:
1. Use a different `rg_name` via variables
2. Delete the resource group in Azure Portal
3. Use `terraform destroy` to clean up

### SSH Key Not Found

Ensure your SSH keys exist at:
- `./.ssh/id_rsa` (private key)
- `./.ssh/id_rsa.pub` (public key)

Generate them if needed:

```bash
ssh-keygen -t rsa -b 4096 -f ./.ssh/id_rsa -N ""
```

### Ansible Inventory Not Generated

The `inventory` file is automatically generated during deployment. If it's missing:

```bash
terraform output ssh_login
# Then manually create inventory file or re-run deployment
```

### Azure Authentication Issues

Ensure you're logged in to Azure:

```bash
az login
az account set --subscription "your-subscription-id"
```

## Infrastructure Components

The Terraform code creates:

1. **Resource Group** - Container for all resources
2. **Virtual Network** - Network with CIDR `10.0.0.0/16`
3. **Subnet** - Configurable subnet (default: `10.0.0.0/18`)
4. **Public IP** - Static IP for the VM
5. **Network Security Group** - Firewall rules for:
   - SSH (port 22)
   - HTTPS (port 443)
   - OpenShift API (port 8443)
6. **Network Interface** - VM network adapter
7. **Virtual Machine** - RHEL 10 LVM Gen2 VM with:
   - Configurable size (default: `Standard_D32ds_v6`)
   - Configurable disk size (default: 500GB)
   - SSH key authentication
   - No password authentication

## Outputs

After deployment, the following outputs are available:

- `ssh_login` - SSH command to connect to the VM

Example:

```bash
ssh -i ./.ssh/id_rsa openshift@<public-ip>
```

## Cost Estimation

The default configuration uses `Standard_D32ds_v6` which is a high-performance VM. Costs vary by region. Check [Azure Pricing Calculator](https://azure.microsoft.com/en-us/pricing/calculator/) for estimates.

To reduce costs, use a smaller VM size:

```bash
terraform apply -var="vm_size=Standard_D4s_v3"
```

## Security Considerations

1. **IP Whitelisting** - Update `my_ip_address` to restrict access to your IP
2. **SSH Keys** - Ensure your private key is secure and not committed to version control
3. **Resource Group** - Use descriptive names to track resources
4. **Tags** - Add tags in variables for cost tracking and organization

## Additional Resources

- [Terraform Documentation](https://developer.hashicorp.com/terraform/docs)
- [Terraform Azure Provider](https://registry.terraform.io/providers/hashicorp/azurerm/latest/docs)
- [OpenShift Local (CRC)](https://crc.dev/)
- [Azure VM Sizes](https://docs.microsoft.com/en-us/azure/virtual-machines/sizes)

## Support

For issues or questions:
1. Check the troubleshooting section above
2. Review Terraform logs: `terraform show`
3. Check Azure Portal for resource status
4. Review Ansible playbook output for CRC installation issues