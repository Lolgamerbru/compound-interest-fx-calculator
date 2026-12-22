-- schema.sql: creates the table used by the Compound Interest & FX Calculator
CREATE TABLE IF NOT EXISTS scenarios (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    initial_deposit REAL NOT NULL,
    years INTEGER NOT NULL,
    rate REAL NOT NULL,
    compound_freq TEXT NOT NULL,
    contribution REAL NOT NULL,
    contrib_freq TEXT NOT NULL,
    target_currency TEXT NOT NULL,
    final_usd REAL NOT NULL,
    final_local REAL NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
