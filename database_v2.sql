-- ============================================================================
-- PERSONAL EXPENSE MANAGEMENT - DATABASE SETUP SCRIPT (VERSION 2 - 4 TABLES)
-- Database: PostgreSQL / SQLite compatible (adjust types if needed)
-- This script extends the MVP schema in setup_database.sql to support:
--   - Multi-user (users)
--   - Budgets
--   - Recurring expenses
-- ============================================================================

-- NOTE:
-- - For local development with SQLite you can run this script directly.
-- - For PostgreSQL, you may want to translate this into proper migrations.

-- ============================================================================
-- STEP 1: DROP EXISTING TABLES (order respects FK constraints)
-- ============================================================================

DROP TABLE IF EXISTS budgets;
DROP TABLE IF EXISTS expenses;
DROP TABLE IF EXISTS categories;
DROP TABLE IF EXISTS users_account;

-- ============================================================================
-- STEP 2: CREATE TABLES
-- ============================================================================

-- Table: users_account
-- Purpose: Multi-user support (each user owns expenses and budgets)
CREATE TABLE users_account (
    id SERIAL PRIMARY KEY,
    username VARCHAR(50) NOT NULL UNIQUE,
    email VARCHAR(100) NOT NULL UNIQUE,
    hashed_password VARCHAR(255) NOT NULL,
    full_name VARCHAR(100) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Table: categories (copied from setup_database.sql, kept compatible)
CREATE TABLE categories (
    id INTEGER PRIMARY KEY GENERATED ALWAYS AS IDENTITY,
    name VARCHAR(50) NOT NULL UNIQUE,
    icon VARCHAR(10),
    color VARCHAR(7),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    CHECK (length(name) >= 2 AND length(name) <= 50)
);

-- Table: expenses (extended for multi-user + recurring)
CREATE TABLE expenses (
    id INTEGER PRIMARY KEY GENERATED ALWAYS AS IDENTITY,
    user_id INTEGER NOT NULL,
    amount DECIMAL(12, 2) NOT NULL,
    category_id INTEGER NOT NULL,
    date DATE NOT NULL,
    description VARCHAR(200) NOT NULL,
    is_recurring BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    CHECK (amount > 0),
    CHECK (amount <= 999999999.99),
    CHECK (length(description) >= 1 AND length(description) <= 200),

    FOREIGN KEY (user_id) REFERENCES users_account(id)
        ON DELETE CASCADE
        ON UPDATE CASCADE,
    FOREIGN KEY (category_id) REFERENCES categories(id)
        ON DELETE CASCADE
        ON UPDATE CASCADE
);

-- Table: budgets
CREATE TABLE budgets (
    id INTEGER PRIMARY KEY GENERATED ALWAYS AS IDENTITY,
    user_id INTEGER NOT NULL,
    category_id INTEGER NULL,
    amount DECIMAL(12, 2) NOT NULL,
    period_type VARCHAR(20) NOT NULL,
    start_date DATE NOT NULL,
    end_date DATE NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    CHECK (amount > 0),
    CHECK (period_type IN ('daily', 'weekly', 'monthly', 'yearly')),
    CHECK (start_date <= end_date),

    FOREIGN KEY (user_id) REFERENCES users_account(id)
        ON DELETE CASCADE
        ON UPDATE CASCADE,
    FOREIGN KEY (category_id) REFERENCES categories(id)
        ON DELETE SET NULL
        ON UPDATE CASCADE
);

-- ============================================================================
-- STEP 3: INDEXES
-- ============================================================================

CREATE INDEX idx_expenses_date ON expenses(date);
CREATE INDEX idx_expenses_category ON expenses(category_id);
CREATE INDEX idx_expenses_user ON expenses(user_id);
CREATE INDEX idx_expenses_date_category_user ON expenses(date, category_id, user_id);

CREATE INDEX idx_budgets_user ON budgets(user_id);
CREATE INDEX idx_budgets_category ON budgets(category_id);
CREATE INDEX idx_budgets_period ON budgets(period_type);

-- ============================================================================
-- STEP 4: SAMPLE DATA (aligned with ERD_V2_EXTENDED_MARKDOWN.md scenarios)
-- ============================================================================

-- Users
INSERT INTO users_account (username, email, hashed_password, full_name)
VALUES
    ('sang', 'sang@example.com', 'hashed_password_placeholder', 'Sang - Student'),
    ('admin', 'admin@example.com', 'hashed_password_placeholder', 'Admin - Professional');

-- Default categories (same as setup_database.sql)
INSERT INTO categories (name, icon, color) VALUES
    ('Ăn uống', '🍔', '#FF6B6B'),
    ('Di chuyển', '🚗', '#4ECDC4'),
    ('Giải trí', '🎮', '#95E1D3'),
    ('Học tập', '📚', '#F38181'),
    ('Mua sắm', '🛒', '#FFC952'),
    ('Y tế', '⚕️', '#A8E6CF'),
    ('Hóa đơn', '💡', '#FFD3B6'),
    ('Khác', '📦', '#DCEDC1');

-- Budgets for user 'sang' (id = 1) - Scenario 1
INSERT INTO budgets (user_id, category_id, amount, period_type, start_date, end_date)
VALUES
    -- Total monthly budget (category_id = NULL)
    (1, NULL, 10000000, 'monthly', '2024-12-01', '2024-12-31'),
    -- Ăn uống
    (1, 1, 3000000, 'monthly', '2024-12-01', '2024-12-31'),
    -- Giải trí
    (1, 3, 2000000, 'monthly', '2024-12-01', '2024-12-31');

-- Budgets for user 'admin' (id = 2) - Scenario 2
INSERT INTO budgets (user_id, category_id, amount, period_type, start_date, end_date)
VALUES
    (2, NULL, 20000000, 'monthly', '2024-12-01', '2024-12-31'),
    -- Hóa đơn
    (2, 7, 5000000, 'monthly', '2024-12-01', '2024-12-31');

-- Sample expenses (subset of setup_database.sql but with user_id)
INSERT INTO expenses (user_id, amount, category_id, date, description, is_recurring) VALUES
    -- User 'sang' daily expenses
    (1, 45000, 1, '2024-12-01', 'Ăn trưa Phở Hà Nội', FALSE),
    (1, 15000, 2, '2024-12-01', 'Grab về nhà', FALSE),
    (1, 35000, 1, '2024-12-01', 'Cafe buổi chiều với bạn', FALSE),
    (1, 150000, 7, '2024-12-01', 'Tiền điện tháng 11', TRUE),
    (1, 250000, 3, '2024-12-02', 'Vé xem phim CGV - Avatar 2', FALSE),
    (1, 120000, 4, '2024-12-02', 'Mua sách Python Programming', FALSE),
    (1, 80000, 1, '2024-12-02', 'Ăn tối buffet lẩu', FALSE),

    -- Admin recurring bills
    (2, 4500000, 7, '2024-12-05', 'Hóa đơn điện nước + internet', TRUE),
    (2, 500000, 6, '2024-12-10', 'Khám sức khỏe định kỳ', TRUE);

-- ============================================================================
-- STEP 5: USEFUL VIEWS
-- ============================================================================

-- View: daily summary per user
CREATE VIEW IF NOT EXISTS daily_summary_v2 AS
SELECT
    e.user_id,
    e.date,
    COUNT(*) AS transaction_count,
    SUM(e.amount) AS daily_total,
    ROUND(AVG(e.amount), 2) AS avg_amount
FROM expenses e
GROUP BY e.user_id, e.date
ORDER BY e.user_id, e.date DESC;

-- View: category summary per user
CREATE VIEW IF NOT EXISTS category_summary_v2 AS
SELECT
    u.id AS user_id,
    u.username,
    c.id AS category_id,
    c.name,
    c.icon,
    c.color,
    COUNT(e.id) AS expense_count,
    COALESCE(SUM(e.amount), 0) AS total_amount,
    COALESCE(ROUND(AVG(e.amount), 2), 0) AS avg_amount
FROM users_account u
JOIN expenses e ON u.id = e.user_id
JOIN categories c ON e.category_id = c.id
GROUP BY u.id, u.username, c.id, c.name, c.icon, c.color
ORDER BY u.id, total_amount DESC;

-- View: monthly summary per user
CREATE VIEW IF NOT EXISTS monthly_summary_v2 AS
SELECT
    e.user_id,
    to_char(e.date, 'YYYY-MM') AS month,
    COUNT(*) AS transaction_count,
    SUM(e.amount) AS monthly_total,
    ROUND(AVG(e.amount), 2) AS avg_amount
FROM expenses e
GROUP BY e.user_id, to_char(e.date, 'YYYY-MM')
ORDER BY e.user_id, month DESC;

-- View: budget vs actual (core for dashboard)
CREATE VIEW IF NOT EXISTS budget_vs_actual_v2 AS
SELECT
    b.user_id,
    b.category_id,
    b.amount AS budget,
    COALESCE(SUM(e.amount), 0) AS spent,
    b.amount - COALESCE(SUM(e.amount), 0) AS remaining
FROM budgets b
LEFT JOIN expenses e
    ON e.user_id = b.user_id
   AND (b.category_id IS NULL OR e.category_id = b.category_id)
   AND e.date BETWEEN b.start_date AND b.end_date
GROUP BY b.user_id, b.category_id, b.amount;

-- ============================================================================
-- COMPLETION MESSAGE
-- ============================================================================

SELECT '
=============================================================================
✅ DATABASE V2 SETUP COMPLETED SUCCESSFULLY!
=============================================================================

Tables:
- users_account
- categories
- expenses
- budgets

Key Views:
- daily_summary_v2
- category_summary_v2
- monthly_summary_v2
- budget_vs_actual_v2

Next Steps:
1. Map these tables to SQLAlchemy models.
2. Implement FastAPI CRUD endpoints.
3. Connect Streamlit frontend to these APIs.

=============================================================================
' AS status;


