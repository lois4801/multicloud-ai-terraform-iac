from pathlib import Path

from multicloud_iac.hcl_parser import find_tf_files, parse_file, parse_text, strip_comments

ROOT = Path(__file__).resolve().parents[1]


def test_parser_reads_module_variable_contracts():
    for module in ("aws-ecs-vpc", "azure-uae-container-apps", "gcp-cloud-run"):
        variables = {b.labels[0] for b in parse_file(ROOT / "modules" / module / "variables.tf") if b.kind == "variable"}
        assert {"name_prefix", "environment", "monthly_budget_usd"} <= variables, module
        versions = [b for b in parse_file(ROOT / "modules" / module / "versions.tf") if b.kind == "terraform"]
        assert versions and "required_providers" in versions[0].body


def test_parser_ignores_comments_and_counts_files():
    assert "secret" not in strip_comments('name = "ok" # secret = "abc"')
    blocks = parse_text('resource "aws_vpc" "x" {\n  cidr_block = "10.0.0.0/16"\n}\n')
    assert blocks[0].attributes["cidr_block"] == '"10.0.0.0/16"'
    assert len(find_tf_files(ROOT)) >= 6


def test_budget_variables_enforce_cost_ceiling():
    for module in ("aws-ecs-vpc", "azure-uae-container-apps", "gcp-cloud-run"):
        budget = [b for b in parse_file(ROOT / "modules" / module / "variables.tf") if b.labels == ("monthly_budget_usd",)]
        assert budget and "validation" in budget[0].body and "<=" in budget[0].body
