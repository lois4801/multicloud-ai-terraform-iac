"""Multi-cloud monthly cost estimator for containerized Artificial Intelligence (AI) microservices.

Unit prices are illustrative planning rates in United States dollars (USD) for a 730-hour month.
They are not quotes; always confirm against the cloud provider's current pricing calculator.
"""

from __future__ import annotations

from dataclasses import dataclass

HOURS_PER_MONTH = 730

PRICES = {
    "aws": {
        "vcpu_hour": 0.04048,
        "gb_hour": 0.004445,
        "interface_endpoint_hour": 0.01,
        "interface_endpoints": 4,
        "endpoint_azs": 2,
        "log_gb_ingest": 0.50,
        "secret_month": 0.40,
    },
    "azure": {
        "vcpu_second": 0.000024,
        "gib_second": 0.000003,
        "private_endpoint_hour": 0.01,
        "log_gb_ingest": 2.76,
        "key_vault_per_10k_ops": 0.03,
    },
    "gcp": {
        "vcpu_second": 0.000024,
        "gib_second": 0.0000025,
        "vpc_connector_hour": 0.10,
        "connector_instances": 2,
        "log_gb_ingest": 0.50,
        "secret_version_month": 0.06,
    },
}


@dataclass(frozen=True)
class WorkloadProfile:
    """Expected steady-state usage for one microservice."""

    vcpu: float = 0.5
    memory_gb: float = 1.0
    replicas: float = 2.0
    active_ratio: float = 1.0
    log_gb_per_month: float = 5.0
    monthly_budget_usd: float = 150.0

    def __post_init__(self) -> None:
        for name in ("vcpu", "memory_gb", "replicas", "log_gb_per_month", "monthly_budget_usd"):
            if getattr(self, name) < 0:
                raise ValueError(f"{name} must be non-negative")
        if not 0.0 <= self.active_ratio <= 1.0:
            raise ValueError("active_ratio must be between 0 and 1")


def _breakdown(label: str, parts: dict[str, float], budget: float) -> dict:
    total = round(sum(parts.values()), 2)
    return {
        "platform": label,
        "components_usd": {k: round(v, 2) for k, v in parts.items()},
        "monthly_total_usd": total,
        "monthly_budget_usd": budget,
        "within_budget": total <= budget,
        "budget_utilization": round(total / budget, 4) if budget else None,
    }


def estimate_aws(p: WorkloadProfile) -> dict:
    r = PRICES["aws"]
    hours = HOURS_PER_MONTH * p.replicas
    compute = p.vcpu * hours * r["vcpu_hour"] + p.memory_gb * hours * r["gb_hour"]
    endpoints = r["interface_endpoint_hour"] * r["interface_endpoints"] * r["endpoint_azs"] * HOURS_PER_MONTH
    logs = p.log_gb_per_month * r["log_gb_ingest"]
    return _breakdown("Amazon Web Services (AWS) ECS Fargate, ca-central-1", {
        "compute": compute, "private_endpoints": endpoints, "logs": logs, "secrets": r["secret_month"],
    }, p.monthly_budget_usd)


def estimate_azure(p: WorkloadProfile) -> dict:
    r = PRICES["azure"]
    seconds = HOURS_PER_MONTH * 3600 * p.replicas * p.active_ratio
    compute = p.vcpu * seconds * r["vcpu_second"] + p.memory_gb * seconds * r["gib_second"]
    endpoints = r["private_endpoint_hour"] * HOURS_PER_MONTH
    logs = p.log_gb_per_month * r["log_gb_ingest"]
    return _breakdown("Microsoft Azure Container Apps, UAE North", {
        "compute": compute, "private_endpoints": endpoints, "logs": logs, "secrets": r["key_vault_per_10k_ops"],
    }, p.monthly_budget_usd)


def estimate_gcp(p: WorkloadProfile) -> dict:
    r = PRICES["gcp"]
    seconds = HOURS_PER_MONTH * 3600 * p.replicas * p.active_ratio
    compute = p.vcpu * seconds * r["vcpu_second"] + p.memory_gb * seconds * r["gib_second"]
    connector = r["vpc_connector_hour"] * r["connector_instances"] * HOURS_PER_MONTH
    logs = p.log_gb_per_month * r["log_gb_ingest"]
    return _breakdown("Google Cloud Platform (GCP) Cloud Run, Montreal", {
        "compute": compute, "vpc_connector": connector, "logs": logs, "secrets": r["secret_version_month"],
    }, p.monthly_budget_usd)


def estimate_multicloud(profile: WorkloadProfile | None = None) -> dict:
    p = profile or WorkloadProfile()
    clouds = {"aws": estimate_aws(p), "azure_uae_north": estimate_azure(p), "gcp": estimate_gcp(p)}
    cheapest = min(clouds, key=lambda k: clouds[k]["monthly_total_usd"])
    return {
        "assumptions": {
            "hours_per_month": HOURS_PER_MONTH,
            "vcpu": p.vcpu,
            "memory_gb": p.memory_gb,
            "replicas": p.replicas,
            "active_ratio": p.active_ratio,
            "log_gb_per_month": p.log_gb_per_month,
            "pricing_note": "Illustrative planning rates, not provider quotes.",
        },
        "clouds": clouds,
        "lowest_estimated_cost": cheapest,
        "combined_monthly_total_usd": round(sum(c["monthly_total_usd"] for c in clouds.values()), 2),
    }
