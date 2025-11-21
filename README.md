# CRC Azure Infrastructure

This repository provides infrastructure-as-code deployments for OpenShift Local (CRC) on Azure using both Pulumi and Terraform.

## Deployment Options

### Pulumi
See [pulumi/README.md](pulumi/README.md) for Pulumi-based deployment instructions.

### Terraform
See [terraform/README.md](terraform/README.md) for Terraform-based deployment instructions.

Both options provision the same Azure infrastructure: a Red Hat Enterprise Linux VM configured for CRC installation.

## Prerequisites

- Azure subscription
- Azure CLI authenticated
- SSH key pair

## Quick Start

Choose your preferred IaC tool and follow the respective README.