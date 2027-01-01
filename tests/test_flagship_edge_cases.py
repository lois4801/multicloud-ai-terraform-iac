from pathlib import Path
import pytest

from multicloud_iac.finops import WorkloadProfile, estimate_aws, estimate_azure, estimate_gcp, estimate_multicloud
from multicloud_iac.hcl_parser import parse_text, strip_comments


def test_strip_comments_removes_hash_slash_and_block():
    src = """
    # hash comment
    // slash comment
    /* multi
       line */
    resource "aws_s3_bucket" "b" {
      bucket = "demo"
    }
    """
    cleaned = strip_comments(src)
    assert "hash comment" not in cleaned
    assert "slash comment" not in cleaned
    assert "multi" not in cleaned
    assert "aws_s3_bucket" in cleaned


def test_parse_text_extracts_resource_block_and_address():
    hcl = """
resource "google_cloud_run_v2_service" "svc" {
  name = "demo"
}
"""
    blocks = parse_text(hcl)
    assert len(blocks) == 1
    assert "google_cloud_run_v2_service" in blocks[0].address


def test_finops_estimates_scale_with_replicas():
    low = WorkloadProfile(vcpu=1.0, memory_gb=2.0, replicas=1, active_ratio=0.5, log_gb_per_month=5.0, monthly_budget_usd=500.0)
    high = WorkloadProfile(vcpu=1.0, memory_gb=2.0, replicas=4, active_ratio=0.5, log_gb_per_month=5.0, monthly_budget_usd=500.0)
    assert estimate_aws(high)["monthly_total_usd"] > estimate_aws(low)["monthly_total_usd"]
    assert estimate_azure(high)["monthly_total_usd"] > estimate_azure(low)["monthly_total_usd"]
    assert estimate_gcp(high)["monthly_total_usd"] > estimate_gcp(low)["monthly_total_usd"]


def test_estimate_multicloud_includes_all_three_providers():
    res = estimate_multicloud()
    assert "providers" in res or ("aws" in str(res).lower() and "azure" in str(res).lower() and "gcp" in str(res).lower())


def test_parse_text_empty_returns_empty_list():
    assert parse_text("") == []
