CREATE TABLE IF NOT EXISTS inventory_batches (
    batch_id BIGSERIAL PRIMARY KEY,
    batch_code VARCHAR(100) NOT NULL,
    medicine_id INTEGER NOT NULL REFERENCES medicines(medicine_id),
    branch_id INTEGER NOT NULL REFERENCES branches(branch_id),
    supplier_id INTEGER NOT NULL REFERENCES suppliers(supplier_id),
    received_date DATE NOT NULL,
    expiry_date DATE NOT NULL,
    received_qty INTEGER NOT NULL,
    remaining_qty INTEGER NOT NULL,
    unit_cost NUMERIC(12,2) NOT NULL CHECK (unit_cost >= 0),
    data_source VARCHAR(50) NOT NULL DEFAULT 'synthetic',
    is_synthetic BOOLEAN NOT NULL DEFAULT TRUE,
    generation_version VARCHAR(20) NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    UNIQUE (branch_id, medicine_id, batch_code),
    CONSTRAINT chk_inventory_batches_expiry CHECK (expiry_date > received_date),
    CONSTRAINT chk_inventory_batches_quantities CHECK (
        received_qty > 0
        AND remaining_qty >= 0
        AND remaining_qty <= received_qty
    ),
    CONSTRAINT chk_inventory_batches_provenance CHECK ((data_source = 'synthetic') = is_synthetic)
);

CREATE INDEX IF NOT EXISTS idx_batches_expiry ON inventory_batches (expiry_date);
CREATE INDEX IF NOT EXISTS idx_batches_branch_medicine ON inventory_batches (branch_id, medicine_id);
CREATE INDEX IF NOT EXISTS idx_batches_medicine ON inventory_batches (medicine_id);
CREATE INDEX IF NOT EXISTS idx_batches_supplier ON inventory_batches (supplier_id);
