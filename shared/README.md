# shared/ — Hằng số dùng chung

## 📝 CHANGELOG & REVISION HISTORY
| Ngày | Người thực hiện | Tóm tắt thay đổi | Vị trí thay đổi |
| :--- | :--- | :--- | :--- |
| 2026-12-03 | NamhocFPT (yêu cầu) · Claude agent (soạn) | Tạo README theo chuẩn DOC-05 (chức năng + cấu trúc) | Toàn bộ file (mới) |

## 1. Chức năng

`constants.json` là **nguồn duy nhất** (CONST-01) cho 8 lớp BDD100K, luồng `green/yellow/red`, mã lỗi review, tỷ lệ lấy mẫu review và các ngưỡng QC. Cả ba phần cùng đọc file này:
- `backend/app/core/config.py::get_constants()`
- `frontend/src/types.ts` (import qua alias `@shared`)
- `pipeline/m26_pipeline/config.py`

Folder này không cần cài đặt hay chạy gì. Sửa file này xong phải chạy lại test backend và pipeline, đồng thời build lại frontend.

## 3. Cấu trúc

```
shared/
├── constants.json   # hằng số dùng chung (ý nghĩa từng khoá: xem spec.md mục 2)
├── README.md
└── spec.md          # danh mục khoá, nơi dùng, quy tắc đổi giá trị, WORK LOG
```
