CREATE TABLE IF NOT EXISTS daily_synthetic_demand (
    date DATE NOT NULL,
    branch_id INTEGER NOT NULL REFERENCES branches(branch_id),
    medicine_id INTEGER NOT NULL REFERENCES medicines(medicine_id),
    demand_qty INTEGER NOT NULL CHECK (demand_qty >= 0),
    data_source VARCHAR(50) NOT NULL DEFAULT 'synthetic',
    is_synthetic BOOLEAN NOT NULL DEFAULT TRUE,
    generation_version VARCHAR(20) NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    sold_qty INTEGER NOT NULL CHECK (sold_qty >= 0),
    lost_qty INTEGER NOT NULL CHECK (lost_qty >= 0),
    PRIMARY KEY (date, branch_id, medicine_id),
    CONSTRAINT chk_daily_demand_reconciliation CHECK (sold_qty + lost_qty = demand_qty),
    CONSTRAINT chk_daily_demand_provenance CHECK ((data_source = 'synthetic') = is_synthetic)
);

CREATE INDEX IF NOT EXISTS idx_daily_demand_branch_date ON daily_synthetic_demand (branch_id, date);
CREATE INDEX IF NOT EXISTS idx_daily_demand_medicine_date ON daily_synthetic_demand (medicine_id, date);
