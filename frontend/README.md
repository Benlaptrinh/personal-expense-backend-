# Frontend Development Guide

## 🚀 Hot Reload / Auto-Reload

Streamlit có tính năng **hot reload** mặc định - khi bạn sửa code, ứng dụng sẽ tự động reload mà không cần restart server.

### Cách hoạt động:

1. **Tự động reload**: Khi bạn lưu file `.py` trong thư mục `frontend/`, Streamlit sẽ tự động phát hiện và reload ứng dụng
2. **Fast reruns**: Streamlit sẽ chỉ rerun phần code thay đổi, không cần reload toàn bộ app
3. **File watching**: Streamlit theo dõi tất cả file Python trong project

### Cách chạy với Hot Reload:

#### Option 1: Sử dụng script (Recommended)
```bash
./run_frontend.sh
```

#### Option 2: Chạy trực tiếp với Streamlit
```bash
streamlit run frontend/app.py
```

#### Option 3: Với các flags cụ thể
```bash
streamlit run frontend/app.py \
    --server.runOnSave=true \
    --server.fileWatcherType=auto \
    --runner.fastReruns=true
```

### Cấu hình Hot Reload:

File `.streamlit/config.toml` đã được cấu hình với các settings sau:
- `runOnSave = true`: Tự động chạy lại khi file được lưu
- `fileWatcherType = "auto"`: Tự động chọn phương thức watch file tốt nhất
- `fastReruns = true`: Rerun nhanh hơn bằng cách cache

### Lưu ý:

1. **Session State**: Khi hot reload, session state sẽ được giữ nguyên (trừ khi bạn restart server)
2. **Imports**: Nếu bạn thêm import mới, Streamlit sẽ tự động reload
3. **Pages**: Khi sửa file trong `frontend/pages/`, trang đó sẽ tự động reload
4. **Utils**: Khi sửa file trong `frontend/utils/`, tất cả pages sử dụng utils đó sẽ reload

### Troubleshooting:

Nếu hot reload không hoạt động:

1. **Kiểm tra file watcher**: Một số hệ thống file (như NFS) có thể không hỗ trợ file watching tốt
   ```bash
   # Thử dùng polling mode
   streamlit run frontend/app.py --server.fileWatcherType=poll
   ```

2. **Restart server**: Nếu có vấn đề, restart server:
   ```bash
   # Nhấn Ctrl+C để stop, sau đó chạy lại
   streamlit run frontend/app.py
   ```

3. **Clear cache**: Nếu code không update:
   ```bash
   # Xóa cache của Streamlit
   rm -rf ~/.streamlit/cache
   ```

### Development Tips:

- ✅ **Lưu file thường xuyên**: Streamlit sẽ tự động reload khi bạn save
- ✅ **Sử dụng `st.rerun()`**: Nếu cần force reload trong code
- ✅ **Check terminal**: Xem log để biết khi nào reload xảy ra
- ⚠️ **Tránh infinite loops**: Đừng gọi `st.rerun()` trong code mà không có điều kiện
