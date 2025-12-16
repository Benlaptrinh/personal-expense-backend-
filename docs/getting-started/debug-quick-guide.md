# Debug Quick Guide (Local)

Hướng dẫn nhanh để team member có thể pull code và chạy debug/local dev.

## 1. Clone repo

```bash
git clone <YOUR_REPO_URL>
cd personal-expense-backend  # hoặc tên folder repo của bạn
```

> Thay `<YOUR_REPO_URL>` bằng URL Git repo nội bộ của dự án.

## 2. Chuẩn bị file môi trường

```bash
cp src/.env.example src/.env
# Sau đó chỉnh sửa giá trị phù hợp môi trường local
```

## 3. Start backend bằng Docker

Yêu cầu:
- Đã cài **Docker Desktop** (macOS) hoặc Docker Engine + Docker Compose.

Từ thư mục gốc project:

```bash
docker compose up -d
```

- API sẽ chạy tại: `http://localhost:8000`
- Swagger UI: `http://localhost:8000/docs`

Để stop services:

```bash
docker compose down
```

## 4. Cài đặt `uv` (nếu chưa có)

Kiểm tra nhanh:

```bash
uv --version
```

Nếu báo "command not found" thì cài bằng 1 trong các cách sau:

### Cách 1: Cài qua `pip` (đơn giản, đủ dùng dev)

```bash
pip install uv
```

### Cách 2: Dùng hướng dẫn chính thức (khuyến nghị khi cần hiệu năng cao)

Tham khảo thêm tại tài liệu cài đặt chi tiết của dự án hoặc docs `uv`.

Sau khi cài xong, ở thư mục gốc project chạy:

```bash
uv sync
```

Lệnh này sẽ đọc `pyproject.toml` + `uv.lock` và cài toàn bộ dependency Python.

## 5. Start frontend bằng `uv`

Frontend là ứng dụng Streamlit trong thư mục `frontend/`.

### Option 1 – Dùng script có sẵn (dễ nhất)

Từ thư mục gốc project:

```bash
./run_frontend.sh
```

- Streamlit sẽ chạy tại: `http://localhost:8501`
- Hot reload đã được cấu hình sẵn (`.streamlit/config.toml`)

### Option 2 – Chạy trực tiếp qua `uv`

Nếu muốn chạy bằng `uv` (thay vì gọi `streamlit` trực tiếp):

```bash
uv run streamlit run frontend/app.py
```

Hoặc kèm flag cụ thể:

```bash
uv run streamlit run frontend/app.py \
    --server.runOnSave=true \
    --server.fileWatcherType=auto \
    --runner.fastReruns=true
```

## 6. Quy trình nhanh cho member mới

1. **Clone repo** → `git clone ... && cd ...`
2. **Copy env** → `cp src/.env.example src/.env` và chỉnh sửa.
3. **Start Docker** → `docker compose up -d` (backend + DB + Redis).
4. **Cài `uv` nếu chưa có** → `pip install uv` rồi `uv sync`.
5. **Start frontend** → `./run_frontend.sh` hoặc `uv run streamlit run frontend/app.py`.

Sau các bước trên, bạn có:
- Backend chạy ở `http://localhost:8000`
- Frontend (UI) chạy ở `http://localhost:8501`
- Có thể bắt đầu debug, log, breakpoints trong IDE theo nhu cầu.