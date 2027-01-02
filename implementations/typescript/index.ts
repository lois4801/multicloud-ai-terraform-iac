// Multi-Cloud FinOps Kill-Switch & IaC Policy Guard — TypeScript Reference Implementation (multicloud-ai-terraform-iac)

export interface PolicyRule {
  id: string;
  token: string;
  weight: number;
  mask: string;
}

export interface PolicyEvaluation {
  decision: "ALLOW" | "FLAG" | "BLOCK";
  riskScore: number;
  matchedRules: string[];
  sanitizedText: string;
  budgetExceeded: boolean;
}

export const DEFAULT_RULES: readonly PolicyRule[] = [
  {
    "id": "public_storage_bucket",
    "token": "public_access=true",
    "weight": 70,
    "mask": "[DENY_PUBLIC_BUCKET]"
  },
  {
    "id": "unencrypted_volume",
    "token": "kms_encrypted=false",
    "weight": 55,
    "mask": "[DENY_UNENCRYPTED]"
  },
  {
    "id": "budget_killswitch_unset",
    "token": "finops_cap=none",
    "weight": 45,
    "mask": "[FLAG_NO_BUDGET_CAP]"
  },
  {
    "id": "missing_owner_tag",
    "token": "owner_tag=missing",
    "weight": 25,
    "mask": "[FLAG_TAG_DRIFT]"
  }
];

export const BLOCK_THRESHOLD = 55;
export const FLAG_THRESHOLD = 25;
export const DEFAULT_BUDGET_CAP = 5.0;

export function evaluatePolicy(
  input: string,
  spendUsd = 0,
  budgetCapUsd = DEFAULT_BUDGET_CAP,
  rules: readonly PolicyRule[] = DEFAULT_RULES,
): PolicyEvaluation {
  const lower = input.toLowerCase();
  let riskScore = 0;
  const matchedRules: string[] = [];
  let sanitizedText = input;

  for (const rule of rules) {
    if (lower.includes(rule.token.toLowerCase())) {
      riskScore += rule.weight;
      matchedRules.push(rule.id);
      sanitizedText = sanitizedText.split(rule.token).join(rule.mask);
      if (sanitizedText === input) {
        const idx = sanitizedText.toLowerCase().indexOf(rule.token.toLowerCase());
        if (idx >= 0) sanitizedText = sanitizedText.slice(0, idx) + rule.mask + sanitizedText.slice(idx + rule.token.length);
      }
    }
  }

  const budgetExceeded = spendUsd > budgetCapUsd;
  if (budgetExceeded) {
    riskScore += BLOCK_THRESHOLD;
    matchedRules.push("budget_cap_exceeded");
  }

  const decision: "ALLOW" | "FLAG" | "BLOCK" =
    riskScore >= BLOCK_THRESHOLD ? "BLOCK" : riskScore >= FLAG_THRESHOLD ? "FLAG" : "ALLOW";

  return { decision, riskScore, matchedRules, sanitizedText, budgetExceeded };
}
