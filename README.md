# HỆ THỐNG QUẢN LÝ VÀ TRA CỨU TÀI SẢN - NAM A BANK EDITION

Phần mềm Quản lý và Tra cứu Tài sản chạy trên môi trường cục bộ (Local), được tối ưu hóa giao diện và nhận diện thương hiệu theo Quy chuẩn Thiết kế của Nam A Bank.

## Tính năng chính
1. **Tra cứu & Tìm kiếm**: Hỗ trợ tìm kiếm theo Mã tài sản, Tên tài sản, lọc theo Bộ phận quản lý hoặc Loại công cụ tài sản trong thời gian thực.
2. **Cập nhật Bộ phận quản lý & Bộ phận QL tạm thời**: Dễ dàng chỉnh sửa thông tin điều chuyển bộ phận trực tiếp từ giao diện, lưu trữ dữ liệu vĩnh viễn dưới cơ sở dữ liệu SQLite cục bộ.
3. **Xóa hàng loạt (Bulk Delete)**: Tích chọn nhiều tài sản bằng ô checkbox để xóa đồng thời trong một giao dịch API duy nhất.
4. **Nạp dữ liệu từ Excel (Bulk Import)**: Đọc file Excel cấu trúc tài sản qua thư viện SheetJS ở frontend và đồng bộ lưu trữ trực tiếp xuống SQLite ở backend.
5. **Giao diện đa chế độ (Light & Dark Theme)**:
   - **Chế độ Tối (Mặc định)**: Nền xanh đen tối đặc trưng công nghệ với điểm nhấn vàng nổi bật.
   - **Chế độ Sáng**: Nền xám nhạt hỗ trợ (#EAF4FC), kết hợp văn bản xám đậm (#333333) theo quy chuẩn Nam A Bank.
   - Bộ nhớ đệm `localStorage` tự động ghi nhớ tùy chọn giao diện của người dùng.
6. **Mượt mà & Tối ưu hóa**: Cỡ chữ tiêu đề chuẩn hóa 16px, nội dung bảng và nhập liệu chuẩn hóa 13px gọn gàng, có kẻ lưới ô phân chia rõ ràng như Excel.

## Công nghệ sử dụng
- **Frontend**: HTML5, CSS3 (Vanilla), JavaScript (ES6+), FontAwesome Icons, SheetJS (XLSX).
- **Backend**: Python 3.11+, Flask.
- **Cơ sở dữ liệu**: SQLite3 (Đi kèm trong bộ thư viện chuẩn của Python).

## Hướng dẫn cài đặt và Khởi chạy local

### Bước 1: Clone mã nguồn hoặc tải về máy tính
Đảm bảo máy tính đã cài đặt Python 3 và Git.

### Bước 2: Cài đặt thư viện phụ thuộc
Mở Command Prompt / PowerShell trong thư mục dự án và chạy lệnh:
```bash
pip install -r requirements.txt
```

### Bước 3: Khởi chạy ứng dụng
Chạy tệp server backend chính:
```bash
python app.py
```
Hệ thống sẽ tự động khởi tạo cơ sở dữ liệu `assets.db`, nạp dữ liệu mẫu và mở trình duyệt web mặc định tại địa chỉ: **`http://127.0.0.1:5000`**.

---
*Phát triển bởi đội ngũ Kỹ thuật Nam A Bank.*
