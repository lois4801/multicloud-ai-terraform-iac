import json
from pathlib import Path
import shutil

import pytest

from multicloud_iac.cli import main
from multicloud_iac.finops import WorkloadProfile, estimate_multicloud

ROOT = Path(__file__).resolve().parents[1]


def copy_repo(tmp_path: Path) -> Path:
    dest = tmp_path / "repo"
    shutil.copytree(ROOT / "modules", dest / "modules")
    shutil.copytree(ROOT / "environments", dest / "environments")
    return dest


def test_cost_estimate_covers_three_clouds():
    est = estimate_multicloud()
    assert set(est["clouds"]) == {"aws", "azure_uae_north", "gcp"}
    for c in est["clouds"].values():
        assert c["monthly_total_usd"] > 0
    assert est["combined_monthly_total_usd"] == pytest.approx(sum(c["monthly_total_usd"] for c in est["clouds"].values()), abs=0.02)


def test_cost_scales_with_replicas_and_budget_flag():
    small = estimate_multicloud(WorkloadProfile(replicas=1))
    large = estimate_multicloud(WorkloadProfile(replicas=4))
    assert large["clouds"]["aws"]["components_usd"]["compute"] > small["clouds"]["aws"]["components_usd"]["compute"]
    tight = estimate_multicloud(WorkloadProfile(replicas=20, monthly_budget_usd=10))
    assert tight["clouds"]["aws"]["within_budget"] is False


def test_workload_profile_validation():
    with pytest.raises(ValueError):
        WorkloadProfile(active_ratio=1.5)
    with pytest.raises(ValueError):
        WorkloadProfile(replicas=-1)


def test_cli_json_exit_zero(capsys):
    assert main(["--root", str(ROOT), "--json"]) == 0
    data = json.loads(capsys.readouterr().out)
    assert data["policy"]["passed"] is True


def test_cli_writes_reports(tmp_path, capsys):
    assert main(["--root", str(ROOT), "--out", str(tmp_path)]) == 0
    assert (tmp_path / "iac_policy_finops_report.json").exists()
    md = (tmp_path / "iac_policy_finops_report.md").read_text()
    assert "Estimated Monthly Cost" in md and "UAE North" in md


def test_cli_fails_on_policy_violation(tmp_path):
    repo = copy_repo(tmp_path)
    svc = repo / "modules/aws-ecs-vpc/main.tf"
    svc.write_text(svc.read_text().replace("assign_public_ip = false", "assign_public_ip = true"))
    assert main(["--root", str(repo), "--out", str(tmp_path / "out")]) == 2
