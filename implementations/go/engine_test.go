package multicloudiac

import "testing"

func TestEvaluatePolicyAllow(t *testing.T) {
	res := EvaluatePolicy("cloud=gcp public_access=false kms_encrypted=true finops_cap=5usd owner_tag=platform", 0, DefaultBudgetCap, nil)
	if res.Decision != "ALLOW" || res.RiskScore != 0 {
		t.Fatalf("expected ALLOW with score 0, got %+v", res)
	}
}

func TestEvaluatePolicyFlag(t *testing.T) {
	res := EvaluatePolicy("cloud=azure public_access=false kms_encrypted=true finops_cap=none", 0, DefaultBudgetCap, nil)
	if res.Decision != "FLAG" || len(res.MatchedRules) == 0 {
		t.Fatalf("expected FLAG with matches, got %+v", res)
	}
}

func TestEvaluatePolicyBlock(t *testing.T) {
	res := EvaluatePolicy("cloud=aws public_access=true kms_encrypted=false finops_cap=none", 0, DefaultBudgetCap, nil)
	if res.Decision != "BLOCK" || res.RiskScore < BlockThreshold {
		t.Fatalf("expected BLOCK, got %+v", res)
	}
}

func TestEvaluatePolicyBudgetKillSwitch(t *testing.T) {
	res := EvaluatePolicy("cloud=gcp public_access=false kms_encrypted=true finops_cap=5usd owner_tag=platform", DefaultBudgetCap+10, DefaultBudgetCap, nil)
	if res.Decision != "BLOCK" || !res.BudgetExceeded {
		t.Fatalf("expected budget kill-switch BLOCK, got %+v", res)
	}
}
