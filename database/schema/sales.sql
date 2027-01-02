CREATE TABLE IF NOT EXISTS sales (
    sale_id BIGSERIAL PRIMARY KEY,
    sale_date DATE NOT NULL,
    branch_id INTEGER NOT NULL REFERENCES branches(branch_id),
    recorded_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    data_source VARCHAR(50) NOT NULL DEFAULT 'synthetic',
    is_synthetic BOOLEAN NOT NULL DEFAULT TRUE,
    generation_version VARCHAR(20) NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT chk_sales_provenance CHECK ((data_source = 'synthetic') = is_synthetic)
);

CREATE INDEX IF NOT EXISTS idx_sales_date ON sales (sale_date);
CREATE INDEX IF NOT EXISTS idx_sales_branch_date ON sales (branch_id, sale_date);
