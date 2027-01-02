// Multi-Cloud FinOps Kill-Switch & IaC Policy Guard — Java 21 Reference Implementation (multicloud-ai-terraform-iac)
import java.util.*;

public final class CoreEngine {
    public record PolicyRule(String id, String token, int weight, String mask) {}
    public record PolicyEvaluation(String decision, int riskScore, List<String> matchedRules, String sanitizedText, boolean budgetExceeded) {}

    public static final int BLOCK_THRESHOLD = 55;
    public static final int FLAG_THRESHOLD = 25;
    public static final double DEFAULT_BUDGET_CAP = 5.0;

    public static final List<PolicyRule> DEFAULT_RULES = List.of(
        new PolicyRule("public_storage_bucket", "public_access=true", 70, "[DENY_PUBLIC_BUCKET]"),
        new PolicyRule("unencrypted_volume", "kms_encrypted=false", 55, "[DENY_UNENCRYPTED]"),
        new PolicyRule("budget_killswitch_unset", "finops_cap=none", 45, "[FLAG_NO_BUDGET_CAP]"),
        new PolicyRule("missing_owner_tag", "owner_tag=missing", 25, "[FLAG_TAG_DRIFT]")
    );

    public static PolicyEvaluation evaluatePolicy(String input, double spendUsd, double budgetCapUsd) {
        String lower = input.toLowerCase(Locale.ROOT);
        int risk = 0;
        List<String> matched = new ArrayList<>();
        String sanitized = input;

        for (PolicyRule r : DEFAULT_RULES) {
            if (lower.contains(r.token().toLowerCase(Locale.ROOT))) {
                risk += r.weight();
                matched.add(r.id());
                sanitized = sanitized.replaceAll("(?i)" + java.util.regex.Pattern.quote(r.token()), r.mask());
            }
        }

        boolean budgetExceeded = spendUsd > budgetCapUsd;
        if (budgetExceeded) {
            risk += BLOCK_THRESHOLD;
            matched.add("budget_cap_exceeded");
        }

        String decision = risk >= BLOCK_THRESHOLD ? "BLOCK" : (risk >= FLAG_THRESHOLD ? "FLAG" : "ALLOW");
        return new PolicyEvaluation(decision, risk, List.copyOf(matched), sanitized, budgetExceeded);
    }
}
