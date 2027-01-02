-- Multi-Cloud FinOps Kill-Switch & IaC Policy Guard — SQLite Schema & Synthetic Audit Seed (multicloud-ai-terraform-iac)
CREATE TABLE IF NOT EXISTS iac_policy_evaluations (
    event_id INTEGER PRIMARY KEY AUTOINCREMENT,
    terraform_module TEXT NOT NULL,
    policy_rule TEXT NOT NULL,
    risk_score INTEGER NOT NULL,
    decision TEXT NOT NULL CHECK (decision IN ('ALLOW', 'FLAG', 'BLOCK')),
    spend_usd REAL NOT NULL DEFAULT 0.0,
    created_at TEXT NOT NULL
);

INSERT INTO iac_policy_evaluations (terraform_module, policy_rule, risk_score, decision, spend_usd, created_at) VALUES
('rec-001', 'compliant', 0, 'ALLOW', 0.42, '2027-01-01T10:00:00Z'),
('rec-002', 'public_storage_bucket', 25, 'FLAG', 1.15, '2027-01-01T10:05:00Z'),
('rec-003', 'unencrypted_volume', 70, 'BLOCK', 2.10, '2027-01-01T10:12:00Z'),
('rec-004', 'public_storage_bucket', 60, 'BLOCK', 0.95, '2027-01-01T10:20:00Z');
