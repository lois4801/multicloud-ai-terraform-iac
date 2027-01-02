<div align="center">

<img src="assets/hero-banner.svg" alt="multicloud-ai-terraform-iac — Twilight Slate & Glacier Sky" width="1000">

<br/>

[![CI](https://github.com/lois4801/multicloud-ai-terraform-iac/actions/workflows/ci.yml/badge.svg?style=flat-square)](https://github.com/lois4801/multicloud-ai-terraform-iac/actions/workflows/ci.yml)
![Python](https://img.shields.io/badge/python-3.10%2B-0D1626?style=flat-square&labelColor=38BDF8)
![Dependencies](https://img.shields.io/badge/dependencies-0%20runtime-1E293B?style=flat-square)
![Tests](https://img.shields.io/badge/tests-24%20passing-10B981?style=flat-square)
![License](https://img.shields.io/badge/license-MIT-334155?style=flat-square)

<p><strong>Multi-Cloud AI Terraform IaC & FinOps</strong> — Portable AWS, Azure, and GCP Terraform modules paired with an HCL static parser, policy-as-code security scanner, and 3-cloud FinOps cost estimator.</p>

</div>

---

## 1. Architecture & Workflow Visuals

### Visual 1: Multicloud Terraform Flow

<div align="center">
  <img src="assets/multicloud-terraform-flow.gif" alt="multicloud-ai-terraform-iac — Multicloud Terraform Flow" width="940">
</div>

**What this visual shows and why it matters:** Visualizes Terraform modules for AWS, Azure, and GCP passing through HCL Static Parsing, Policy-as-Code Security & Secret Scanning, and 3-Cloud FinOps Cost Modeling before apply.

---

## 2. Why This Matters

Cloud AI deployments spiral out of budget or fail security reviews when Terraform modules lack hard cost ceilings, secret scanning, and cross-cloud cost visibility. This repository pairs clean AWS/Azure/GCP Terraform modules with an automated Python HCL parser, security policy engine, and multi-cloud FinOps estimator.

---

## 3. Module & Capability Matrix

| Module | Core Primitives | Guarantees & Failure Modes Handled |
| --- | --- | --- |
| `hcl_parser.py` | parse_text, parse_file, strip_comments | Zero-dependency HCL block parser for static module auditing |
| `policy.py` | scan_hardcoded_secrets, check_module_policies, evaluate_policies | Flags hardcoded credentials, missing tags/encryption, and budget violations |
| `finops.py` | WorkloadProfile, estimate_aws, estimate_azure, estimate_gcp, estimate_multicloud | Side-by-side monthly compute, memory, and logging cost projections |
| `cli.py` | multicloud-iac CLI | Runs inventory, policy checks, and 3-cloud FinOps comparison reports |

---

## 4. Quickstart & Runnable Walkthrough

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
pytest -q
multicloud-iac --help
```

---

## 5. Verification & Quality Summary

| Check | Status | Details |
| --- | --- | --- |
| Automated Test Suite | Passing (`24` tests) | Covers core paths, boundary conditions, failure/recovery, adversarial inputs, and CLI smoke tests |
| Visual Identity | Bespoke Luxury Theme | `Twilight Slate & Glacier Sky` animated SVG hero (`assets/hero-banner.svg`) + animated workflow visual(s) |
| Runtime Footprint | `0 runtime` | Deterministic, local-first execution with reproducible seeds |
| Security & IP Hygiene | Verified (`0` leaks) | Zero secrets, zero private URLs, zero external credentials — see [`SECURITY.md`](SECURITY.md) |

---

## 6. Security & Scope Boundary

This repository is strictly a **standalone, synthetic open-source reference kit** designed for reproducible engineering verification, architecture evaluation, and CI testing. It contains **no production credentials, no private endpoints, and no proprietary application internals**. See [`SECURITY.md`](SECURITY.md) for responsible disclosure guidelines and [`LICENSE`](LICENSE) for MIT licensing terms.
---

## Multi-Language Proof Suite

This repository is part of a **37-repository polyglot open-source engineering suite** spanning 7 production languages and infrastructure stacks. Explore the full [AI Engineering Proof Hub](https://github.com/lois4801/ai-engineering-proof-hub) or jump directly to native flagship repositories:

| Language / Stack | Flagship Repository | Focus Area |
| :--- | :--- | :--- |
| **Python** | [ai-systems-engineering-capstone-kit](https://github.com/lois4801/ai-systems-engineering-capstone-kit) | Unified 6-role AI, ML, Gen AI, Agentic, SWE & FDE primitives |
| **TypeScript** | [ts-agentic-streaming-sdk-kit](https://github.com/lois4801/ts-agentic-streaming-sdk-kit) | SSE/NDJSON streaming, incremental PII redaction & HITL tool sandbox |
| **Go** | [go-ai-gateway-rate-limiter](https://github.com/lois4801/go-ai-gateway-rate-limiter) | Race-free sharded rate limiter, failover router & idempotency middleware |
| **Java 21** | [java-enterprise-ai-workflow-engine](https://github.com/lois4801/java-enterprise-ai-workflow-engine) | Immutable DAG Saga orchestrator, tenant RBAC & SHA-256 audit ledger |
| **C# / .NET 8** | [dotnet-ai-adapter-kit](https://github.com/lois4801/dotnet-ai-adapter-kit) | Enterprise .NET AI provider adapter, circuit breaker & escalation hooks |
| **SQL / dbt** | [sql-dbt-data-quality-kit](https://github.com/lois4801/sql-dbt-data-quality-kit) | ELT runner, data quality gates & dbt staging/mart schema tests |
| **Terraform HCL** | [multicloud-ai-terraform-iac](https://github.com/lois4801/multicloud-ai-terraform-iac) | Multi-cloud AI infrastructure, budget guardrails & policy-as-code |
