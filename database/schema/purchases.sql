CREATE TABLE IF NOT EXISTS purchases (
    purchase_id BIGSERIAL PRIMARY KEY,
    supplier_id INTEGER NOT NULL REFERENCES suppliers(supplier_id),
    branch_id INTEGER NOT NULL REFERENCES branches(branch_id),
    order_date DATE NOT NULL,
    expected_date DATE NOT NULL,
    received_date DATE,
    status VARCHAR(30) NOT NULL,
    data_source VARCHAR(50) NOT NULL DEFAULT 'synthetic',
    is_synthetic BOOLEAN NOT NULL DEFAULT TRUE,
    generation_version VARCHAR(20) NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT chk_purchases_status CHECK (status IN ('pending', 'received')),
    CONSTRAINT chk_purchases_dates CHECK (
        expected_date >= order_date
        AND (received_date IS NULL OR received_date >= expected_date)
    ),
    CONSTRAINT chk_purchases_received_state CHECK (
        (status = 'received' AND received_date IS NOT NULL)
        OR (status = 'pending' AND received_date IS NULL)
    ),
    CONSTRAINT chk_purchases_provenance CHECK ((data_source = 'synthetic') = is_synthetic)
);

CREATE INDEX IF NOT EXISTS idx_purchases_supplier ON purchases (supplier_id);
CREATE INDEX IF NOT EXISTS idx_purchases_branch_order_date ON purchases (branch_id, order_date);
CREATE INDEX IF NOT EXISTS idx_purchases_expected_date ON purchases (expected_date);
