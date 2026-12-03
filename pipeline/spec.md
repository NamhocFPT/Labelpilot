# pipeline/spec.md — Xử lý AI theo lô (Colab/Kaggle GPU)

## 📝 CHANGELOG & REVISION HISTORY
| Ngày | Người thực hiện | Tóm tắt thay đổi | Vị trí thay đổi |
| :--- | :--- | :--- | :--- |
| 2026-12-03 | NamhocFPT (yêu cầu) · Claude agent (soạn) | Thêm dòng WORK LOG đính chính hash commit scaffold (lịch sử dựng lại thành chuỗi commit raw) | Mục WORK LOG |
| 2026-12-03 | NamhocFPT (yêu cầu) · Claude agent (soạn) | Ghi kết quả test CPU đầu tiên; thêm log viết lại README | Mục 4, mục 5 |
| 2026-12-03 | NamhocFPT (yêu cầu) · Claude agent (soạn) | Tạo spec.md: Owner, bản đồ trạng thái theo scaffold `e717514`, hợp đồng, WORK LOG | Toàn bộ file (mới) |

> Tuân thủ [`CONSTITUTION.md`](../CONSTITUTION.md) và [`AGENTS.md`](../AGENTS.md). Agent đọc file này **thay cho việc quét lại cấu trúc folder**: Owner → Bản đồ trạng thái → 10 dòng WORK LOG cuối → Ghi chú cho phiên sau.
> Sau mỗi phần hoàn thành: cập nhật Bản đồ trạng thái + **thêm** 1 dòng WORK LOG (R0-4), thêm 1 dòng CHANGELOG (R0-5). WORK LOG chỉ ghi thêm, không sửa dòng cũ.

## 1. Owner
| Phạm vi | Owner | Ghi chú |
| :--- | :--- | :--- |
| `pipeline/**` | NamhocFPT | Người tạo scaffold. Khi phân công, tách theo bước (detect/recover/gate_b/segment/gate_c). |

## 2. Bản đồ trạng thái
| Hạng mục | File::hàm | Bước | Trạng thái | Test |
| :--- | :--- | :--- | :--- | :--- |
| Cấu hình + constants | `m26_pipeline/config.py` | — | 🟡 Chờ kiểm định | — |
| Kiểu dữ liệu | `types.py::Box, MaskResult` | — | 🟡 Chờ kiểm định | gián tiếp |
| Hình học | `geometry.py::iou_xyxy, nms, mask_bbox` | — | 🟡 Chờ kiểm định | gián tiếp |
| 2.1 YOLO-World + luật rider | `detect.py::load_model, detect, infer_riders` | 2.1 | 🟡 Chờ kiểm định | `test_rider_rule` |
| 2.2 Tìm lại object sót | `recover.py::gamma, tiles, recover` | 2.2 | 🟡 Chờ kiểm định | — |
| 2.3 Vật thể nhỏ | `small_objects.py::mark_small, crop_around, to_crop_coords` | 2.3 | 🟡 Chờ kiểm định | `test_small_flag` |
| Cổng B | `gate_b.py::run, valid, _nms_with_log, _crop_ok` | B | 🟡 Chờ kiểm định | `test_gate_b_*` |
| 2.4 SAM2 mask + embedding | `segment.py::load_predictor, set_image, predict, segment` | 2.4 | 🚧 Dở — vật nhỏ chưa set_image trên vùng crop phóng to | — |
| Cổng C (C1→C2→C3) | `gate_c.py::c1_check, c2_autofix, c3_route, run` | C | 🟡 Chờ kiểm định | `test_gate_c_*` |
| Chia shard / resume | `shard.py::make_shards, is_done, mark_done` | — | 🟡 Chờ kiểm định | — |
| Entrypoint | `run_batch.py::process_image, main, encode_rle` | — | 🚧 Dở — chưa upload embedding lên R2, chưa log `rep.dropped` | — |
| Tải ảnh từ R2 | `run_batch.py::load_image` | — | 🚧 `NotImplementedError` | — |
| Notebook Colab/Kaggle, xuất decoder ONNX, phân tích 4.2 | `notebooks/` | 2, 4 | ⬜ Chưa làm | — |

## 3. Hợp đồng và bất biến (không tự đổi)
- **Không** kết nối Postgres; chỉ gọi API backend với `X-Pipeline-Token` (ARCH-02, SEC-02).
- Object `source=recovered` không bao giờ vào luồng `green` (ARCH-03).
- Embedding fp16 lưu tại `embeddings/{image_id}.npy` trên R2 (ARCH-04).
- Ngưỡng đọc qua `config.py` từ `shared/constants.json` (CONST-01). Chỉ hiệu chỉnh trên **val**, không dùng nhãn test (DATA-02).
- Test trong `tests/` phải chạy được trên CPU, không cần GPU hay model thật (ENG-02).

## 4. Ghi chú cho phiên sau
- Các mục 🚧 tương ứng với `TODO` ở `run_batch.py:29,31,67` và `segment.py:39`.
- Kết quả test CPU đầu tiên (2026-12-03, Linux, Py 3.11): `ruff` sạch, `pytest -q` 9 passed.
- `--state` nên đặt trên Google Drive để resume shard khi runtime bị ngắt.

## 5. WORK LOG
| Ngày | Người yêu cầu | Thực hiện bởi | Hành động | Phạm vi (file::hàm) | Kiểm định | Được phép bởi | Ghi chú cho phiên sau |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 2026-12-03 | NamhocFPT | Human: NamhocFPT | Tạo scaffold pipeline (commit `e717514`) | `pipeline/**` | Chưa ghi kết quả test | — | Xem mục 2 |
| 2026-12-03 | NamhocFPT | Claude agent | Tạo `pipeline/spec.md` | `pipeline/spec.md` | Đối chiếu tên hàm với code bằng grep | — | Không sửa code |
| 2026-12-03 | NamhocFPT | Claude agent | Viết lại `pipeline/README.md` theo chuẩn DOC-02 (cài local CPU + Colab GPU, Secrets, chạy batch, test) | `pipeline/README.md` | Chạy trên bản sao, Linux, Python 3.11: `pip install -e ".[dev]"` OK, `ruff check .` sạch, `pytest -q` 9 passed. Phần GPU chưa kiểm chứng | — | Lệnh Colab ghi `(chưa kiểm chứng)`; `run_batch.load_image` vẫn chưa làm |
| 2026-12-03 | NamhocFPT | Claude agent | Đính chính: lịch sử git dựng lại thành 7 commit raw theo `docs/git-workflow.md` mục 4; hash `e717514` ở các dòng trên không còn trên GitHub | — | — | — | Tra commit thật bằng `git log --oneline -- pipeline/` |
