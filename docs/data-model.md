# Mô hình dữ liệu (Postgres · Supabase Singapore)

Định nghĩa: `backend/app/db/models.py`. Migration bằng Alembic (`backend/migrations/`).

| Bảng | Mô tả | Cột chính |
|---|---|---|
| `batches` | Lô ảnh do admin tạo | name, target_note, budget_hours, status |
| `images` | Ảnh BDD100K (file trên R2) | batch_id, r2_key, sha256, width, height, time_of_day, weather, split, gate_a_status, gate_a_reason, embedding_r2_key |
| `gt_objects` | Ground truth BDD100K | image_id, category, bbox, mask_rle |
| `objects` | Object cần gán nhãn | image_id, category, source (detected/recovered/manual), is_small, lane, risk_score, status, locked_by, is_gold |
| `suggestions` | Đầu ra pipeline AI | object_id, bbox, mask_rle, det_score, sam_pred_iou, box_mask_fit, auto_fixed, flags, shard_id |
| `sessions` | Phiên làm việc của người dùng | user_id, role, started_at, ended_at |
| `annotations` | Mask annotator nộp | object_id, session_id, category, mask_rle, clicks, duration_ms |
| `events` | **Chỉ ghi thêm** – mọi thao tác; nguồn tính mọi chỉ số | session_id, object_id, type, payload, ts |
| `qa_reviews` | Kết quả Cổng D | object_id, annotation_id, reviewer_id, lane_at_review, passed, error_code, iou_vs_gold |

## Vòng đời

- `batches.status`: created → ingested → processing → in_review → accepted | returned → exported
- `objects.status`: queued → locked → submitted → accepted | returned; xanh: auto_accepted

## Quy ước

- Mask lưu dạng COCO RLE `{"size": [h, w], "counts": "..."}`.
- `bbox` trong DB và COCO: `[x, y, w, h]`; trong pipeline: xyxy.
- Không UPDATE/DELETE trên `events` (nên chặn bằng quyền DB hoặc trigger).
