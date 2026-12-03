# backend/spec.md — FastAPI (HF Spaces, CPU)

## 📝 CHANGELOG & REVISION HISTORY
| Ngày | Người thực hiện | Tóm tắt thay đổi | Vị trí thay đổi |
| :--- | :--- | :--- | :--- |
| 2026-12-03 | NamhocFPT (yêu cầu) · Claude agent (soạn) | Thêm dòng WORK LOG đính chính hash commit scaffold (lịch sử dựng lại thành chuỗi commit raw) | Mục WORK LOG |
| 2026-12-03 | NamhocFPT (yêu cầu) · Claude agent (soạn) | Sửa số bảng 10→9; cập nhật ghi chú phiên sau với kết quả test đầu tiên; thêm log viết lại README | Mục 2 (Model DB), mục 4, mục 5 |
| 2026-12-03 | NamhocFPT (yêu cầu) · Claude agent (soạn) | Tạo spec.md: Owner, bản đồ trạng thái theo scaffold `e717514`, hợp đồng, WORK LOG | Toàn bộ file (mới) |

> Tuân thủ [`CONSTITUTION.md`](../CONSTITUTION.md) và [`AGENTS.md`](../AGENTS.md). Agent đọc file này **thay cho việc quét lại cấu trúc folder**: Owner → Bản đồ trạng thái → 10 dòng WORK LOG cuối → Ghi chú cho phiên sau.
> Sau mỗi phần hoàn thành: cập nhật Bản đồ trạng thái + **thêm** 1 dòng WORK LOG (R0-4), thêm 1 dòng CHANGELOG (R0-5). WORK LOG chỉ ghi thêm, không sửa dòng cũ.

## 1. Owner
| Phạm vi | Owner | Ghi chú |
| :--- | :--- | :--- |
| `backend/**` | NamhocFPT | Người tạo scaffold. Khi phân công thành viên, tách dòng theo file/route. |

## 2. Bản đồ trạng thái
| Hạng mục | File::hàm | Giai đoạn | Trạng thái | Test |
| :--- | :--- | :--- | :--- | :--- |
| Khởi tạo app, CORS, router | `app/main.py` | — | 🟡 Chờ kiểm định | `tests/test_health.py` |
| Cấu hình + đọc constants | `app/core/config.py::Settings, get_settings, get_constants` | — | 🟡 Chờ kiểm định | `test_constants_has_8_classes` |
| Model DB (9 bảng) | `app/db/models.py` (Batch, Image, GtObject, Object, Suggestion, LabelSession, Annotation, Event, QaReview) | Tất cả | 🟡 Chờ kiểm định | — |
| Session DB | `app/db/session.py::get_db` | — | 🟡 Chờ kiểm định | — |
| Migration Alembic | `migrations/` | — | ⬜ Chưa làm (chưa `alembic init`) | — |
| Schema Pydantic | `app/schemas/__init__.py` (BatchCreate, BatchOut, MaskRLE, AnnotationSubmit, ReviewSubmit, SuggestionIn) | — | 🟡 Chờ kiểm định | — |
| Health / constants | `routes/health.py::health, constants` — `GET /health`, `GET /constants` | — | 🟡 Chờ kiểm định | `test_health` |
| 1.1 Tạo/liệt kê batch | `routes/batches.py::create_batch, list_batches` | 1 | 🟡 Chờ kiểm định | — |
| 1.2 Upload ảnh → Cổng A | `routes/batches.py::upload_images` | 1 | 🚧 Dở — chưa nạp GT vào `gt_objects` | — |
| Cổng A | `services/gate_a.py::check_image, check_gt_label` | 1 | 🟡 Chờ kiểm định | `test_gate_a_*` |
| Pipeline lấy ảnh / đẩy suggestion | `routes/pipeline.py::require_token, images_to_process, push_suggestions` | 2 | 🟡 Chờ kiểm định | — |
| 3.1 Hàng đợi đỏ→vàng, nộp mask | `routes/annotate.py::next_object, submit_annotation` | 3 | 🟡 Chờ kiểm định | — |
| 3.2 Ghi events | `routes/annotate.py::log_events` | 3 | 🟡 Chờ kiểm định | — |
| Kiểm tra khi nộp (không phải cổng) | `services/submit_validation.py::validate_submission` | 3 | 🟡 Chờ kiểm định | `test_submit_validation` |
| Cổng D: review + nghiệm thu | `routes/review.py::submit_review, batch_acceptance` | 3 | 🚧 Dở — chưa đẩy `tighten_green` về Cổng C | — |
| Cổng D: logic | `services/gate_d.py::should_sample, passes, batch_verdict` | 3 | 🟡 Chờ kiểm định | `test_gate_d_*` |
| 4.1 Export COCO | `routes/export.py::export_coco` + `services/coco_export.py::build_coco` | 4 | 🚧 Dở — chưa gom annotation cuối/suggestion xanh | — |
| 4.2 Thống kê batch | `routes/export.py::batch_stats` | 4 | 🚧 Dở — chưa có mIoU, time saved, tỷ lệ trả lại | — |
| Kho R2 | `services/storage.py::r2_client, image_key, embedding_key, put_bytes, presigned_get` | 1–3 | 🟡 Chờ kiểm định | — |
| Xác thực annotator/reviewer | — | 3 | ⬜ Chưa làm | — |

## 3. Hợp đồng và bất biến (không tự đổi)
- Endpoint pipeline bắt buộc header `X-Pipeline-Token` (SEC-02).
- Hàng đợi: `red` trước `yellow`; `green` không vào hàng đợi annotator.
- Export COCO chỉ cho batch đã qua Cổng D (ARCH-03). Mask dạng RLE (ARCH-04).
- Đổi bảng/cột thì phải có migration Alembic + cập nhật `docs/data-model.md` (ARCH-05). Đổi endpoint thì cập nhật `docs/api.md` + `frontend/src/api/client.ts` (ARCH-06).
- Ngưỡng và lớp đọc qua `get_constants()`, không hard-code (CONST-01).

## 4. Ghi chú cho phiên sau
- Các mục 🚧 ở trên tương ứng đúng với các `TODO` trong code (`batches.py:55`, `export.py:17`, `export.py:39`, `review.py:42`).
- Kết quả test đầu tiên (2026-12-03, Linux, Py 3.11): `ruff` sạch, `pytest -q` 8 passed. Các test này chạy được trên CPU, không cần DB.
- `Settings` đọc `env_file=".env"` theo thư mục đang chạy, nên khi chạy từ `backend/` cần có `backend/.env`.

## 5. WORK LOG
| Ngày | Người yêu cầu | Thực hiện bởi | Hành động | Phạm vi (file::hàm) | Kiểm định | Được phép bởi | Ghi chú cho phiên sau |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 2026-12-03 | NamhocFPT | Human: NamhocFPT | Tạo scaffold backend (commit `e717514`) | `backend/**` | Chưa ghi kết quả test | — | Xem mục 2 |
| 2026-12-03 | NamhocFPT | Claude agent | Tạo `backend/spec.md` (bản đồ trạng thái + WORK LOG) | `backend/spec.md` | Đối chiếu tên hàm/route với code bằng grep | — | Không sửa code |
| 2026-12-03 | NamhocFPT | Claude agent | Viết lại `backend/README.md` theo chuẩn DOC-02 (cài thư viện, `.env`, chạy, test, deploy) | `backend/README.md` | Chạy trên bản sao, Linux, Python 3.11: `pip install -e ".[dev]"` OK, `ruff check .` sạch, `pytest -q` 8 passed | — | Lệnh PowerShell chưa chạy thử trên Windows. Backend đọc `backend/.env`, không đọc `.env` gốc |
| 2026-12-03 | NamhocFPT | Claude agent | Đính chính: lịch sử git dựng lại thành 7 commit raw theo `docs/git-workflow.md` mục 4; hash `e717514` ở các dòng trên không còn trên GitHub | — | — | — | Tra commit thật bằng `git log --oneline -- backend/` |
