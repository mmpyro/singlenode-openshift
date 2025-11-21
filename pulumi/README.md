# Pulumi Azure CRC Infrastructure

This Pulumi project provisions Azure infrastructure for deploying OpenShift Local (CRC) on a Red Hat Enterprise Linux VM.

## Prerequisites

- Python 3.8+
- Pulumi CLI installed ([installation guide](https://www.pulumi.com/docs/get-started/install/))
- Azure CLI installed and authenticated
- Azure subscription with appropriate permissions
- SSH key pair at `./.ssh/id_rsa` and `./.ssh/id_rsa.pub`

## Project Structure

```
crc/pulumi/
├── __main__.py              # Main Pulumi infrastructure code
├── Pulumi.yaml              # Project configuration
├── Pulumi.dev.yaml          # Stack-specific configuration (dev environment)
├── requirements.txt         # Python dependencies
├── Makefile                 # Convenience commands
├── crc-install.yml          # Ansible playbook for CRC installation
└── README.md                # This file
```

## Configuration

All infrastructure parameters can be customized via Pulumi configuration. The following parameters are available with their default values:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `vm` | string | `marszalek-sno-dev` | Virtual machine name |
| `rg_name` | string | `marszalek_sno_dev` | Azure resource group name |
| `rg_location` | string | `East US` | Azure region for resources |
| `username` | string | `openshift` | VM admin username |
| `vm_subnet_address` | string | `10.0.0.0/18` | Subnet CIDR block |
| `my_ip_address` | string | `YOUR_IP_ADDRESS` | Your IP address (for NSG rules) |
| `vm_size` | string | `Standard_D32ds_v6` | Azure VM size |
| `vm_disk_size` | integer | `500` | OS disk size in GB |

### Setting Configuration Values

#### Option 1: Using Pulumi CLI

Set configuration values for the current stack:

```bash
# Set string values
pulumi config set vm "my-custom-vm"
pulumi config set rg_name "my_resource_group"
pulumi config set rg_location "West US"
pulumi config set username "myuser"
pulumi config set vm_subnet_address "10.1.0.0/18"
pulumi config set my_ip_address "192.168.1.100"
pulumi config set vm_size "Standard_D16ds_v5"

# Set integer values
pulumi config set vm_disk_size 256
```

#### Option 2: Using Pulumi.dev.yaml

Edit `Pulumi.dev.yaml` to include configuration values:

```yaml
config:
  azure:subscriptionId: "your-subscription-id"
  crc-azure:vm: "my-custom-vm"
  crc-azure:rg_name: "my_resource_group"
  crc-azure:rg_location: "West US"
  crc-azure:username: "myuser"
  crc-azure:vm_subnet_address: "10.1.0.0/18"
  crc-azure:my_ip_address: "192.168.1.100"
  crc-azure:vm_size: "Standard_D16ds_v5"
  crc-azure:vm_disk_size: 256
```

#### Option 3: Using Environment Variables

Set configuration via environment variables (prefix with `PULUMI_CONFIG_`):

```bash
export PULUMI_CONFIG_crc-azure:vm="my-custom-vm"
export PULUMI_CONFIG_crc-azure:rg_name="my_resource_group"
export PULUMI_CONFIG_crc-azure:vm_size="Standard_D16ds_v5"
export PULUMI_CONFIG_crc-azure:vm_disk_size=256
```

## Quick Start

### 1. Install Dependencies

```bash
make install
# or manually:
pip install -r requirements.txt
```

### 2. Setup Pulumi Stack

```bash
make setup
# or manually:
pulumi stack init dev
```

### 3. Configure Azure Subscription

Edit `Pulumi.dev.yaml` and add your Azure subscription ID:

```yaml
config:
  azure:subscriptionId: "your-subscription-id-here"
```

### 4. (Optional) Customize Configuration

Override default values as needed:

```bash
pulumi config set my_ip_address "YOUR_IP_ADDRESS"
pulumi config set vm_size "Standard_D16ds_v5"
```

### 5. Preview Changes

```bash
make preview
# or manually:
pulumi preview
```

### 6. Deploy Infrastructure

```bash
make create
# or manually:
pulumi up --yes
```

### 7. Complete Setup (All Steps)

```bash
make all
```

This will install dependencies, setup the stack, and create infrastructure in one command.

## Available Make Targets

```bash
make help              # Show all available targets
make install           # Install Python dependencies
make setup             # Initialize Pulumi stack
make create            # Create infrastructure (pulumi up)
make destroy           # Delete infrastructure (pulumi destroy)
make force-destroy     # Force delete with refresh (for stuck resources)
make preview           # Preview changes (pulumi preview)
make status            # Show stack status and outputs
make config            # Show stack configuration
make clean             # Clean up local files
make all               # Install, setup, and create infrastructure
make ansible-ping      # Test connectivity to deployed VM
make ansible-install   # Run CRC installation playbook
```

## Deployment Workflow

### Full Deployment

```bash
# 1. Install dependencies
make install

# 2. Setup stack
make setup

# 3. Configure Azure subscription in Pulumi.dev.yaml
# Edit Pulumi.dev.yaml and add your subscription ID

# 4. Preview changes
make preview

# 5. Deploy
make create

# 6. Check outputs
make status

# 7. Install CRC on the VM
make ansible-install
```

### Accessing the VM

After deployment, get the SSH command:

```bash
pulumi stack output ssh_login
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

### Force Destroy (for stuck resources)

```bash
make force-destroy
```

### Clean Local Files

```bash
make clean
```

## Stack Management

### List Stacks

```bash
pulumi stack ls
```

### Select Stack

```bash
pulumi stack select dev
```

### Show Stack Outputs

```bash
pulumi stack output
```

### Show Specific Output

```bash
pulumi stack output ssh_login
```

## Troubleshooting

### Resource Group Already Exists

If you get an error that the resource group already exists, either:
1. Use a different `rg_name` via configuration
2. Delete the resource group in Azure Portal
3. Use `make force-destroy` to clean up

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
pulumi stack output ssh_login
# Then manually create inventory file or re-run deployment
```

### Azure Authentication Issues

Ensure you're logged in to Azure:

```bash
az login
az account set --subscription "your-subscription-id"
```

## Infrastructure Components

The Pulumi code creates:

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
pulumi config set vm_size "Standard_D4s_v3"
```

## Security Considerations

1. **IP Whitelisting** - Update `my_ip_address` to restrict access to your IP
2. **SSH Keys** - Ensure your private key is secure and not committed to version control
3. **Resource Group** - Use descriptive names to track resources
4. **Tags** - Add tags in `__main__.py` for cost tracking and organization

## Additional Resources

- [Pulumi Documentation](https://www.pulumi.com/docs/)
- [Pulumi Azure Provider](https://www.pulumi.com/docs/reference/pkg/azure/)
- [OpenShift Local (CRC)](https://crc.dev/)
- [Azure VM Sizes](https://docs.microsoft.com/en-us/azure/virtual-machines/sizes)

## Support

For issues or questions:
1. Check the troubleshooting section above
2. Review Pulumi logs: `pulumi stack export`
3. Check Azure Portal for resource status
4. Review Ansible playbook output for CRC installation issues
