import pulumi
import pulumi_azure as azure

config = pulumi.Config()
# Configuration variables from Pulumi config with defaults
vm = config.require("vm")
rg_name = config.require("rg_name")
rg_location = config.get("rg_location") or "East US"
username = config.get("username") or "openshift"
vm_subnet_address = config.get("vm_subnet_address") or "10.0.0.0/18"
my_ip_address = config.require("my_ip_address")
vm_size = config.get("vm_size") or "Standard_D32ds_v6"
vm_disk_size = config.get_int("vm_disk_size") or 500

ports = {
    100: {"name": "ssh", "port": "22", "ip": my_ip_address},
    101: {"name": "https", "port": "443", "ip": my_ip_address},
    102: {"name": "openshift", "port": "8443", "ip": my_ip_address}
}

tags = {
    # Add your tags here:
    # "Owner": "your email"
}

# Create Resource Group
resource_group = azure.core.ResourceGroup("vm",
    name=rg_name,
    location=rg_location,
    tags=tags
)

# Create Virtual Network
virtual_network = azure.network.VirtualNetwork("vnet_vm",
    name=f"{vm}-network",
    address_spaces=["10.0.0.0/16"],
    location=resource_group.location,
    resource_group_name=resource_group.name,
    tags=tags
)

# Create Subnet
subnet = azure.network.Subnet("subnet_vm",
    name=vm,
    resource_group_name=resource_group.name,
    virtual_network_name=virtual_network.name,
    address_prefixes=[vm_subnet_address]
)

# Create Public IP
public_ip = azure.network.PublicIp("vm",
    name=f"{vm}-ip",
    location=resource_group.location,
    resource_group_name=resource_group.name,
    allocation_method="Static",
    tags=tags
)

# Create Network Security Group
network_security_group = azure.network.NetworkSecurityGroup("nsg_vm",
    name=f"nsg-{vm}",
    location=resource_group.location,
    resource_group_name=resource_group.name,
    tags=tags
)

# Create security rules for predefined ports
for priority, rule in ports.items():
    azure.network.NetworkSecurityRule(f"rule_{rule['name']}",
        name=rule["name"],
        priority=priority,
        direction="Inbound",
        access="Allow",
        protocol="Tcp",
        source_port_range="*",
        destination_port_range=rule["port"],
        source_address_prefix=f"{rule['ip']}/32",
        destination_address_prefix="*",
        resource_group_name=resource_group.name,
        network_security_group_name=network_security_group.name
    )

# Create HTTPS self-reference rule (depends on public IP)
def create_https_self_ref_rule(ip_address):
    azure.network.NetworkSecurityRule("rule_httpsSelfReference",
        name="httpsSelfReference",
        priority=201,
        direction="Inbound",
        access="Allow",
        protocol="Tcp",
        source_port_range="*",
        destination_port_range="443",
        source_address_prefix=f"{ip_address}/32",
        destination_address_prefix="*",
        resource_group_name=resource_group.name,
        network_security_group_name=network_security_group.name
    )
    return ip_address

public_ip.ip_address.apply(create_https_self_ref_rule)

# Associate Network Security Group with Subnet
subnet_nsg_association = azure.network.SubnetNetworkSecurityGroupAssociation("nsg_vm",
    subnet_id=subnet.id,
    network_security_group_id=network_security_group.id
)

# Create Network Interface
network_interface = azure.network.NetworkInterface("nic_vm",
    name=f"{vm}-nic",
    location=resource_group.location,
    resource_group_name=resource_group.name,
    ip_configurations=[azure.network.NetworkInterfaceIpConfigurationArgs(
        name=vm,
        subnet_id=subnet.id,
        private_ip_address_allocation="Dynamic",
        public_ip_address_id=public_ip.id
    )],
    tags=tags
)

# Create Virtual Machine
virtual_machine = azure.compute.VirtualMachine("vm",
    name=vm,
    location=resource_group.location,
    resource_group_name=resource_group.name,
    network_interface_ids=[network_interface.id],
    vm_size=vm_size,
    delete_os_disk_on_termination=True,
    delete_data_disks_on_termination=True,
    opts=pulumi.ResourceOptions(depends_on=[network_interface]),
    storage_image_reference=azure.compute.VirtualMachineStorageImageReferenceArgs(
        publisher="RedHat",
        offer="RHEL",
        sku="10-lvm-gen2",
        version="latest"
    ),
    storage_os_disk=azure.compute.VirtualMachineStorageOsDiskArgs(
        name=f"osdisk-{vm}",
        caching="ReadWrite",
        create_option="FromImage",
        managed_disk_type="StandardSSD_LRS",
        disk_size_gb=vm_disk_size
    ),
    os_profile=azure.compute.VirtualMachineOsProfileArgs(
        computer_name=vm,
        admin_username=username
    ),
    os_profile_linux_config=azure.compute.VirtualMachineOsProfileLinuxConfigArgs(
        disable_password_authentication=True,
        ssh_keys=[azure.compute.VirtualMachineOsProfileLinuxConfigSshKeyArgs(
            key_data=open("./.ssh/id_rsa.pub").read(),
            path=f"/home/{username}/.ssh/authorized_keys"
        )]
    ),
    tags=tags
)

# Create Ansible inventory file
def create_inventory_content(ip_address):
    return f"""# Ansible Inventory File
# Generated by Pulumi

[crc_servers]
crc-vm ansible_host={ip_address} ansible_user={username} ansible_ssh_private_key_file=./.ssh/id_rsa

[crc_servers:vars]
ansible_ssh_common_args='-o StrictHostKeyChecking=no'
ansible_python_interpreter=/usr/bin/python3
"""

# Write inventory file using Pulumi's built-in file writing
def write_inventory_file(ip_address):
    content = create_inventory_content(ip_address)
    with open("inventory", "w") as f:
        f.write(content)
    return content

inventory_content = public_ip.ip_address.apply(write_inventory_file)

# Outputs
pulumi.export("ssh_login", public_ip.ip_address.apply(lambda ip: f"ssh -i ./.ssh/id_rsa {username}@{ip}"))