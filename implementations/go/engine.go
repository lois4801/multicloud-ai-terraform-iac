// Package multicloudiac provides the Go implementation of Multi-Cloud FinOps Kill-Switch & IaC Policy Guard.
package multicloudiac

import "strings"

type PolicyRule struct {
	ID     string
	Token  string
	Weight int
	Mask   string
}

type PolicyEvaluation struct {
	Decision       string
	RiskScore      int
	MatchedRules   []string
	SanitizedText  string
	BudgetExceeded bool
}

const (
	BlockThreshold   = 55
	FlagThreshold    = 25
	DefaultBudgetCap = 5.0
)

var DefaultRules = []PolicyRule{
	{ID: "public_storage_bucket", Token: "public_access=true", Weight: 70, Mask: "[DENY_PUBLIC_BUCKET]"},
	{ID: "unencrypted_volume", Token: "kms_encrypted=false", Weight: 55, Mask: "[DENY_UNENCRYPTED]"},
	{ID: "budget_killswitch_unset", Token: "finops_cap=none", Weight: 45, Mask: "[FLAG_NO_BUDGET_CAP]"},
	{ID: "missing_owner_tag", Token: "owner_tag=missing", Weight: 25, Mask: "[FLAG_TAG_DRIFT]"},
}

func EvaluatePolicy(input string, spendUSD float64, budgetCapUSD float64, rules []PolicyRule) PolicyEvaluation {
	if len(rules) == 0 {
		rules = DefaultRules
	}
	lower := strings.ToLower(input)
	risk := 0
	matched := []string{}
	sanitized := input

	for _, r := range rules {
		if strings.Contains(lower, strings.ToLower(r.Token)) {
			risk += r.Weight
			matched = append(matched, r.ID)
			sanitized = replaceCaseInsensitive(sanitized, r.Token, r.Mask)
		}
	}

	budgetExceeded := spendUSD > budgetCapUSD
	if budgetExceeded {
		risk += BlockThreshold
		matched = append(matched, "budget_cap_exceeded")
	}

	decision := "ALLOW"
	if risk >= BlockThreshold {
		decision = "BLOCK"
	} else if risk >= FlagThreshold {
		decision = "FLAG"
	}

	return PolicyEvaluation{
		Decision:       decision,
		RiskScore:      risk,
		MatchedRules:   matched,
		SanitizedText:  sanitized,
		BudgetExceeded: budgetExceeded,
	}
}

func replaceCaseInsensitive(src, token, mask string) string {
	lowerSrc := strings.ToLower(src)
	lowerTok := strings.ToLower(token)
	idx := strings.Index(lowerSrc, lowerTok)
	if idx < 0 {
		return src
	}
	return src[:idx] + mask + replaceCaseInsensitive(src[idx+len(token):], token, mask)
}
