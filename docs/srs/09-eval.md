# SRS · EVAL – Đánh giá và dashboard

## 📝 CHANGELOG & REVISION HISTORY
| Ngày | Người thực hiện | Tóm tắt thay đổi | Vị trí thay đổi |
| :--- | :--- | :--- | :--- |
| 2026-12-03 | NamhocFPT (yêu cầu) · Claude agent (soạn) | Tách module EVAL từ SRS gốc; thêm khung "Cho agent" (ánh xạ code, việc còn thiếu, lưu ý cứng) | Toàn bộ file (mới) |

> Trích **nguyên văn** từ SRS gốc *"Labelpilot – Đặc tả yêu cầu phần mềm (SRS)"* (rev 13, 2026-12-03) — [https://claude.ai/artifact/FNTjUuPP9KpocK86YExA2D](https://claude.ai/artifact/FNTjUuPP9KpocK86YExA2D). Phần nguyên văn bắt đầu từ đường kẻ `---`; không sửa câu chữ, mã lỗi, thông báo UI. Muốn đổi yêu cầu → sửa SRS gốc **và** file này cùng lúc, ghi CHANGELOG (R0-5).
> Bối cảnh chung, trạng thái, ngưỡng và điểm lệch với code: [`../project-context.md`](../project-context.md). Quy ước template FR: [`00-tong-quan.md`](00-tong-quan.md) mục 2.

## Cho agent – đọc trước khi làm module này
| | |
| :--- | :--- |
| Tuần | FR-EVAL-01: tuần 3 · FR-EVAL-02, 03: Should |
| Backend | Khung `routes/export.py::batch_stats` (chưa có mIoU, time saved, tỷ lệ trả lại). Bảng `events` phải **chỉ ghi thêm** ở mức DB (NFR-07) – hiện chưa có ràng buộc. |
| Frontend | Khung `pages/dashboard/DashboardPage.tsx`. |
| Lưu ý cứng | Ground truth chỉ dùng để tính, Labeler gọi API GT → 403. Dưới 30 object đã review → "Chưa đủ dữ liệu". Phần học máy F10 **ngoài phạm vi**, chỉ lưu dữ liệu. |

Quy trình làm một FR: [`../project-context.md`](../project-context.md) mục 9.

---

### 3.9 Đánh giá và dashboard (EVAL)

#### FR-EVAL-01 · Dashboard chỉ số
- **Role:** Admin, Labeler (chỉ xem) · **Ưu tiên:** Must · **Nguồn:** F11, sơ đồ M26 bước 4.2
- **Mô tả:** Dashboard theo batch và toàn hệ thống: mIoU, Clicks/Object, Time Saved, Object Recall, Small Object IoU, Auto-Correction Success Rate, QC Precision/Recall, tỷ lệ tự chấp nhận, tỷ lệ lỗi luồng Xanh, tỷ lệ trả lại. Ground truth chỉ dùng để tính, không hiện cho Labeler.
- **Tiền điều kiện:** Batch có tập val với ground truth.
- **Luồng chính:** `/dashboard` → chọn batch (hoặc **Tất cả**) → hàng thẻ KPI → biểu đồ: phân bố luồng theo batch, lỗi theo điều kiện ảnh (ngày/đêm, thời tiết), lỗi theo class, mã lỗi trả lại.
- **Luồng thay thế:** A1 – Bấm vào một số liệu → mở danh sách Object đã lọc sẵn (FR-SRCH-01 A2).
- **Ngoại lệ:** E1 – Chưa đủ dữ liệu (dưới 30 object đã review) → thẻ hiện "Chưa đủ dữ liệu" thay vì số.
- **Positive:** P1 Batch đã nghiệm thu → đủ 10 chỉ số.
- **Negative:** N1 Labeler gọi API lấy ground truth → 403.
- **Màn hình & nút:** Bộ chọn batch, bộ chọn khoảng ngày, thẻ KPI (giá trị, chênh lệch so với baseline), biểu đồ, nút **Tải báo cáo (PDF/CSV)**.
- **Tiêu chí chấp nhận:** Mọi chỉ số tính lại được từ `events`, `annotations`, `qa_reviews` (có script kiểm tra).

#### FR-EVAL-02 · So sánh phương pháp V0–V3
- **Role:** Admin · **Ưu tiên:** Should · **Nguồn:** F11
- **Mô tả:** Chạy cùng tập đánh giá qua 4 cấu hình: V0 thủ công (baseline CVAT), V1 SAM2 với box/point do người cho, V2 YOLO-World + SAM2 nguyên bản, V3 có các cải tiến F03, F05–F08. Hiện bảng và biểu đồ so sánh.
- **Luồng chính:** **Tạo thí nghiệm** → chọn tập đánh giá → chọn các cấu hình → pipeline chạy từng cấu hình (V2 tắt F03, F05–F07) → nhập thời gian V0 từ CVAT → bảng so sánh.
- **Ngoại lệ:** E1 – Thiếu số liệu V0 → cột V0 để trống, ghi chú "Chưa nhập baseline".
- **Positive:** P1 Bảng có đủ 4 cột với cùng tập ảnh.
- **Negative:** N1 Chọn tập không có ground truth → chặn.
- **Màn hình & nút:** Danh sách thí nghiệm, **Tạo thí nghiệm**, bảng so sánh, **Xuất bảng**.
- **Tiêu chí chấp nhận:** Các cấu hình dùng đúng cùng danh sách ảnh (kiểm tra bằng hash).

#### FR-EVAL-03 · Lưu lịch sử chỉnh sửa (dữ liệu cho F10)
- **Role:** Hệ thống · **Ưu tiên:** Should · **Nguồn:** F10
- **Mô tả:** Lưu mask trước/sau, loại lỗi, class, kích thước object, điều kiện ảnh, toạ độ click, phương pháp sửa. Phần học (Decision Tree, Random Forest) để ngoài phạm vi 3 tuần.
- **Luồng chính:** Mỗi lần nộp hoặc tự sửa → ghi bản ghi vào `events` (chỉ ghi thêm) và `annotations`.
- **Positive:** P1 Xuất CSV lịch sử có đủ các cột trên.
- **Negative:** N1 Lệnh UPDATE/DELETE trên `events` → DB từ chối.
- **Màn hình & nút:** Không có màn hình riêng; nút **Xuất lịch sử chỉnh sửa (CSV)** trong dashboard (Admin).
- **Tiêu chí chấp nhận:** Dựng lại được toàn bộ chuỗi thao tác của một object từ `events`.
