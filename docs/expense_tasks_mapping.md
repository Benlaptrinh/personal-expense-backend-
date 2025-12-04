## Mapping kiến trúc Expense App ↔ `expense_mvp_tasks.csv`

- **Setup & Database**
  - `database_v2.sql`, models `Category`, `Expense`, `Budget` (`src/app/models/expense.py`) ↔ T001, T003.
- **Backend core**
  - Pydantic schemas (`src/app/schemas/category.py`) ↔ T004, T005.
  - CRUD (`src/app/crud/crud_expense.py`) + endpoints (`src/app/api/v1/expenses.py`) ↔ T007, T008, T012–T015 (phần thống kê cơ bản).
- **Frontend**
  - Streamlit skeleton (`frontend/app.py`, `frontend/pages/*.py`) ↔ T016–T022.
- **Integration**
  - API client (`frontend/utils/api_client.py`) ↔ I001.


