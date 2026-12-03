# SRS · EXP – Xuất dữ liệu

## 📝 CHANGELOG & REVISION HISTORY
| Ngày | Người thực hiện | Tóm tắt thay đổi | Vị trí thay đổi |
| :--- | :--- | :--- | :--- |
| 2026-12-03 | NamhocFPT (yêu cầu) · Claude agent (soạn) | Tách module EXP từ SRS gốc; thêm khung "Cho agent" (ánh xạ code, việc còn thiếu, lưu ý cứng) | Toàn bộ file (mới) |

> Trích **nguyên văn** từ SRS gốc *"Labelpilot – Đặc tả yêu cầu phần mềm (SRS)"* (rev 13, 2026-12-03) — [https://claude.ai/artifact/FNTjUuPP9KpocK86YExA2D](https://claude.ai/artifact/FNTjUuPP9KpocK86YExA2D). Phần nguyên văn bắt đầu từ đường kẻ `---`; không sửa câu chữ, mã lỗi, thông báo UI. Muốn đổi yêu cầu → sửa SRS gốc **và** file này cùng lúc, ghi CHANGELOG (R0-5).
> Bối cảnh chung, trạng thái, ngưỡng và điểm lệch với code: [`../project-context.md`](../project-context.md). Quy ước template FR: [`00-tong-quan.md`](00-tong-quan.md) mục 2.

## Cho agent – đọc trước khi làm module này
| | |
| :--- | :--- |
| Tuần | FR-EXP-01: tuần 3 · FR-EXP-02: Should |
| Backend | Khung `routes/export.py::export_coco` + `services/coco_export.py::build_coco` (chưa gom annotation cuối). Thiếu: định dạng **YOLO-Seg**, đóng gói ZIP + `report.json` + `classes.json`, link tải hết hạn 24 giờ, lịch sử xuất, trạng thái batch `exported`. |
| Lưu ý cứng | Chỉ batch `accepted` mới xuất được. COCO phải hợp lệ theo `pycocotools` và import được vào CVAT (NFR-10). |

Quy trình làm một FR: [`../project-context.md`](../project-context.md) mục 9.

---

### 3.10 Xuất dữ liệu (EXP)

#### FR-EXP-01 · Xuất dataset
- **Role:** Admin · **Ưu tiên:** Must · **Nguồn:** F12, sơ đồ M26 bước 4.1
- **Mô tả:** Xuất ảnh và nhãn của batch đã nghiệm thu theo COCO (mask RLE, mở được trong CVAT) hoặc YOLO Segmentation, đóng gói ZIP kèm báo cáo chất lượng.
- **Tiền điều kiện:** Batch `accepted`.
- **Luồng chính:**
  1. Trang batch → **Xuất** → chọn định dạng (COCO / YOLO-Seg), tập (train/val/test), có kèm ảnh hay không.
  2. Hệ thống kiểm tra lại class, box, mask → đóng gói ZIP (ảnh, file nhãn, `report.json`, `classes.json` với phiên bản taxonomy).
  3. Xong → nút **Tải xuống** (link hết hạn sau 24 giờ); batch chuyển `exported`.
- **Luồng thay thế:** A1 – Xuất chỉ nhãn (không ảnh) để import vào task CVAT có sẵn.
- **Ngoại lệ:** E1 – Có object không hợp lệ → liệt kê, cho **Bỏ qua object lỗi và xuất** hoặc **Huỷ**.
- **Positive:** P1 File COCO import vào CVAT không lỗi, mask trùng khớp.
- **Negative:** N1 Batch chưa nghiệm thu → nút Xuất bị khoá, tooltip "Chỉ xuất batch đã qua Cổng D".
- **Màn hình & nút:** Modal xuất (định dạng, tập, kèm ảnh), thanh tiến độ, **Tải xuống**, lịch sử các lần xuất.
- **Tiêu chí chấp nhận:** File COCO hợp lệ theo `pycocotools`; số object khớp số object `accepted`.

#### FR-EXP-02 · Đẩy dataset đã duyệt vào CVAT
- **Role:** Admin · **Ưu tiên:** Should · **Nguồn:** Yêu cầu bổ sung
- **Mô tả:** Với job ở phạm vi "Chỉ job đã duyệt", ghi bản nhãn cuối cùng vào job CVAT và chuyển job sang acceptance / completed, để CVAT giữ bản dataset chuẩn.
- **Luồng chính:** **Đẩy dataset vào CVAT** → chọn job → ghi annotation cuối → đổi trạng thái (FR-CVAT-03).
- **Ngoại lệ:** E1 – Job đang được sửa trên CVAT → bỏ qua, ghi `job_busy`.
- **Positive:** P1 Sau khi đẩy, export COCO từ CVAT cho kết quả giống file Labelpilot xuất.
- **Negative:** N1 Đẩy job chưa duyệt → chặn.
- **Màn hình & nút:** Nút **Đẩy dataset vào CVAT**, hộp chọn job, bảng kết quả.
- **Tiêu chí chấp nhận:** Số shape trên CVAT bằng số object `accepted` của job.
