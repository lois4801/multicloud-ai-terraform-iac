public final class CoreEngineTest {
    private static void check(boolean cond, String msg) {
        if (!cond) throw new AssertionError(msg);
    }

    public static void main(String[] args) {
        var clean = CoreEngine.evaluatePolicy("cloud=gcp public_access=false kms_encrypted=true finops_cap=5usd owner_tag=platform", 0.0, CoreEngine.DEFAULT_BUDGET_CAP);
        check("ALLOW".equals(clean.decision()) && clean.riskScore() == 0, "clean payload must ALLOW");

        var flagged = CoreEngine.evaluatePolicy("cloud=azure public_access=false kms_encrypted=true finops_cap=none", 0.0, CoreEngine.DEFAULT_BUDGET_CAP);
        check("FLAG".equals(flagged.decision()) && !flagged.matchedRules().isEmpty(), "flagged payload must FLAG");

        var blocked = CoreEngine.evaluatePolicy("cloud=aws public_access=true kms_encrypted=false finops_cap=none", 0.0, CoreEngine.DEFAULT_BUDGET_CAP);
        check("BLOCK".equals(blocked.decision()) && blocked.riskScore() >= CoreEngine.BLOCK_THRESHOLD, "blocked payload must BLOCK");

        var over = CoreEngine.evaluatePolicy("cloud=gcp public_access=false kms_encrypted=true finops_cap=5usd owner_tag=platform", CoreEngine.DEFAULT_BUDGET_CAP + 10.0, CoreEngine.DEFAULT_BUDGET_CAP);
        check("BLOCK".equals(over.decision()) && over.budgetExceeded(), "budget cap must BLOCK");
        System.out.println("Java CoreEngineTest passed (4/4)");
    }
}
