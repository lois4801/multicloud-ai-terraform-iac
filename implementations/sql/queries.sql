-- Analytical & Governance Audit Queries (multicloud-ai-terraform-iac)
SELECT decision, COUNT(*) AS event_count, ROUND(AVG(risk_score), 2) AS avg_risk_score
FROM iac_policy_evaluations
GROUP BY decision
ORDER BY event_count DESC;

SELECT policy_rule, COUNT(*) AS violations, MAX(risk_score) AS peak_risk
FROM iac_policy_evaluations
WHERE decision IN ('FLAG', 'BLOCK')
GROUP BY policy_rule
ORDER BY peak_risk DESC;

SELECT ROUND(SUM(spend_usd), 2) AS total_spend_usd,
       SUM(CASE WHEN decision = 'BLOCK' THEN 1 ELSE 0 END) AS blocked_events
FROM iac_policy_evaluations;
