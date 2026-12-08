DROP TABLE IF EXISTS tickets;
DROP TABLE IF EXISTS audit_logs;
DROP TABLE IF EXISTS sales_history;
DROP TABLE IF EXISTS inventory;
DROP TABLE IF EXISTS vendors;
DROP TABLE IF EXISTS finance;

CREATE TABLE vendors (
    vendor_id TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    lead_time_days INTEGER NOT NULL
);
CREATE TABLE inventory (
    sku TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    category TEXT NOT NULL,
    region TEXT NOT NULL,
    on_hand INTEGER NOT NULL,
    on_order INTEGER NOT NULL DEFAULT 0,
    unit_cost REAL NOT NULL,
    vendor_id TEXT NOT NULL REFERENCES vendors(vendor_id)
);
CREATE TABLE sales_history (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    sku TEXT NOT NULL REFERENCES inventory(sku),
    sale_date TEXT NOT NULL,
    units INTEGER NOT NULL
);
CREATE TABLE finance (
    region TEXT PRIMARY KEY,
    monthly_budget REAL NOT NULL,
    spent REAL NOT NULL
);
CREATE TABLE tickets (
    ticket_id TEXT PRIMARY KEY,
    idempotency_key TEXT NOT NULL UNIQUE,
    sku TEXT NOT NULL REFERENCES inventory(sku),
    qty INTEGER NOT NULL,
    created_at TEXT DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE audit_logs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    session_id TEXT,
    agent TEXT NOT NULL,
    action TEXT NOT NULL,
    detail TEXT,
    created_at TEXT DEFAULT CURRENT_TIMESTAMP
);