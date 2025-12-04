# VERSION 2 - EXTENDED ERD (4 TABLES)

## 🚀 QUẢN LÝ CHI TIÊU CÁ NHÂN - EXTENDED VERSION

**Tables:** Users, Categories, Expenses, Budgets  
**Features:** Multi-user support, Budget tracking, Recurring expenses

---

## 📊 STYLE 1: CLEAN BOX DIAGRAM (BEST FOR DOCUMENTATION)

```
┌──────────────────────┐
│       USERS          │
├──────────────────────┤
│ 🔑 id                │
│   username           │
│   email              │
│   hashed_password    │
│   full_name          │
│   created_at         │
└──────┬───────────────┘
       │
       │ 1:N (has)
       │
       ├─────────────────────────────────────┐
       │                                     │
       │ 1:N                                 │ 1:N
       │                                     │
┌──────▼──────────────┐              ┌──────▼──────────────┐
│     EXPENSES        │              │      BUDGETS        │
├─────────────────────┤              ├─────────────────────┤
│ 🔑 id               │              │ 🔑 id               │
│ 🔓 user_id (FK)     │              │ 🔓 user_id (FK)     │
│ 🔓 category_id (FK) │──────┐       │ 🔓 category_id (FK) │──────┐
│   amount            │      │       │   amount            │      │
│   date              │      │       │   period_type       │      │
│   description       │      │       │   start_date        │      │
│   is_recurring      │      │       │   end_date          │      │
│   created_at        │      │       │   created_at        │      │
│   updated_at        │      │       └─────────────────────┘      │
└─────────────────────┘      │                                    │
                             │                                    │
                             │ N:1                                │ N:1
                             │                                    │
                      ┌──────▼────────────────────────────────────▼──┐
                      │            CATEGORIES                        │
                      ├──────────────────────────────────────────────┤
                      │ 🔑 id                                        │
                      │   name                                       │
                      │   icon                                       │
                      │   color                                      │
                      │   created_at                                 │
                      └──────────────────────────────────────────────┘
```

---

## 📊 STYLE 2: DETAILED WITH DATA TYPES

```
╔═══════════════════════════════╗
║           USERS               ║
╠═══════════════════════════════╣
║ 🔑 id            INTEGER      ║
║   username       VARCHAR(50)  ║ ──┐
║   email          VARCHAR(100) ║   │
║   hashed_password VARCHAR(255)║   │ 1:N (owns)
║   full_name      VARCHAR(100) ║   │
║   created_at     TIMESTAMP    ║   │
╚═══════════════════════════════╝   │
                                    │
                    ┌───────────────┴──────────────┐
                    │                              │
                    │ 1:N                          │ 1:N
                    ▼                              ▼
╔═══════════════════════════════╗    ╔═══════════════════════════════╗
║         EXPENSES              ║    ║          BUDGETS              ║
╠═══════════════════════════════╣    ╠═══════════════════════════════╣
║ 🔑 id            INTEGER      ║    ║ 🔑 id            INTEGER      ║
║ 🔓 user_id       INTEGER (FK) ║    ║ 🔓 user_id       INTEGER (FK) ║
║ 🔓 category_id   INTEGER (FK) ║─┐  ║ 🔓 category_id   INTEGER (FK) ║─┐
║   amount         DECIMAL(12,2)║ │  ║   amount         DECIMAL(12,2)║ │
║   date           DATE         ║ │  ║   period_type    VARCHAR(20)  ║ │
║   description    VARCHAR(200) ║ │  ║   start_date     DATE         ║ │
║   is_recurring   BOOLEAN      ║ │  ║   end_date       DATE         ║ │
║   created_at     TIMESTAMP    ║ │  ║   created_at     TIMESTAMP    ║ │
║   updated_at     TIMESTAMP    ║ │  ╚═══════════════════════════════╝ │
╚═══════════════════════════════╝ │                                    │
                                  │        N:1                         │ N:1
                                  │                                    │
                                  └────────────┬───────────────────────┘
                                               │
                                               ▼
                        ╔═══════════════════════════════════════╗
                        ║          CATEGORIES                   ║
                        ╠═══════════════════════════════════════╣
                        ║ 🔑 id          INTEGER                ║
                        ║   name         VARCHAR(50)  (UNIQUE)  ║
                        ║   icon         VARCHAR(10)            ║
                        ║   color        VARCHAR(7)             ║
                        ║   created_at   TIMESTAMP              ║
                        ╚═══════════════════════════════════════╝
```

---

## 📊 STYLE 3: COMPACT (BEST FOR README.md)

```
USERS                    EXPENSES                BUDGETS
├─ id (PK)               ├─ id (PK)              ├─ id (PK)
├─ username              ├─ user_id (FK) ─┐      ├─ user_id (FK) ─┐
├─ email                 ├─ category_id (FK)─┐   ├─ category_id (FK)─┐
├─ hashed_password       ├─ amount           │   ├─ amount            │
├─ full_name             ├─ date             │   ├─ period_type       │
└─ created_at            ├─ description      │   ├─ start_date        │
      │                  ├─ is_recurring     │   ├─ end_date          │
      │                  ├─ created_at       │   └─ created_at        │
      └──────────────────┤                   │                        │
          1:N            └─ updated_at       │                        │
                                             │                        │
                         CATEGORIES          │                        │
                         ├─ id (PK) ◄────────┴────────────────────────┘
                         ├─ name                      N:1
                         ├─ icon
                         ├─ color
                         └─ created_at

RELATIONSHIPS:
• users (1) → expenses (N)       : One user has many expenses
• users (1) → budgets (N)        : One user has many budgets
• categories (1) → expenses (N)  : One category has many expenses
• categories (1) → budgets (N)   : One category has many budgets (or NULL)
```

---

## 📊 STYLE 4: GITHUB MARKDOWN TABLES

### 🔐 TABLE: USERS (Người dùng)

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| **id** 🔑 | INTEGER | PRIMARY KEY | User ID |
| username | VARCHAR(50) | UNIQUE, NOT NULL | Tên đăng nhập |
| email | VARCHAR(100) | UNIQUE, NOT NULL | Email address |
| hashed_password | VARCHAR(255) | NOT NULL | Bcrypt hashed |
| full_name | VARCHAR(100) | NOT NULL | Họ và tên |
| created_at | TIMESTAMP | DEFAULT NOW | Ngày đăng ký |

---

### 🏷️ TABLE: CATEGORIES (Danh mục)

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| **id** 🔑 | INTEGER | PRIMARY KEY | Category ID |
| name | VARCHAR(50) | UNIQUE, NOT NULL | Tên danh mục |
| icon | VARCHAR(10) | NULL | Emoji icon |
| color | VARCHAR(7) | NULL | Hex color |
| created_at | TIMESTAMP | DEFAULT NOW | Ngày tạo |

---

### 💸 TABLE: EXPENSES (Chi tiêu)

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| **id** 🔑 | INTEGER | PRIMARY KEY | Expense ID |
| **user_id** 🔓 | INTEGER | FK → users(id) | Owner |
| **category_id** 🔓 | INTEGER | FK → categories(id) | Danh mục |
| amount | DECIMAL(12,2) | NOT NULL, > 0 | Số tiền (VND) |
| date | DATE | NOT NULL | Ngày chi tiêu |
| description | VARCHAR(200) | NOT NULL | Mô tả |
| is_recurring | BOOLEAN | DEFAULT FALSE | Chi phí định kỳ |
| created_at | TIMESTAMP | DEFAULT NOW | Ngày tạo |
| updated_at | TIMESTAMP | ON UPDATE NOW | Cập nhật |

---

### 💰 TABLE: BUDGETS (Ngân sách)

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| **id** 🔑 | INTEGER | PRIMARY KEY | Budget ID |
| **user_id** 🔓 | INTEGER | FK → users(id) | Owner |
| **category_id** 🔓 | INTEGER | FK → categories(id), NULL | Danh mục (NULL = tổng) |
| amount | DECIMAL(12,2) | NOT NULL, > 0 | Ngân sách |
| period_type | VARCHAR(20) | daily/weekly/monthly/yearly | Chu kỳ |
| start_date | DATE | NOT NULL | Bắt đầu |
| end_date | DATE | NOT NULL | Kết thúc |
| created_at | TIMESTAMP | DEFAULT NOW | Ngày tạo |

---

### 🔗 RELATIONSHIPS

```
users (1) ──────> (N) expenses
users (1) ──────> (N) budgets
categories (1) ──> (N) expenses
categories (1) ──> (N) budgets

ON DELETE:
- Delete user → CASCADE delete expenses & budgets
- Delete category → CASCADE delete expenses, SET NULL budgets
```

---

## 📊 STYLE 5: EMOJI RICH (FOR SLIDES)

```
👤 USERS                         💸 EXPENSES
━━━━━━━━━━                       ━━━━━━━━━━━━━━━━
🔑 id                            🔑 id
📝 username (unique)             🔗 user_id → 👤
📧 email (unique)                🏷️ category_id → 🏷️
🔒 hashed_password               💰 amount (VND)
👤 full_name                     📅 date
📅 created_at                    📝 description
                                 🔄 is_recurring
     │                           📅 created_at
     │ 1:N                       📅 updated_at
     │
     └───────────────────┬───────────────────┐
                         │                   │
                         │ 1:N               │ 1:N
                         ▼                   ▼
                                    💰 BUDGETS
                                    ━━━━━━━━━━━
🏷️ CATEGORIES                     🔑 id
━━━━━━━━━━━━━                      🔗 user_id → 👤
🔑 id                              🏷️ category_id → 🏷️ (or NULL)
📝 name (Ăn uống...)              💰 amount (VND)
🎨 icon (🍔, 🚗)                  ⏱️ period_type
🌈 color (#FF6B6B)                 📅 start_date
📅 created_at                      📅 end_date
                                   📅 created_at
```

---

## 📊 STYLE 6: TREE STRUCTURE

```
📦 Personal Expense Management V2
│
├─ 👤 users (Người dùng - Multi-user support)
│  ├─ 🔑 id              → Primary Key
│  ├─ 📝 username        → Unique login name
│  ├─ 📧 email           → Unique email
│  ├─ 🔒 hashed_password → Bcrypt hash
│  ├─ 👤 full_name       → Display name
│  └─ 📅 created_at      → Registration date
│
├─ 🏷️ categories (Danh mục chi tiêu - Global/Shared)
│  ├─ 🔑 id              → Primary Key
│  ├─ 📝 name            → Tên danh mục (UNIQUE)
│  ├─ 🎨 icon            → Emoji (🍔, 🚗, 🎮)
│  ├─ 🌈 color           → Hex code (#FF6B6B)
│  └─ 📅 created_at      → Creation date
│
├─ 💸 expenses (Chi tiêu cá nhân - Per user)
│  ├─ 🔑 id              → Primary Key
│  ├─ 🔗 user_id         → FK → users.id (Owner)
│  ├─ 🔗 category_id     → FK → categories.id
│  ├─ 💰 amount          → Số tiền (VND)
│  ├─ 📅 date            → Ngày chi tiêu
│  ├─ 📝 description     → Mô tả chi tiết
│  ├─ 🔄 is_recurring    → Recurring expense flag
│  ├─ 📅 created_at      → Timestamp tạo
│  └─ 📅 updated_at      → Timestamp cập nhật
│
└─ 💰 budgets (Ngân sách - Per user & category)
   ├─ 🔑 id              → Primary Key
   ├─ 🔗 user_id         → FK → users.id (Owner)
   ├─ 🔗 category_id     → FK → categories.id (NULL = tổng)
   ├─ 💰 amount          → Ngân sách (VND)
   ├─ ⏱️ period_type     → daily/weekly/monthly/yearly
   ├─ 📅 start_date      → Bắt đầu chu kỳ
   ├─ 📅 end_date        → Kết thúc chu kỳ
   └─ 📅 created_at      → Timestamp tạo

RELATIONSHIPS:
├─ users (1:N) → expenses    : Mỗi user có nhiều expenses
├─ users (1:N) → budgets     : Mỗi user có nhiều budgets
├─ categories (1:N) → expenses : Mỗi category có nhiều expenses
└─ categories (1:N) → budgets  : Mỗi category có nhiều budgets
```

---

## 📊 STYLE 7: RELATIONSHIP FOCUS

```
                        ┌────────────────┐
                        │     USERS      │
                        │   (1 User)     │
                        └────┬───────────┘
                             │
                ┌────────────┴────────────┐
                │                         │
         (has many)                 (has many)
                │                         │
                ▼                         ▼
        ┌───────────────┐         ┌──────────────┐
        │   EXPENSES    │         │   BUDGETS    │
        │  (N Records)  │         │ (N Records)  │
        └───────┬───────┘         └──────┬───────┘
                │                        │
         (belongs to)             (belongs to)
                │                        │
                └────────┬───────────────┘
                         │
                         ▼
                ┌─────────────────┐
                │   CATEGORIES    │
                │  (8 Categories) │
                └─────────────────┘

CASCADE RULES:
✓ Delete User     → Delete Expenses & Budgets (CASCADE)
✓ Delete Category → Delete Expenses (CASCADE)
✓ Delete Category → Set NULL on Budgets (SET NULL)
```

---

## 🎯 KEY FEATURES (VERSION 2)

### ✨ NEW FEATURES vs MVP:

1. **Multi-User Support** 👥
   - Multiple users can use the system
   - Each user has their own expenses & budgets
   - Secure authentication (hashed passwords)

2. **Budget Tracking** 💰
   - Set budget limits per category
   - Set total budget (category_id = NULL)
   - Multiple periods: daily/weekly/monthly/yearly
   - Track spending vs budget

3. **Recurring Expenses** 🔄
   - Flag for recurring expenses (bills, subscriptions)
   - Easy to identify monthly costs
   - Better budgeting insights

4. **Enhanced Queries** 📊
   - Budget vs Actual comparison
   - Per-user statistics
   - Recurring expense reports
   - Over-budget alerts

---

## 📋 SAMPLE DATA SCENARIOS

### Scenario 1: User "Sang" - Student
```
User: sang (id=1)

Budgets:
- Total monthly: 10,000,000 VND
- Ăn uống: 3,000,000 VND/month
- Giải trí: 2,000,000 VND/month

Expenses:
- Dec 1: 45,000 VND (Ăn trưa)
- Dec 1: 150,000 VND (Tiền điện - recurring)
- Dec 2: 250,000 VND (Xem phim)

Budget Status:
- Ăn uống: 45,000/3,000,000 (1.5% used)
- Giải trí: 250,000/2,000,000 (12.5% used)
```

### Scenario 2: User "Admin" - Professional
```
User: admin (id=2)

Budgets:
- Total monthly: 20,000,000 VND
- Hóa đơn: 5,000,000 VND/month

Expenses:
- Recurring bills: 4,500,000 VND/month
- Variable expenses: varies

Budget tracking & alerts enabled
```

---

## 🔒 SECURITY FEATURES

```
✓ Password hashing (bcrypt)
✓ User isolation (expenses/budgets per user)
✓ Email validation
✓ Username uniqueness
✓ Data ownership enforcement
```

---

## 📈 STATISTICS CAPABILITIES

```sql
-- Budget vs Actual (Most Important!)
SELECT 
  b.amount AS budget,
  SUM(e.amount) AS spent,
  b.amount - SUM(e.amount) AS remaining
FROM budgets b
LEFT JOIN expenses e ON ...
WHERE b.user_id = 1;

-- Recurring expenses total
SELECT SUM(amount) 
FROM expenses 
WHERE user_id = 1 AND is_recurring = TRUE;

-- Over-budget categories
SELECT category_id 
FROM budgets b
JOIN expenses e ON ...
HAVING SUM(e.amount) > b.amount;
```

---

## ✅ VERSION COMPARISON

| Feature | MVP (2 tables) | Extended (4 tables) |
|---------|----------------|---------------------|
| **Users** | ❌ Single user | ✅ Multi-user |
| **Authentication** | ❌ None | ✅ Login system |
| **Budgets** | ❌ None | ✅ Full support |
| **Recurring** | ❌ None | ✅ Flag support |
| **Period tracking** | ❌ None | ✅ Multiple periods |
| **User isolation** | ❌ None | ✅ Full isolation |
| **Complexity** | ⭐ Simple | ⭐⭐⭐ Medium |
| **Dev time** | 1 week | 2-3 weeks |
| **Production ready** | Demo only | ✅ Yes |

---

## 💡 RECOMMENDATION

**For MVP 2 weeks** → Use VERSION 1 (2 tables)
- ✅ Đủ để demo
- ✅ Nhanh implement
- ✅ Focus vào core features

**For Production** → Use VERSION 2 (4 tables)
- ✅ Scalable
- ✅ Multi-user ready
- ✅ Budget tracking
- ✅ Professional grade

**For Academic Project** → VERSION 2 scores higher!
- ✅ More impressive
- ✅ More complex (better grade)
- ✅ More features to demo
- ✅ Better technical depth

---

Bạn muốn tôi tạo thêm:
1. ✅ SQL script cho Version 2?
2. ✅ SQLAlchemy models cho 4 tables?
3. ✅ Sample queries chi tiết hơn?
4. ✅ Authentication flow diagram?
