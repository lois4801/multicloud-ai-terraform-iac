using Xunit;

namespace MulticloudAiTerraform;

public sealed class CoreEngineTests
{
    [Fact]
    public void AllowsCleanPayload()
    {
        var res = CoreEngine.EvaluatePolicy("cloud=gcp public_access=false kms_encrypted=true finops_cap=5usd owner_tag=platform");
        Assert.Equal("ALLOW", res.Decision);
        Assert.Equal(0, res.RiskScore);
    }

    [Fact]
    public void FlagsMediumRiskPayload()
    {
        var res = CoreEngine.EvaluatePolicy("cloud=azure public_access=false kms_encrypted=true finops_cap=none");
        Assert.Equal("FLAG", res.Decision);
        Assert.NotEmpty(res.MatchedRules);
    }

    [Fact]
    public void BlocksHighRiskPayload()
    {
        var res = CoreEngine.EvaluatePolicy("cloud=aws public_access=true kms_encrypted=false finops_cap=none");
        Assert.Equal("BLOCK", res.Decision);
        Assert.True(res.RiskScore >= CoreEngine.BlockThreshold);
    }

    [Fact]
    public void BlocksWhenBudgetExceeded()
    {
        var res = CoreEngine.EvaluatePolicy("cloud=gcp public_access=false kms_encrypted=true finops_cap=5usd owner_tag=platform", CoreEngine.DefaultBudgetCap + 10.0);
        Assert.Equal("BLOCK", res.Decision);
        Assert.True(res.BudgetExceeded);
    }
}
