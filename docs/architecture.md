# Kiến trúc – Dự án M26

SAM2 Assisted Segmentation trên BDD100K · từ web app đến dataset đầu ra · 4 cổng QC
(3 tự động, 1 do người) đặt tại các điểm chuyển giao.

```mermaid
flowchart TD
  subgraph G1[Giai đoạn 1 · Web app và nạp dữ liệu]
    A11[1.1 Admin tạo batch] --> A12[1.2 Upload ảnh BDD100K → R2 + Postgres]
    A12 --> GA{{Cổng A · dữ liệu vào}}
  end
  subgraph G2[Giai đoạn 2 · Xử lý ảnh bằng AI – Colab/Kaggle GPU]
    B21[2.1 YOLO-World] --> B22[2.2 Tìm lại object bị sót] --> B23[2.3 Vật thể nhỏ]
    B23 --> GB{{Cổng B · box}}
    GB --> B24[2.4 SAM2 mask + embedding fp16]
    B24 --> GC{{Cổng C · C1 kiểm tra → C2 tự sửa → C3 điểm rủi ro}}
  end
  subgraph G3[Giai đoạn 3 · Con người trên web app]
    C31[3.1 Annotator sửa – hàng đợi đỏ → vàng] --> GD{{Cổng D · review theo rủi ro + nghiệm thu}}
    GD --> C32[3.2 events / annotations / qa_reviews]
  end
  subgraph G4[Giai đoạn 4 · Đầu ra và đánh giá]
    D41[4.1 Xuất COCO RLE → CVAT] --> D42[4.2 Báo cáo / dashboard]
  end
  GA --> B21
  GC -- xanh --> GD
  GC -- vàng/đỏ --> C31
  GD -- trả lại kèm mã lỗi --> C31
  GD -- đạt --> D41
  GD -. lỗi mask xanh > 5% → siết ngưỡng .-> GC
  D42 -. mask đã sửa → fine-tune .-> B21
  D42 -. phân tích lỗi → chọn batch tiếp .-> A11
```

## Thành phần hạ tầng ↔ thư mục

| Thành phần | Dịch vụ | Vai trò | Giai đoạn | Thư mục |
|---|---|---|---|---|
| Web app | React, Cloudflare Pages | Admin, annotator, reviewer, dashboard; decoder SAM2 trên trình duyệt | 1, 3, 4 | `frontend/` |
| API | FastAPI trên HF Spaces (CPU) | Hàng đợi, khoá object, nhận mask và log, Cổng A, kiểm tra khi nộp, Cổng D, export, thống kê | 1, 3, 4 | `backend/` |
| Xử lý AI theo lô | Colab / Kaggle (GPU) | YOLO-World, SAM2, Cổng B, Cổng C; chia shard | 2 | `pipeline/` |
| Kho file | Cloudflare R2 | Ảnh, embedding SAM2, model ONNX | 1, 2, 3 | `backend/app/services/storage.py` |
| CSDL | Postgres (Supabase, Singapore) | xem [data-model.md](data-model.md) | Tất cả | `backend/app/db/` |
| Đối chứng | CVAT | Baseline vẽ tay; mở file COCO xuất ra | 4 | – |

## Luồng dữ liệu giữa các thành phần

1. Frontend → API: tạo batch, upload ảnh. API chạy Cổng A, lưu ảnh lên R2, metadata vào `images`.
2. Pipeline GPU → API (`X-Pipeline-Token`): lấy danh sách ảnh đạt Cổng A, xử lý theo shard,
   đẩy `suggestions` + luồng xanh/vàng/đỏ. Embedding fp16 lên R2.
3. Frontend (annotator) → API: lấy object tiếp theo (đỏ trước), tải embedding + decoder ONNX từ R2,
   sửa mask tại chỗ, nộp mask → API kiểm tra khi nộp, ghi `annotations` + `events`.
4. Frontend (reviewer) → API: review theo mẫu, ghi `qa_reviews`; nghiệm thu batch tự động.
5. API export COCO (chỉ batch đã qua Cổng D) → mở trong CVAT.

## Hai vòng phản hồi

- **Tự điều chỉnh:** Cổng D đo tỷ lệ lỗi mask xanh; > 5% → siết ngưỡng xanh ở Cổng C; thấp ổn định → giảm tỷ lệ lấy mẫu.
- **Cải thiện:** mask đã sửa dùng để hiệu chỉnh/fine-tune (Giai đoạn 2); phân tích lỗi theo điều kiện ảnh để chọn batch tiếp theo (Giai đoạn 1).
