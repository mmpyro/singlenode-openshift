SHELL := /bin/bash

# Default target
help:
	@echo "Terraform Azure CRC Infrastructure"
	@echo "Available targets:"
	@echo "  help         - Show this help message"
	@echo "  apply        - Deploy infrastructure with auto-approve"
	@echo "  destroy      - Destroy infrastructure and clean up state files"
	@echo "  clean        - Remove Terraform state files"
	@echo "  ansible-ping - Test connectivity to deployed VM"
	@echo "  ansible-install - Run CRC installation playbook"
	@echo ""
	@echo "Usage:"
	@echo "  make apply          # Deploy infrastructure"
	@echo "  make ansible-ping   # Test VM connectivity after deployment"
	@echo "  make ansible-install # Install CRC on the VM"
	@echo "  make destroy        # Clean up everything"

.PHONY: help clean apply destroy ansible-ping ansible-install

clean:
	rm -v terraform.tfstate terraform.tfstate.*

apply:
	terraform apply --auto-approve

destroy:
	terraform destroy --auto-approve
	make clean

ansible-ping:
	ansible -i inventory all -m ping

ansible-install:
	ansible-playbook -i inventory crc-install.yml
