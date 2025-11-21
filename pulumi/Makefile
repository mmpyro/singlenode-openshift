# Makefile for Pulumi Azure CRC Infrastructure

.PHONY: help install setup create destroy force-destroy preview status config clean

# Default target
help:
	@echo "Available targets:"
	@echo "  install  - Install Python dependencies"
	@echo "  setup    - Initialize Pulumi stack"
	@echo "  create   - Create infrastructure (pulumi up)"
	@echo "  destroy  - Delete infrastructure (pulumi destroy)"
	@echo "  force-destroy - Force delete with refresh (for stuck resources)"
	@echo "  preview  - Preview changes (pulumi preview)"
	@echo "  status   - Show stack status"
	@echo "  config   - Show stack configuration"
	@echo "  clean    - Clean up local files"
	@echo "  all      - Install dependencies, setup stack, and create infrastructure"
	@echo "  ansible-ping - Test connectivity to deployed VM"
	@echo "  ansible-install - Run CRC installation playbook"

# Install Python dependencies
install:
	@echo "Installing Python dependencies..."
	pip install -r requirements.txt

# Setup Pulumi stack
setup:
	@echo "Setting up Pulumi stack..."
	@if ! pulumi stack ls | grep -q "dev"; then \
		echo "Creating new stack 'dev'..."; \
		pulumi stack init dev; \
	else \
		echo "Stack 'dev' already exists, selecting it..."; \
		pulumi stack select dev; \
	fi
	@echo "Stack setup complete."

# Create infrastructure
create:
	@echo "Creating infrastructure..."
	pulumi up --yes

# Delete infrastructure
destroy:
	@echo "Destroying infrastructure..."
	pulumi destroy --yes

# Force destroy with refresh (useful when resources are stuck)
force-destroy:
	@echo "Force destroying infrastructure with refresh..."
	pulumi refresh --yes || true
	pulumi destroy --yes --refresh

# Preview changes
preview:
	@echo "Previewing changes..."
	pulumi preview

# Show stack status
status:
	@echo "Stack status:"
	pulumi stack --show-name
	@echo ""
	@echo "Stack outputs:"
	pulumi stack output --show-secrets || echo "No outputs available"

# Show configuration
config:
	@echo "Stack configuration:"
	pulumi config

# Clean up local files
clean:
	@echo "Cleaning up..."
	rm -rf __pycache__/
	rm -rf .pulumi/
	rm -f inventory

# Complete setup and deployment
all: install setup create
	@echo "Complete setup finished!"
	@echo ""
	@echo "To connect to the VM, use:"
	@pulumi stack output ssh_login || echo "SSH command not available yet"

.PHONY: ansible-ping
ansible-ping:
	ansible -i inventory all -m ping

.PHONY: ansible-install
ansible-install:
	ansible-playbook -i inventory crc-install.yml
