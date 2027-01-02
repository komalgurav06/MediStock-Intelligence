CREATE TABLE IF NOT EXISTS stock_movements (
    movement_id BIGSERIAL PRIMARY KEY,
    batch_id BIGINT NOT NULL REFERENCES inventory_batches(batch_id),
    movement_type VARCHAR(50) NOT NULL,
    quantity INTEGER NOT NULL,
    date DATE NOT NULL,
    sale_item_id BIGINT REFERENCES sale_items(sale_item_id),
    data_source VARCHAR(50) NOT NULL DEFAULT 'synthetic',
    is_synthetic BOOLEAN NOT NULL DEFAULT TRUE,
    generation_version VARCHAR(20) NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT chk_stock_movements_type CHECK (
        movement_type IN (
            'Purchase received',
            'Sale allocation',
            'Customer return',
            'Expiry write-off',
            'Branch transfer out',
            'Branch transfer in',
            'Stock adjustment'
        )
    ),
    CONSTRAINT chk_stock_movements_quantity_sign CHECK (
        quantity <> 0
        AND (
            (movement_type IN ('Purchase received', 'Customer return', 'Branch transfer in') AND quantity > 0)
            OR (movement_type IN ('Sale allocation', 'Expiry write-off', 'Branch transfer out') AND quantity < 0)
            OR movement_type = 'Stock adjustment'
        )
    ),
    CONSTRAINT chk_stock_movements_sale_item_link CHECK (
        (movement_type = 'Sale allocation' AND sale_item_id IS NOT NULL)
        OR (movement_type <> 'Sale allocation' AND sale_item_id IS NULL)
    ),
    CONSTRAINT chk_stock_movements_provenance CHECK ((data_source = 'synthetic') = is_synthetic)
);

CREATE INDEX IF NOT EXISTS idx_stock_movements_batch_date ON stock_movements (batch_id, date);
CREATE INDEX IF NOT EXISTS idx_stock_movements_date ON stock_movements (date);
CREATE INDEX IF NOT EXISTS idx_stock_movements_sale_item ON stock_movements (sale_item_id);
