<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/hero-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="assets/hero-light.svg">
  <img src="assets/hero-light.svg" alt="multicloud-ai-terraform-iac — multi-cloud Terraform Infrastructure-as-Code and FinOps policy validation" width="1000">
</picture>

<br/>

![Terraform](https://img.shields.io/badge/terraform-%3E%3D1.6-1D4ED8?style=flat-square)
![Python](https://img.shields.io/badge/python-3.10%2B-6D28D9?style=flat-square)
![Clouds](https://img.shields.io/badge/clouds-AWS%20%7C%20Azure%20%7C%20GCP-0EA5E9?style=flat-square)
![License](https://img.shields.io/badge/license-MIT-334155?style=flat-square)

<p>Multi-cloud <strong>Infrastructure-as-Code (IaC)</strong> reference implementation: modular <strong>Terraform</strong> (HashiCorp Configuration Language, HCL) modules for containerized Artificial Intelligence (AI) microservices on <strong>Amazon Web Services (AWS)</strong>, <strong>Microsoft Azure</strong> UAE North, and <strong>Google Cloud Platform (GCP)</strong>, plus a Python policy and <strong>Financial Operations (FinOps)</strong> validator.</p>

</div>

> [!IMPORTANT]
> This repository contains infrastructure code and synthetic planning estimates only. No cloud credentials, account identifiers, or deployed resources are included, and validation does not create any cloud resources.

## What Is This Repository For? (Plain-English Overview)

Teams that run AI services often need the same service on more than one cloud, for example to keep Canadian customer data in Canada and United Arab Emirates (UAE) customer data in the UAE. Doing that by hand leads to drift: one cloud gets private networking, another forgets a budget alert.

**multicloud-ai-terraform-iac** provides one consistent blueprint:

1. **modules/aws-ecs-vpc**: AWS Elastic Container Service (ECS) Fargate tasks in private Virtual Private Cloud (VPC) subnets with no public IP addresses, VPC endpoints, Secrets Manager, CloudWatch alarms, and a monthly AWS Budgets alert. Defaults to ca-central-1 (Canada).
2. **modules/azure-uae-container-apps**: Azure Container Apps on an internal environment in UAE North, Key Vault with public access disabled and a Private Endpoint, Log Analytics, and a resource group cost cap.
3. **modules/gcp-cloud-run**: GCP Cloud Run with internal-only ingress, Secret Manager with regional replication, a Serverless VPC Access connector, a Cloud Monitoring latency alert, and a billing budget alert.
4. **Python IaC Policy and FinOps Validator CLI**: parses every .tf file, verifies zero hardcoded secrets, enforces private networking, managed secrets, tagging, budget alerts, and cost ceilings, and estimates the monthly cost on each cloud.

## Animated Multi-Cloud Flow

<div align="center">
  <img src="assets/multicloud-terraform-flow.gif" alt="Terraform root module composing AWS, Azure UAE North, and GCP modules before policy and FinOps checks" width="850">
</div>

**Plain-English Explanation:** The animation shows how one Terraform blueprint reaches three clouds and then gets checked. Step 01 is the synthetic root module that calls all three cloud modules. Step 02 builds the AWS ECS Fargate service in private Canadian subnets. Step 03 builds the Azure Container Apps service in UAE North with a private Key Vault connection. Step 04 builds the internal GCP Cloud Run service. Step 05 runs the policy validator, which reads every Terraform file and checks secrets, private networking, tags, budgets, and cost ceilings. Step 06 estimates the monthly cost for each cloud and flags any cloud that would exceed its budget. The moving dot shows which step is active.

## Policy Guardrails

| Guardrail | What it checks |
|---|---|
| No hardcoded secrets | Credential-looking literals such as AWS access key IDs, private key blocks, API keys, tokens, and literal password assignments |
| Private networking | No public IP addresses on AWS tasks, internal Azure ingress with a Private Endpoint, internal-only GCP ingress with a VPC connector |
| Managed secrets and encryption | Credentials come from Secrets Manager, Key Vault, or Secret Manager rather than code |
| Required tags | Project, Environment, Owner, CostCenter, and ManagedBy (lowercase labels on GCP) |
| Budget alert | A monthly budget resource exists on each cloud |
| Cost ceiling | The monthly budget variable has a validation block capping it |

## Quick Start

~~~bash
pip install -e ".[dev]"
pytest -v --tb=short
terraform -chdir=environments/synthetic-demo init -backend=false
terraform -chdir=environments/synthetic-demo validate
python -m multicloud_iac --terraform --out reports
~~~

## Repository Layout

| Path | Purpose |
|---|---|
| modules/aws-ecs-vpc/ | AWS ECS Fargate, private VPC, Secrets Manager, CloudWatch alarms, budget alert |
| modules/azure-uae-container-apps/ | Azure UAE North Container Apps, Key Vault, Private Endpoint, Log Analytics, cost cap |
| modules/gcp-cloud-run/ | GCP Cloud Run, Secret Manager, VPC connector, Cloud Monitoring, budget alert |
| environments/synthetic-demo/ | Root module composing all three cloud modules for validation |
| src/multicloud_iac/hcl_parser.py | Standard-library Terraform HCL block parser |
| src/multicloud_iac/policy.py | Policy guardrails |
| src/multicloud_iac/finops.py | Multi-cloud monthly cost estimator |
| src/multicloud_iac/cli.py | Command-line interface and JSON / Markdown reports |
| tests/ | Parser, policy, FinOps, and command-line tests |

## Design Decisions, Tradeoffs & Known Limitations

- **Secret containers, not secret values:** Terraform creates the secret stores, and secret values are written out-of-band so they never enter code or state through this repository.
- **Private by default:** every module avoids public IP addresses and public ingress; exposing a service requires a deliberate change that the policy check would flag.
- **Illustrative prices:** cost estimates use planning rates, not provider quotes. Always confirm with each provider's pricing calculator.
- **Validation without deployment:** Continuous Integration (CI) runs terraform fmt and terraform validate, which check syntax and provider schemas without creating resources.

## Scoped Pull Request History

| PR | Branch | Scope |
|---|---|---|
| #1 | feat/core-schemas | Terraform module contracts, variables, versions, and the HCL parser with tests |
| #2 | feat/core-engine | AWS, Azure UAE North, and GCP modules, root module, and policy guardrails |
| #3 | feat/cli-and-reporting | Validator command-line interface, FinOps estimates, JSON and Markdown reports |
| #4 | docs/animated-readme-and-architecture | Dark/Light animated SVG hero banners, studio-grade animated GIF, and this README |
