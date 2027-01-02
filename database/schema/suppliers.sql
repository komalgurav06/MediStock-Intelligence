CREATE TABLE IF NOT EXISTS suppliers (
    supplier_id SERIAL PRIMARY KEY,
    supplier_name VARCHAR(150) NOT NULL,
    lead_time_days INTEGER NOT NULL CHECK (lead_time_days > 0),
    reliability_score NUMERIC(5,2) CHECK (reliability_score >= 0 AND reliability_score <= 1),
    data_source VARCHAR(50) NOT NULL DEFAULT 'synthetic',
    is_synthetic BOOLEAN NOT NULL DEFAULT TRUE,
    generation_version VARCHAR(20) NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT chk_suppliers_provenance CHECK ((data_source = 'synthetic') = is_synthetic)
);
