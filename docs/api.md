# API (FastAPI)

Swagger đầy đủ: `http://localhost:8000/docs` khi chạy dev.

| Method | Path | Giai đoạn | Mô tả |
|---|---|---|---|
| GET | `/health` | – | Kiểm tra sống |
| GET | `/constants` | – | Lớp, mã lỗi, ngưỡng (từ `shared/constants.json`) |
| POST | `/batches` | 1.1 | Tạo batch |
| GET | `/batches` | 1.1 | Danh sách batch |
| POST | `/batches/{id}/images` | 1.2 + Cổng A | Upload ảnh (multipart), trả về số nhận/loại kèm lý do |
| GET | `/pipeline/batches/{id}/images` | 2 | Ảnh đạt Cổng A cho pipeline (header `X-Pipeline-Token`) |
| POST | `/pipeline/suggestions` | 2 → 3 | Pipeline đẩy suggestion + luồng sau Cổng C |
| POST | `/queue/next?user_id&batch_id` | 3.1 | Lấy và khoá object tiếp theo (đỏ → vàng) |
| POST | `/annotations` | 3.1 | Nộp mask; kiểm tra khi nộp, lỗi → 422 |
| POST | `/events` | 3.2 | Ghi thêm thao tác chỉnh sửa |
| POST | `/reviews?reviewer_id` | Cổng D | Đạt / trả lại kèm mã lỗi |
| POST | `/reviews/batches/{id}/verdict` | Cổng D | Nghiệm thu batch tự động |
| GET | `/batches/{id}/export/coco` | 4.1 | Xuất COCO RLE (chỉ batch đã qua Cổng D) |
| GET | `/stats/batches/{id}` | 4.2 | Chỉ số cho dashboard |
