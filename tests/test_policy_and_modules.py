from pathlib import Path
import shutil


from multicloud_iac.hcl_parser import find_tf_files, parse_file
from multicloud_iac.policy import check_module_policies, evaluate_policies, scan_hardcoded_secrets

ROOT = Path(__file__).resolve().parents[1]


def copy_repo(tmp_path: Path) -> Path:
    dest = tmp_path / "repo"
    shutil.copytree(ROOT / "modules", dest / "modules")
    shutil.copytree(ROOT / "environments", dest / "environments")
    return dest


def inventory(root):
    files = find_tf_files(root)
    resources = sum(b.kind == "resource" for f in files for b in parse_file(f))
    modules = sum(b.kind == "module" for f in files for b in parse_file(f))
    return {"terraform_files": len(files), "resources": resources, "module_calls": modules}


def test_inventory_counts_module_calls():
    inv = inventory(ROOT)
    assert inv["module_calls"] == 3
    assert inv["resources"] >= 30


def test_repository_passes_all_policies():
    result = evaluate_policies(ROOT)
    failures = [f for f in result["findings"] if not f["passed"]]
    assert result["passed"], failures


def test_no_hardcoded_secrets_in_repository():
    assert all(f.passed for f in scan_hardcoded_secrets(ROOT))


def test_detects_hardcoded_aws_key(tmp_path):
    repo = copy_repo(tmp_path)
    leak = "AKIA" + "ABCDEFGHIJKLMNOP"
    (repo / "modules/aws-ecs-vpc/leak.tf").write_text(f'variable "x" {{ default = "{leak}" }}\n')
    findings = scan_hardcoded_secrets(repo)
    assert any(not f.passed and "aws-access-key-id" in f.message for f in findings)


def test_detects_literal_password(tmp_path):
    repo = copy_repo(tmp_path)
    (repo / "modules/gcp-cloud-run/leak.tfvars").write_text('db_password = "hunter2-not-real"\n'.replace("db_password", "password"))
    assert any(not f.passed for f in scan_hardcoded_secrets(repo))


def test_detects_public_ip_assignment(tmp_path):
    repo = copy_repo(tmp_path)
    svc = repo / "modules/aws-ecs-vpc/main.tf"
    svc.write_text(svc.read_text().replace("assign_public_ip = false", "assign_public_ip = true"))
    failed = [f for f in check_module_policies(repo) if not f.passed]
    assert any(f.rule == "private-networking" and "aws" in f.file for f in failed)


def test_detects_missing_budget(tmp_path):
    repo = copy_repo(tmp_path)
    gcp = repo / "modules/gcp-cloud-run/main.tf"
    gcp.write_text(gcp.read_text().replace('resource "google_billing_budget"', 'resource "google_billing_budget_removed"'))
    failed = [f for f in check_module_policies(repo) if not f.passed]
    assert any(f.rule == "budget-alert" and "gcp" in f.file for f in failed)


def test_detects_public_azure_key_vault(tmp_path):
    repo = copy_repo(tmp_path)
    az = repo / "modules/azure-uae-container-apps/main.tf"
    az.write_text(az.read_text().replace("public_network_access_enabled = false", "public_network_access_enabled = true"))
    failed = [f for f in check_module_policies(repo) if not f.passed]
    assert any(f.rule == "managed-secrets-and-encryption" and "azure" in f.file for f in failed)




def test_parser_finds_resources_in_each_module():
    from multicloud_iac.hcl_parser import parse_file
    aws = parse_file(ROOT / "modules/aws-ecs-vpc/main.tf")
    types = {b.labels[0] for b in aws if b.kind == "resource"}
    assert {"aws_ecs_service", "aws_secretsmanager_secret", "aws_budgets_budget", "aws_cloudwatch_metric_alarm"} <= types
    azure = {b.labels[0] for b in parse_file(ROOT / "modules/azure-uae-container-apps/main.tf") if b.kind == "resource"}
    assert {"azurerm_container_app", "azurerm_key_vault", "azurerm_private_endpoint"} <= azure
    gcp = {b.labels[0] for b in parse_file(ROOT / "modules/gcp-cloud-run/main.tf") if b.kind == "resource"}
    assert {"google_cloud_run_v2_service", "google_secret_manager_secret", "google_vpc_access_connector"} <= gcp
