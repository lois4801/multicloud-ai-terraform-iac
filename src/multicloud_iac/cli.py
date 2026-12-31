"""Infrastructure-as-Code (IaC) policy and FinOps validator command-line interface."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import shutil
import subprocess
import sys

from .finops import WorkloadProfile, estimate_multicloud
from .hcl_parser import find_tf_files, parse_file
from .policy import evaluate_policies

DEFAULT_ROOT = Path(__file__).resolve().parents[2]


def inventory(root: Path) -> dict:
    files = find_tf_files(root)
    resources = 0
    modules = 0
    for f in files:
        for b in parse_file(f):
            resources += b.kind == "resource"
            modules += b.kind == "module"
    return {"terraform_files": len(files), "resources": resources, "module_calls": modules}


def terraform_validate(root: Path) -> dict:
    """Run terraform fmt -check and terraform validate when the Terraform binary is installed."""
    binary = shutil.which("terraform")
    if not binary:
        return {"available": False, "passed": None, "detail": "Terraform binary not found; skipped."}
    env_dir = root / "environments" / "synthetic-demo"
    fmt = subprocess.run([binary, "fmt", "-check", "-recursive", str(root)], capture_output=True, text=True)
    init = subprocess.run([binary, f"-chdir={env_dir}", "init", "-backend=false", "-input=false"], capture_output=True, text=True)
    val = subprocess.run([binary, f"-chdir={env_dir}", "validate", "-no-color"], capture_output=True, text=True)
    passed = fmt.returncode == 0 and init.returncode == 0 and val.returncode == 0
    return {
        "available": True,
        "passed": passed,
        "fmt_clean": fmt.returncode == 0,
        "validate_output": (val.stdout + val.stderr).strip()[-600:],
    }


def render_markdown(result: dict) -> str:
    lines = ["# Multi-Cloud Infrastructure-as-Code (IaC) Policy and FinOps Report", ""]
    pol = result["policy"]
    lines += [
        f"- **Policy checks:** {pol['checks_passed']}/{pol['checks_total']} passed",
        f"- **Terraform files parsed:** {result['inventory']['terraform_files']}",
        f"- **Resources declared:** {result['inventory']['resources']}",
        "",
        "## Policy Findings",
        "",
        "| Rule | Module or file | Result | Detail |",
        "| --- | --- | --- | --- |",
    ]
    for f in pol["findings"]:
        lines.append(f"| {f['rule']} | {f['file']} | {'PASS' if f['passed'] else 'FAIL'} | {f['message']} |")
    cost = result["cost_estimate"]
    lines += ["", "## Estimated Monthly Cost (United States dollars, USD)", "",
              "| Platform | Compute | Networking | Logs | Secrets | Monthly total | Within budget |",
              "| --- | --- | --- | --- | --- | --- | --- |"]
    for c in cost["clouds"].values():
        comp = c["components_usd"]
        network = comp.get("private_endpoints", comp.get("vpc_connector", 0.0))
        lines.append(
            f"| {c['platform']} | {comp['compute']:.2f} | {network:.2f} | {comp['logs']:.2f} | {comp['secrets']:.2f} | "
            f"{c['monthly_total_usd']:.2f} | {'yes' if c['within_budget'] else 'no'} |"
        )
    lines += ["", f"Lowest estimated cost: **{cost['lowest_estimated_cost']}**. {cost['assumptions']['pricing_note']}", ""]
    return "\n".join(lines)


def build_result(root: Path, profile: WorkloadProfile, run_terraform: bool) -> dict:
    result = {
        "inventory": inventory(root),
        "policy": evaluate_policies(root),
        "cost_estimate": estimate_multicloud(profile),
    }
    if run_terraform:
        result["terraform"] = terraform_validate(root)
    return result


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="multicloud-iac", description="Validate multi-cloud Terraform modules and estimate monthly cost.")
    parser.add_argument("--root", default=str(DEFAULT_ROOT), help="Repository root containing modules/")
    parser.add_argument("--out", default=None, help="Directory for JSON and Markdown reports")
    parser.add_argument("--json", action="store_true", help="Print JSON to standard output")
    parser.add_argument("--terraform", action="store_true", help="Also run terraform fmt -check and terraform validate")
    parser.add_argument("--replicas", type=float, default=2.0)
    parser.add_argument("--vcpu", type=float, default=0.5)
    parser.add_argument("--memory-gb", type=float, default=1.0)
    parser.add_argument("--budget", type=float, default=150.0)
    args = parser.parse_args(argv)

    root = Path(args.root).resolve()
    profile = WorkloadProfile(vcpu=args.vcpu, memory_gb=args.memory_gb, replicas=args.replicas, monthly_budget_usd=args.budget)
    result = build_result(root, profile, args.terraform)

    if args.out:
        out = Path(args.out)
        out.mkdir(parents=True, exist_ok=True)
        (out / "iac_policy_finops_report.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
        (out / "iac_policy_finops_report.md").write_text(render_markdown(result), encoding="utf-8")
        print(f"Wrote iac_policy_finops_report.json and iac_policy_finops_report.md to {out}")
    if args.json or not args.out:
        if args.json:
            print(json.dumps(result, indent=2))
        else:
            print(render_markdown(result))

    ok = result["policy"]["passed"]
    if args.terraform and result["terraform"]["available"] and not result["terraform"]["passed"]:
        ok = False
    return 0 if ok else 2


if __name__ == "__main__":
    raise SystemExit(main())
