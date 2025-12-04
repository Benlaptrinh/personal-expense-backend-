-- ============================================================================
-- PERSONAL EXPENSE MANAGEMENT - DATABASE SETUP SCRIPT
-- Version: 1.0 (MVP)
-- Database: SQLite
-- Author: Personal Expense Team
-- Date: 2024-12-04
-- ============================================================================

-- ============================================================================
-- STEP 1: DROP EXISTING TABLES (Clean slate)
-- ============================================================================

DROP TABLE IF EXISTS expenses;
DROP TABLE IF EXISTS categories;

-- ============================================================================
-- STEP 2: CREATE TABLES
-- ============================================================================

-- Table: categories
-- Purpose: Phân loại các khoản chi tiêu (Ăn uống, Di chuyển, etc.)
CREATE TABLE categories (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name VARCHAR(50) NOT NULL UNIQUE,
    icon VARCHAR(10),
    color VARCHAR(7),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    
    -- Constraints
    CHECK (length(name) >= 2 AND length(name) <= 50)
);

-- Table: expenses
-- Purpose: Lưu trữ từng khoản chi tiêu cụ thể
CREATE TABLE expenses (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    amount DECIMAL(12, 2) NOT NULL,
    category_id INTEGER NOT NULL,
    date DATE NOT NULL,
    description VARCHAR(200) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    
    -- Constraints
    CHECK (amount > 0),
    CHECK (amount <= 999999999.99),
    CHECK (length(description) >= 1 AND length(description) <= 200),
    
    -- Foreign Keys
    FOREIGN KEY (category_id) REFERENCES categories(id) 
        ON DELETE CASCADE 
        ON UPDATE CASCADE
);

-- ============================================================================
-- STEP 3: CREATE INDEXES (Performance optimization)
-- ============================================================================

-- Index for date-based queries (statistics by date range)
CREATE INDEX idx_expenses_date ON expenses(date);

-- Index for category-based queries (expenses by category)
CREATE INDEX idx_expenses_category ON expenses(category_id);

-- Composite index for date + category queries
CREATE INDEX idx_expenses_date_category ON expenses(date, category_id);

-- ============================================================================
-- STEP 4: INSERT DEFAULT CATEGORIES
-- ============================================================================

INSERT INTO categories (name, icon, color) VALUES
    ('Ăn uống', '🍔', '#FF6B6B'),
    ('Di chuyển', '🚗', '#4ECDC4'),
    ('Giải trí', '🎮', '#95E1D3'),
    ('Học tập', '📚', '#F38181'),
    ('Mua sắm', '🛒', '#FFC952'),
    ('Y tế', '⚕️', '#A8E6CF'),
    ('Hóa đơn', '💡', '#FFD3B6'),
    ('Khác', '📦', '#DCEDC1');

-- ============================================================================
-- STEP 5: INSERT SAMPLE DATA (For testing and demo)
-- ============================================================================

-- Tháng 12/2024 - Week 1
INSERT INTO expenses (amount, category_id, date, description) VALUES
    -- Ngày 01/12/2024
    (45000, 1, '2024-12-01', 'Ăn trưa Phở Hà Nội'),
    (15000, 2, '2024-12-01', 'Grab về nhà'),
    (35000, 1, '2024-12-01', 'Cafe buổi chiều với bạn'),
    
    -- Ngày 02/12/2024
    (250000, 3, '2024-12-02', 'Vé xem phim CGV - Avatar 2'),
    (120000, 4, '2024-12-02', 'Mua sách Python Programming'),
    (35000, 1, '2024-12-02', 'Cafe buổi sáng'),
    (80000, 1, '2024-12-02', 'Ăn tối buffet lẩu'),
    
    -- Ngày 03/12/2024
    (500000, 5, '2024-12-03', 'Mua áo khoác mùa đông'),
    (200000, 6, '2024-12-03', 'Khám răng định kỳ'),
    (150000, 7, '2024-12-03', 'Tiền điện tháng 11'),
    (25000, 2, '2024-12-03', 'Xe ôm đi học'),
    
    -- Ngày 04/12/2024
    (55000, 1, '2024-12-04', 'Ăn trưa cơm tấm'),
    (180000, 5, '2024-12-04', 'Mua giày thể thao'),
    (30000, 1, '2024-12-04', 'Trà sữa Gongcha'),
    
    -- Ngày 05/12/2024
    (450000, 4, '2024-12-05', 'Đóng học phí khóa học online'),
    (65000, 1, '2024-12-05', 'Ăn trưa bún bò Huế'),
    (20000, 2, '2024-12-05', 'Xe bus đi làm'),
    
    -- Ngày 06/12/2024
    (300000, 3, '2024-12-06', 'Karaoke với bạn bè'),
    (85000, 1, '2024-12-06', 'Ăn tối nhà hàng Nhật'),
    
    -- Ngày 07/12/2024
    (100000, 7, '2024-12-07', 'Tiền nước tháng 11'),
    (45000, 1, '2024-12-07', 'Ăn trưa phở'),
    (350000, 5, '2024-12-07', 'Mua quần jean');

-- Tháng 12/2024 - Week 2
INSERT INTO expenses (amount, category_id, date, description) VALUES
    -- Ngày 08/12/2024
    (60000, 1, '2024-12-08', 'Ăn trưa lẩu Thái'),
    (25000, 2, '2024-12-08', 'Grab đi họp nhóm'),
    (150000, 4, '2024-12-08', 'Mua bút và vở ghi chép'),
    
    -- Ngày 09/12/2024
    (200000, 3, '2024-12-09', 'Vé concert'),
    (50000, 1, '2024-12-09', 'Ăn sáng bánh mì pate'),
    (75000, 1, '2024-12-09', 'Ăn tối bún đậu mắm tôm'),
    
    -- Ngày 10/12/2024
    (500000, 6, '2024-12-10', 'Mua thuốc và vitamin'),
    (40000, 1, '2024-12-10', 'Ăn trưa cơm gà'),
    (180000, 7, '2024-12-10', 'Tiền internet tháng 12'),
    
    -- Ngày 11/12/2024
    (90000, 1, '2024-12-11', 'Ăn trưa sushi'),
    (600000, 5, '2024-12-11', 'Mua điện thoại case + sạc dự phòng'),
    (35000, 2, '2024-12-11', 'Grab về nhà'),
    
    -- Ngày 12/12/2024
    (250000, 4, '2024-12-12', 'Mua khóa học Udemy'),
    (55000, 1, '2024-12-12', 'Ăn trưa pizza'),
    (30000, 1, '2024-12-12', 'Cafe học bài'),
    
    -- Ngày 13/12/2024
    (400000, 3, '2024-12-13', 'Vé du lịch Vũng Tàu'),
    (70000, 1, '2024-12-13', 'Ăn tối BBQ'),
    
    -- Ngày 14/12/2024
    (85000, 1, '2024-12-14', 'Ăn trưa dimsum'),
    (200000, 8, '2024-12-14', 'Sửa laptop');

-- Tháng 12/2024 - Week 3
INSERT INTO expenses (amount, category_id, date, description) VALUES
    -- Ngày 15/12/2024
    (65000, 1, '2024-12-15', 'Ăn trưa bò 7 món'),
    (45000, 2, '2024-12-15', 'Taxi đi sân bay'),
    
    -- Ngày 16/12/2024
    (300000, 3, '2024-12-16', 'Vào cửa khu du lịch'),
    (120000, 1, '2024-12-16', 'Ăn hải sản'),
    
    -- Ngày 17/12/2024
    (80000, 1, '2024-12-17', 'Ăn trưa'),
    (150000, 5, '2024-12-17', 'Mua quà lưu niệm'),
    
    -- Ngày 18/12/2024
    (350000, 4, '2024-12-18', 'Mua sách kỹ thuật'),
    (55000, 1, '2024-12-18', 'Ăn trưa cơm'),
    
    -- Ngày 19/12/2024
    (200000, 7, '2024-12-19', 'Đóng bảo hiểm'),
    (70000, 1, '2024-12-19', 'Ăn tối lẩu'),
    
    -- Ngày 20/12/2024
    (90000, 1, '2024-12-20', 'Ăn trưa steak'),
    (40000, 2, '2024-12-20', 'Grab đi chơi'),
    
    -- Ngày 21/12/2024
    (500000, 5, '2024-12-21', 'Mua giày da'),
    (75000, 1, '2024-12-21', 'Ăn tối');

-- Tháng 11/2024 (Để so sánh trend)
INSERT INTO expenses (amount, category_id, date, description) VALUES
    (50000, 1, '2024-11-01', 'Ăn trưa'),
    (200000, 3, '2024-11-05', 'Xem phim'),
    (150000, 4, '2024-11-10', 'Mua sách'),
    (400000, 5, '2024-11-15', 'Mua quần áo'),
    (100000, 6, '2024-11-20', 'Khám bệnh'),
    (300000, 7, '2024-11-25', 'Hóa đơn điện nước'),
    (85000, 1, '2024-11-28', 'Ăn tối');

-- ============================================================================
-- STEP 6: VERIFICATION QUERIES
-- ============================================================================

-- Query 1: Verify categories count (should be 8)
SELECT 'Categories Count:' AS info, COUNT(*) AS count FROM categories;

-- Query 2: Verify expenses count (should be ~57)
SELECT 'Expenses Count:' AS info, COUNT(*) AS count FROM expenses;

-- Query 3: Total amount by category
SELECT 
    'Total by Category' AS info,
    c.name AS category,
    COUNT(e.id) AS expense_count,
    printf('%.2f', SUM(e.amount)) AS total_amount
FROM expenses e
JOIN categories c ON e.category_id = c.id
GROUP BY c.id, c.name
ORDER BY SUM(e.amount) DESC;

-- Query 4: Recent 10 expenses
SELECT 
    'Recent Expenses' AS info,
    e.date,
    e.amount,
    c.name AS category,
    e.description
FROM expenses e
JOIN categories c ON e.category_id = c.id
ORDER BY e.date DESC, e.id DESC
LIMIT 10;

-- Query 5: Total spent in December 2024
SELECT 
    'December 2024 Total:' AS info,
    printf('%.2f', SUM(amount)) AS total_amount
FROM expenses
WHERE date BETWEEN '2024-12-01' AND '2024-12-31';

-- ============================================================================
-- STEP 7: CREATE USEFUL VIEWS (Optional)
-- ============================================================================

-- View: Daily summary
CREATE VIEW IF NOT EXISTS daily_summary AS
SELECT 
    date,
    COUNT(*) AS transaction_count,
    SUM(amount) AS daily_total,
    ROUND(AVG(amount), 2) AS avg_amount
FROM expenses
GROUP BY date
ORDER BY date DESC;

-- View: Category summary
CREATE VIEW IF NOT EXISTS category_summary AS
SELECT 
    c.id,
    c.name,
    c.icon,
    c.color,
    COUNT(e.id) AS expense_count,
    COALESCE(SUM(e.amount), 0) AS total_amount,
    COALESCE(ROUND(AVG(e.amount), 2), 0) AS avg_amount
FROM categories c
LEFT JOIN expenses e ON c.id = e.category_id
GROUP BY c.id, c.name, c.icon, c.color
ORDER BY total_amount DESC;

-- View: Monthly summary
CREATE VIEW IF NOT EXISTS monthly_summary AS
SELECT 
    strftime('%Y-%m', date) AS month,
    COUNT(*) AS transaction_count,
    SUM(amount) AS monthly_total,
    ROUND(AVG(amount), 2) AS avg_amount
FROM expenses
GROUP BY strftime('%Y-%m', date)
ORDER BY month DESC;

-- ============================================================================
-- COMPLETION MESSAGE
-- ============================================================================

SELECT '
============================================================================
✅ DATABASE SETUP COMPLETED SUCCESSFULLY!
============================================================================

Database Statistics:
- Categories: 8
- Sample Expenses: ~57 transactions
- Date Range: Nov 2024 - Dec 2024
- Total Amount: ~8,000,000 VND

Next Steps:
1. Open database in SQLite Browser
2. Test CRUD operations
3. Run statistics queries
4. Integrate with FastAPI backend

============================================================================
' AS status;
