CREATE TABLE IF NOT EXISTS medicine_suppliers (
    medicine_id INTEGER NOT NULL REFERENCES medicines(medicine_id),
    supplier_id INTEGER NOT NULL REFERENCES suppliers(supplier_id),
    purchase_price NUMERIC(12,2) NOT NULL CHECK (purchase_price >= 0),
    data_source VARCHAR(50) NOT NULL DEFAULT 'synthetic',
    is_synthetic BOOLEAN NOT NULL DEFAULT TRUE,
    generation_version VARCHAR(20) NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (medicine_id, supplier_id),
    CONSTRAINT chk_medicine_suppliers_provenance CHECK ((data_source = 'synthetic') = is_synthetic)
);

CREATE INDEX IF NOT EXISTS idx_medicine_suppliers_supplier ON medicine_suppliers (supplier_id);
