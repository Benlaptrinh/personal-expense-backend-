# Demo Video Script (5-7 phút)

## 📋 Checklist trước khi record

- [ ] Backend running (`docker compose up`)
- [ ] Frontend running (`./run_frontend.sh`)
- [ ] Sample data đã generate (100 expenses)
  ```bash
  python -m src.scripts.generate_sample_data --count 100 --months 6 --user-id 1
  ```
- [ ] Test user đã login
- [ ] Trình duyệt fullscreen
- [ ] Mic test
- [ ] Screen recording software ready

## 🎬 Script (7 phút)

### 1. Intro (30 giây)
**Screen:** Homepage
**Script:**
> "Xin chào! Hôm nay tôi sẽ demo ứng dụng Personal Expense Manager - 
> một ứng dụng quản lý chi tiêu cá nhân được xây dựng bằng FastAPI và Streamlit.
> Ứng dụng giúp theo dõi chi tiêu, phân tích thống kê và quản lý ngân sách."

### 2. Dashboard Overview (1 phút)
**Screen:** Homepage
**Actions:**
- Chỉ vào quick stats cards
- Scroll xuống charts
- Highlight recent expenses

**Script:**
> "Trên trang chủ, chúng ta có overview về chi tiêu.
> Tổng chi tiêu all-time là X triệu đồng, tháng này là Y.
> Biểu đồ tròn cho thấy phân bổ chi tiêu theo danh mục,
> và line chart hiển thị xu hướng 7 ngày qua."

### 3. Add Expense (1.5 phút)
**Screen:** Add Expense page
**Actions:**
- Fill form: Amount=50000, Category=Ăn uống, Date=today, Description="Ăn trưa"
- Submit form
- Show success message

**Script:**
> "Để thêm khoản chi mới, vào trang Add Expense.
> Nhập số tiền, chọn danh mục, ngày, và mô tả.
> Form có validation - số tiền phải > 0, ngày không được ở tương lai.
> Submit và khoản chi được lưu thành công."

### 4. View & Edit Expenses (1.5 phút)
**Screen:** View Expenses page
**Actions:**
- Show filter by date range
- Filter by category
- Select expense to edit
- Update amount
- Show updated expense

**Script:**
> "Trang View Expenses hiển thị tất cả chi tiêu với filters.
> Có thể lọc theo khoảng thời gian, theo danh mục.
> Click Edit để sửa, Update thành công.
> Click Delete để xóa với confirmation dialog."

### 5. Statistics Dashboard (1.5 phút)
**Screen:** Statistics page
**Actions:**
- Show pie chart
- Show bar chart
- Show monthly report
- Highlight insights

**Script:**
> "Statistics Dashboard cung cấp nhiều biểu đồ phân tích.
> Pie chart cho thấy category nào chi nhiều nhất.
> Bar chart so sánh các tháng.
> Monthly report tổng hợp chi tiết."

### 6. Import/Export (1 phút)
**Screen:** Import/Export page
**Actions:**
- Click Export CSV
- Open CSV file
- Upload CSV
- Show import success

**Script:**
> "Ứng dụng hỗ trợ import/export CSV và Excel.
> Export để backup hoặc phân tích trong Excel.
> Import để nhanh chóng thêm nhiều chi tiêu."

### 7. Exception Handling Demo (30 giây)
**Screen:** Add Expense
**Actions:**
- Try to add expense với amount = 0 → Show error
- Try future date → Show error

**Script:**
> "Ứng dụng có đầy đủ exception handling.
> Nhập số tiền 0 - báo lỗi.
> Chọn ngày tương lai - báo lỗi validation."

### 8. Outro (30 giây)
**Screen:** Homepage
**Script:**
> "Tóm lại, ứng dụng có đầy đủ CRUD operations,
> statistics, visualization, import/export.
> Cảm ơn đã xem demo!"

## 🎥 Recording Tips

1. **Chuẩn bị:**
   - Close unnecessary tabs/apps
   - Hide personal info
   - Prepare sample data
   - Script sẵn Vietnamese text

2. **Recording:**
   - Use OBS hoặc Loom
   - 1080p resolution
   - 30fps minimum
   - Record audio separately if needed

3. **Post-production:**
   - Cut mistakes
   - Add text overlays for key points
   - Add background music (optional)
   - Export as MP4

## 🚨 Backup Plan

Nếu live demo fail:
- [ ] Có pre-recorded video backup
- [ ] Screenshots của tất cả features
- [ ] Sample data CSV để show

## 📝 Testing Checklist

Trước khi demo, đảm bảo các tests đã pass:

```bash
# Run unit tests
pytest tests/test_crud_expense.py -v

# Run integration tests
pytest tests/test_api_integration.py -v

# Run all tests
pytest tests/ -v
```

## 🔧 Setup Commands

```bash
# 1. Start backend
docker compose up -d

# 2. Generate sample data
python -m src.scripts.generate_sample_data --count 100 --months 6 --user-id 1

# 3. Start frontend
./run_frontend.sh

# 4. Verify backend is running
curl http://localhost:8000/api/v1/health

# 5. Verify frontend is running
# Open http://localhost:8501 in browser
```

