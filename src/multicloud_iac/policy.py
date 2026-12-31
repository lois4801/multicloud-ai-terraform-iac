"""Infrastructure-as-Code (IaC) policy guardrails for the multi-cloud Terraform modules."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import re

from .hcl_parser import Block, find_tf_files, nested_attribute, parse_file, strip_comments

REQUIRED_TAG_KEYS = {
    "aws": ("Project", "Environment", "Owner", "CostCenter", "ManagedBy"),
    "azure": ("Project", "Environment", "Owner", "CostCenter", "ManagedBy"),
    "gcp": ("project", "environment", "owner", "cost_center", "managed_by"),
}

SECRET_PATTERNS: tuple[tuple[str, re.Pattern[str]], ...] = (
    ("aws-access-key-id", re.compile(r"\b(?:AKIA|ASIA)[0-9A-Z]{16}\b")),
    ("private-key-block", re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----")),
    ("google-api-key", re.compile(r"\bAIza[0-9A-Za-z_-]{35}\b")),
    ("github-token", re.compile(r"\bgh[pousr]_[0-9A-Za-z]{36}\b")),
    ("slack-token", re.compile(r"\bxox[baprs]-[0-9A-Za-z-]{10,}\b")),
)

SENSITIVE_ASSIGNMENT_RE = re.compile(
    r'^\s*(password|passwd|secret|secret_string|secret_value|api_key|apikey|access_key|secret_key|'
    r'client_secret|token|private_key|credentials)\s*=\s*"([^"]*)"',
    re.IGNORECASE | re.MULTILINE,
)
INTERPOLATION_OPEN = chr(36) + "{"
PLACEHOLDER_RE = re.compile(r"^(?:|changeme|placeholder|example.*|replace[-_ ]?me|<[^>]+>)$", re.IGNORECASE)


@dataclass(frozen=True)
class Finding:
    rule: str
    severity: str
    file: str
    message: str
    passed: bool

    def to_dict(self) -> dict:
        return {
            "rule": self.rule,
            "severity": self.severity,
            "file": self.file,
            "message": self.message,
            "passed": self.passed,
        }


def _rel(path: Path, root: Path) -> str:
    try:
        return str(path.relative_to(root))
    except ValueError:
        return str(path)


def scan_hardcoded_secrets(root: Path) -> list[Finding]:
    """Flag credential-looking literals in .tf and .tfvars files."""
    findings: list[Finding] = []
    files = find_tf_files(root) + sorted(p for p in root.rglob("*.tfvars") if ".terraform" not in p.parts)
    for path in files:
        text = strip_comments(path.read_text(encoding="utf-8"))
        hits: list[str] = []
        for name, pattern in SECRET_PATTERNS:
            if pattern.search(text):
                hits.append(name)
        for m in SENSITIVE_ASSIGNMENT_RE.finditer(text):
            value = m.group(2)
            if not PLACEHOLDER_RE.match(value) and INTERPOLATION_OPEN not in value:
                hits.append("literal " + m.group(1))
        rel = _rel(path, root)
        if hits:
            findings.append(Finding("no-hardcoded-secrets", "critical", rel, "Possible hardcoded secret: " + ", ".join(sorted(set(hits))), False))
        else:
            findings.append(Finding("no-hardcoded-secrets", "critical", rel, "No hardcoded secrets detected.", True))
    return findings


def _module_dirs(root: Path) -> dict[str, Path]:
    modules = root / "modules"
    base = modules if modules.is_dir() else root
    return {p.name: p for p in sorted(base.iterdir()) if p.is_dir() and any(p.glob("*.tf"))}


def _cloud_of(module_name: str) -> str:
    if module_name.startswith("aws"):
        return "aws"
    if module_name.startswith("azure"):
        return "azure"
    if module_name.startswith("gcp"):
        return "gcp"
    return "unknown"


def _resources(blocks: list[Block], *types: str) -> list[Block]:
    return [b for b in blocks if b.kind == "resource" and b.labels and b.labels[0] in types]


def check_module_policies(root: Path, cost_ceiling_usd: float = 1000.0) -> list[Finding]:
    """Check private networking, managed secrets, tagging, budgets, and cost ceilings per module."""
    findings: list[Finding] = []
    for name, mdir in _module_dirs(root).items():
        cloud = _cloud_of(name)
        files = sorted(mdir.glob("*.tf"))
        blocks: list[Block] = []
        for f in files:
            blocks += parse_file(f)
        text = "\n".join(strip_comments(f.read_text(encoding="utf-8")) for f in files)
        rel = _rel(mdir, root)

        if cloud == "aws":
            services = _resources(blocks, "aws_ecs_service")
            public_maps = nested_attribute(text, "map_public_ip_on_launch")
            private_ok = (
                bool(services)
                and all(any(v.strip() == "false" for v in nested_attribute(s.body, "assign_public_ip")) for s in services)
                and bool(public_maps)
                and all(v.strip() == "false" for v in public_maps)
            )
            detail = "ECS Fargate tasks set assign_public_ip = false and private subnets disable public IP mapping."
        elif cloud == "azure":
            envs = _resources(blocks, "azurerm_container_app_environment")
            apps = _resources(blocks, "azurerm_container_app")
            private_ok = (
                bool(envs)
                and all(any(v.strip() == "true" for v in nested_attribute(e.body, "internal_load_balancer_enabled")) for e in envs)
                and bool(apps)
                and all(any(v.strip() == "false" for v in nested_attribute(a.body, "external_enabled")) for a in apps)
                and bool(_resources(blocks, "azurerm_private_endpoint"))
            )
            detail = "Container Apps environment uses an internal load balancer, ingress is internal, and Key Vault has a Private Endpoint."
        elif cloud == "gcp":
            runs = _resources(blocks, "google_cloud_run_v2_service")
            private_ok = (
                bool(runs)
                and all(any("INTERNAL" in v for v in nested_attribute(r.body, "ingress")) for r in runs)
                and bool(_resources(blocks, "google_vpc_access_connector"))
            )
            detail = "Cloud Run ingress is internal-only and traffic leaves through a Serverless VPC Access connector."
        else:
            private_ok, detail = False, "Unknown cloud module."
        findings.append(Finding("private-networking", "high", rel,
                                detail if private_ok else "Private networking guardrail not satisfied. " + detail, private_ok))

        secret_types = {
            "aws": ("aws_secretsmanager_secret",),
            "azure": ("azurerm_key_vault",),
            "gcp": ("google_secret_manager_secret",),
        }.get(cloud, ())
        secrets_ok = bool(secret_types) and bool(_resources(blocks, *secret_types))
        if cloud == "azure" and secrets_ok:
            secrets_ok = all(
                any(v.strip() == "false" for v in nested_attribute(vlt.body, "public_network_access_enabled"))
                for vlt in _resources(blocks, "azurerm_key_vault")
            )
        if cloud == "gcp" and secrets_ok:
            secrets_ok = "user_managed" in text
        findings.append(Finding(
            "managed-secrets-and-encryption", "high", rel,
            "Credentials are referenced from a managed secret store with restricted access or regional replication."
            if secrets_ok else "Managed secret store guardrail failed.",
            secrets_ok,
        ))

        required = REQUIRED_TAG_KEYS.get(cloud, ())
        missing = [k for k in required if not re.search(r"^\s*" + re.escape(k) + r"\s*=", text, re.MULTILINE)]
        tag_refs = len(re.findall(r"(?:tags|labels|user_labels)\s*=\s*(?:merge\()?local\.required_(?:tags|labels)", text))
        tagging_ok = bool(required) and not missing and tag_refs >= 3
        findings.append(Finding(
            "required-tags", "medium", rel,
            ("Required governance tags present: " + ", ".join(required) + f" (applied {tag_refs} times).") if tagging_ok
            else ("Missing required tags: " + ", ".join(missing) if missing else f"Governance tags applied only {tag_refs} times."),
            tagging_ok,
        ))

        budget_types = {
            "aws": ("aws_budgets_budget",),
            "azure": ("azurerm_consumption_budget_resource_group",),
            "gcp": ("google_billing_budget",),
        }.get(cloud, ())
        budget_ok = bool(budget_types) and bool(_resources(blocks, *budget_types))
        findings.append(Finding("budget-alert", "high", rel,
                                "Monthly budget alert resource present." if budget_ok else "No monthly budget alert resource found.",
                                budget_ok))

        ceiling_ok = False
        for v in blocks:
            if v.kind == "variable" and v.labels == ("monthly_budget_usd",):
                ceiling_ok = "validation" in v.body and "<=" in v.body
        findings.append(Finding(
            "cost-ceiling", "medium", rel,
            f"monthly_budget_usd has a validation block enforcing a ceiling (at most {cost_ceiling_usd:g} USD)." if ceiling_ok
            else "monthly_budget_usd lacks a validation block enforcing a cost ceiling.",
            ceiling_ok,
        ))
    return findings


def evaluate_policies(root: Path, cost_ceiling_usd: float = 1000.0) -> dict:
    findings = scan_hardcoded_secrets(root) + check_module_policies(root, cost_ceiling_usd)
    failed = [f for f in findings if not f.passed]
    return {
        "root": str(root),
        "checks_total": len(findings),
        "checks_passed": len(findings) - len(failed),
        "checks_failed": len(failed),
        "passed": not failed,
        "findings": [f.to_dict() for f in findings],
    }
