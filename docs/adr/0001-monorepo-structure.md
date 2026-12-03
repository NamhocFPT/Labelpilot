# ADR 0001 – Monorepo frontend / backend / pipeline / docs

- **Trạng thái:** Chấp nhận
- **Ngày:** 2026-12-03

## Bối cảnh

Hệ thống có 3 môi trường chạy khác nhau: trình duyệt (Cloudflare Pages), API CPU (HF Spaces),
GPU theo lô (Colab/Kaggle). Cả ba dùng chung danh sách 8 lớp, mã lỗi và ngưỡng QC.

## Quyết định

- Một repo, mỗi môi trường chạy một thư mục: `frontend/`, `backend/`, `pipeline/`.
- Hằng số dùng chung đặt ở `shared/constants.json`, cả ba đọc trực tiếp — tránh lệch ngưỡng giữa các nơi.
- Cổng A và Cổng D ở backend (cần DB); Cổng B và Cổng C ở pipeline (cần GPU, chạy ngay sau model).
- Pipeline giao tiếp với DB **chỉ qua API** (token riêng), không kết nối Postgres trực tiếp từ Colab.

## Hệ quả

- Deploy độc lập từng phần; CI chạy test riêng cho từng thư mục.
- Thay đổi ngưỡng chỉ sửa một chỗ; cần build lại frontend khi đổi `shared/`.
