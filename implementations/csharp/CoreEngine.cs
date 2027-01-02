// Multi-Cloud FinOps Kill-Switch & IaC Policy Guard — C# / .NET 8 Reference Implementation (multicloud-ai-terraform-iac)
using System.Text.RegularExpressions;

namespace MulticloudAiTerraform;

public sealed record PolicyRule(string Id, string Token, int Weight, string Mask);
public sealed record PolicyEvaluation(string Decision, int RiskScore, IReadOnlyList<string> MatchedRules, string SanitizedText, bool BudgetExceeded);

public static class CoreEngine
{
    public const int BlockThreshold = 55;
    public const int FlagThreshold = 25;
    public const double DefaultBudgetCap = 5.0;

    public static readonly IReadOnlyList<PolicyRule> DefaultRules = new[]
    {
        new PolicyRule("public_storage_bucket", "public_access=true", 70, "[DENY_PUBLIC_BUCKET]"),
        new PolicyRule("unencrypted_volume", "kms_encrypted=false", 55, "[DENY_UNENCRYPTED]"),
        new PolicyRule("budget_killswitch_unset", "finops_cap=none", 45, "[FLAG_NO_BUDGET_CAP]"),
        new PolicyRule("missing_owner_tag", "owner_tag=missing", 25, "[FLAG_TAG_DRIFT]")
    };

    public static PolicyEvaluation EvaluatePolicy(string input, double spendUsd = 0.0, double budgetCapUsd = DefaultBudgetCap)
    {
        var lower = input.ToLowerInvariant();
        var risk = 0;
        var matched = new List<string>();
        var sanitized = input;

        foreach (var rule in DefaultRules)
        {
            if (lower.Contains(rule.Token.ToLowerInvariant(), StringComparison.Ordinal))
            {
                risk += rule.Weight;
                matched.Add(rule.Id);
                sanitized = Regex.Replace(sanitized, Regex.Escape(rule.Token), rule.Mask, RegexOptions.IgnoreCase);
            }
        }

        var budgetExceeded = spendUsd > budgetCapUsd;
        if (budgetExceeded)
        {
            risk += BlockThreshold;
            matched.Add("budget_cap_exceeded");
        }

        var decision = risk >= BlockThreshold ? "BLOCK" : risk >= FlagThreshold ? "FLAG" : "ALLOW";
        return new PolicyEvaluation(decision, risk, matched, sanitized, budgetExceeded);
    }
}
