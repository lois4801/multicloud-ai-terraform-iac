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
## Multi-Language Implementations

Alongside the primary Python package in `src/`, this repository includes native, zero-dependency ports of its core domain engine under `implementations/`:

| Language | Folder | Local Verification Command |
| :--- | :--- | :--- |
| **TypeScript** | `implementations/typescript/` | `node --test implementations/typescript/index.test.ts` |
| **Go** | `implementations/go/` | `cd implementations/go && go test ./...` |
| **Java 21** | `implementations/java/` | `javac implementations/java/*.java && java -cp implementations/java CoreEngineTest` |
| **C11** | `implementations/c/` | `gcc -std=c11 -Wall -Wextra -Werror implementations/c/test_core.c -o /tmp/test_core && /tmp/test_core` |
| **C# / .NET 8** | `implementations/csharp/` | `dotnet test implementations/csharp/CoreEngine.csproj` |
| **SQLite SQL** | `implementations/sql/` | `sqlite3 :memory: < implementations/sql/schema.sql` |
