-- Capital Gains Calculator Database Schema

CREATE TABLE IF NOT EXISTS portfolios (
    portfolio_id TEXT PRIMARY KEY,
    stocks_quantity INTEGER NOT NULL DEFAULT 0,
    weighted_average_price REAL NOT NULL DEFAULT 0.0,
    accumulated_losses REAL NOT NULL DEFAULT 0.0,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS operations (
    operation_id TEXT PRIMARY KEY,
    portfolio_id TEXT NOT NULL DEFAULT 'default',
    operation_type TEXT NOT NULL CHECK (operation_type IN ('buy', 'sell')),
    unit_cost REAL NOT NULL CHECK (unit_cost >= 0),
    quantity INTEGER NOT NULL CHECK (quantity > 0),
    timestamp TEXT NOT NULL,
    FOREIGN KEY (portfolio_id) REFERENCES portfolios (portfolio_id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS tax_results (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    operation_id TEXT,
    portfolio_id TEXT NOT NULL DEFAULT 'default',
    tax REAL NOT NULL CHECK (tax >= 0),
    profit_before_tax REAL,
    total_operation_amount REAL,
    calculated_at TEXT NOT NULL,
    FOREIGN KEY (operation_id) REFERENCES operations (operation_id) ON DELETE SET NULL,
    FOREIGN KEY (portfolio_id) REFERENCES portfolios (portfolio_id) ON DELETE CASCADE
);

-- Indexes for better performance
CREATE INDEX IF NOT EXISTS idx_operations_portfolio_id ON operations(portfolio_id);
CREATE INDEX IF NOT EXISTS idx_operations_timestamp ON operations(timestamp);
CREATE INDEX IF NOT EXISTS idx_tax_results_portfolio_id ON tax_results(portfolio_id);
CREATE INDEX IF NOT EXISTS idx_tax_results_calculated_at ON tax_results(calculated_at);