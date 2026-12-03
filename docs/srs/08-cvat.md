# SRS · CVAT – Tích hợp CVAT

## 📝 CHANGELOG & REVISION HISTORY
| Ngày | Người thực hiện | Tóm tắt thay đổi | Vị trí thay đổi |
| :--- | :--- | :--- | :--- |
| 2026-12-03 | NamhocFPT (yêu cầu) · Claude agent (soạn) | Tách module CVAT từ SRS gốc; thêm khung "Cho agent" (ánh xạ code, việc còn thiếu, lưu ý cứng) | Toàn bộ file (mới) |

> Trích **nguyên văn** từ SRS gốc *"Labelpilot – Đặc tả yêu cầu phần mềm (SRS)"* (rev 13, 2026-12-03) — [https://claude.ai/artifact/FNTjUuPP9KpocK86YExA2D](https://claude.ai/artifact/FNTjUuPP9KpocK86YExA2D). Phần nguyên văn bắt đầu từ đường kẻ `---`; không sửa câu chữ, mã lỗi, thông báo UI. Muốn đổi yêu cầu → sửa SRS gốc **và** file này cùng lúc, ghi CHANGELOG (R0-5).
> Bối cảnh chung, trạng thái, ngưỡng và điểm lệch với code: [`../project-context.md`](../project-context.md). Quy ước template FR: [`00-tong-quan.md`](00-tong-quan.md) mục 2.

## Cho agent – đọc trước khi làm module này
| | |
| :--- | :--- |
| Tuần | FR-CVAT-01, 02: tuần 2 · FR-CVAT-03: tuần 3 · FR-CVAT-04, 05: Should |
| Backend | Chưa có. Cần client CVAT dùng chung với AUTH (token người dùng đã mã hoá), bảng `cvat_links`, `cvat_sync_log`, cột liên kết job. |
| Lưu ý cứng | Trạng thái job dùng **đúng** `stage`/`state` của CVAT theo bảng map đầu mục 3.8; trạng thái cấp object chỉ lưu trong Labelpilot. Không bao giờ ghi đè annotation người vẽ trong CVAT (chỉ Gộp thêm / Bỏ qua). Lỗi 1 job không chặn job khác (NFR-09). Mọi lệnh gọi CVAT có 1 dòng nhật ký. |

Quy trình làm một FR: [`../project-context.md`](../project-context.md) mục 9.

---

### 3.8 Tích hợp CVAT (CVAT)
Trạng thái cấp job dùng đúng `stage` và `state` của CVAT; trạng thái cấp object (luồng, khoá, mã lỗi) chỉ lưu trong Labelpilot. Bảng map dùng chung cho FR-CVAT-03:
| Trạng thái Labelpilot | stage CVAT | state CVAT | Khi nào chuyển |
|---|---|---|---|
| Chưa gán nhãn | annotation | new | Job được liên kết, chưa chạy pipeline |
| AI đã xử lý, đang sửa | annotation | in progress | Đẩy kết quả AI vào job (FR-CVAT-02) |
| Đã gán nhãn | validation | new | Mọi object của job đã nộp hoặc `auto_accepted` |
| Đang review | validation | in progress | Reviewer mở object đầu tiên của job |
| Bị trả lại | validation | rejected | Nghiệm thu batch không đạt |
| Đã duyệt | acceptance | completed | Nghiệm thu batch đạt |

#### FR-CVAT-01 · Liên kết project/task CVAT và phạm vi đồng bộ
- **Role:** Admin · **Ưu tiên:** Must · **Nguồn:** Yêu cầu bổ sung
- **Mô tả:** Admin liên kết batch với một project hoặc task CVAT và chọn phạm vi job được đồng bộ: (1) đang chỉnh sửa, (2) đã chỉnh sửa, (3) chỉ job đã duyệt để đưa vào dataset.
- **Tiền điều kiện:** Admin đã đăng nhập bằng CVAT, có quyền trên project đó.
- **Luồng chính:**
  1. Trang batch → **Đồng bộ CVAT** → **Liên kết**.
  2. Chọn project → chọn task (có ô tìm theo tên).
  3. Chọn phạm vi đồng bộ: **Đang chỉnh sửa** (annotation + in progress) · **Đã chỉnh sửa** (state = completed) · **Chỉ job đã duyệt** (acceptance + completed).
  4. **Lưu** → hệ thống lấy danh sách job theo bộ lọc, hiện trong tab Job CVAT.
- **Luồng thay thế:** A1 – Tạo task CVAT mới từ batch: **Tạo task trên CVAT** → tạo task với label theo class của batch, upload ảnh, chia job theo số ảnh/job (mặc định 50).
- **Ngoại lệ:** E1 – Label CVAT không khớp class Labelpilot → bảng đối chiếu, Admin map tay hoặc **Tạo class còn thiếu**. E2 – Không có quyền trên project → "Tài khoản CVAT không có quyền trên project này".
- **Positive:** P1 Liên kết task có 4 job, phạm vi "Đang chỉnh sửa" → hiện 2 job đang in progress.
- **Negative:** N1 Liên kết task đã liên kết với batch khác → chặn, chỉ ra batch đó.
- **Màn hình & nút:** Modal liên kết (dropdown Project, Task, radio Phạm vi), tab **Job CVAT** (bảng: ID job, task, stage, state, assignee, số frame, cập nhật lúc, link **Mở trong CVAT**), nút **Đồng bộ ngay**.
- **Hậu điều kiện:** Bảng `cvat_links` lưu batch ↔ project/task, phạm vi, lần đồng bộ cuối.
- **Tiêu chí chấp nhận:** Danh sách job khớp với bộ lọc `stage`/`state` trên CVAT tại thời điểm đồng bộ.

#### FR-CVAT-02 · Đẩy kết quả AI vào job CVAT
- **Role:** Admin (kích hoạt), Hệ thống · **Ưu tiên:** Must · **Nguồn:** Yêu cầu bổ sung, F12
- **Mô tả:** Sau Cổng C, đẩy box và mask vào job CVAT tương ứng; luồng (green/yellow/red), nguồn (detected/recovered/manual) và điểm rủi ro gửi kèm thành attribute của shape.
- **Tiền điều kiện:** Batch đã liên kết (FR-CVAT-01); pipeline xong.
- **Luồng chính:** **Đẩy kết quả AI lên CVAT** → chọn job (mặc định tất cả trong phạm vi) → hệ thống gửi annotation từng job → job chuyển annotation / in progress → báo số job thành công.
- **Luồng thay thế:** A1 – Job đã có annotation do người vẽ → hỏi **Gộp thêm** (giữ shape cũ) hay **Bỏ qua job này**; không có lựa chọn ghi đè.
- **Ngoại lệ:** E1 – CVAT trả lỗi cho 1 job → các job khác vẫn chạy, job lỗi ghi nhật ký, nút **Thử lại job lỗi**. E2 – Job đang in progress với người khác được giao trong CVAT → bỏ qua, ghi lý do `job_busy`.
- **Positive:** P1 Đẩy 4 job → mở CVAT thấy mask kèm attribute `lane`.
- **Negative:** N1 Đẩy 2 lần liên tiếp → lần 2 không tạo shape trùng (so theo ID object Labelpilot lưu trong attribute).
- **Màn hình & nút:** Nút **Đẩy kết quả AI lên CVAT**, hộp chọn job, thanh tiến độ, bảng kết quả theo job.
- **Tiêu chí chấp nhận:** Mask mở trong CVAT trùng khớp pixel với mask trong Labelpilot.

#### FR-CVAT-03 · Đổi trạng thái job theo CVAT
- **Role:** Hệ thống (tự động), Admin (đổi tay) · **Ưu tiên:** Must · **Nguồn:** Yêu cầu bổ sung
- **Mô tả:** Khi trạng thái công việc trong Labelpilot thay đổi, hệ thống cập nhật `stage`/`state` của job CVAT theo bảng map ở đầu mục 3.8.
- **Luồng chính:** Sự kiện (ví dụ object cuối cùng của job được nộp) → tính trạng thái job mới → `PATCH /api/jobs/{id}` → ghi nhật ký.
- **Luồng thay thế:** A1 – Admin đổi tay: tab Job CVAT → dropdown **Stage** / **State** → **Lưu**.
- **Ngoại lệ:** E1 – Trạng thái trên CVAT đã bị người khác đổi khác với Labelpilot → không ghi đè, đánh dấu job `out_of_sync`, hiện nút **Lấy theo CVAT** / **Ghi theo Labelpilot**.
- **Positive:** P1 Nghiệm thu batch đạt → mọi job chuyển acceptance / completed, task CVAT hiện completed.
- **Negative:** N1 Labeler đổi tay stage → không có dropdown (chỉ Admin).
- **Màn hình & nút:** Cột Stage, State dạng dropdown (Admin); badge **Lệch trạng thái**; nút **Lấy theo CVAT**, **Ghi theo Labelpilot**.
- **Tiêu chí chấp nhận:** Mọi lần đổi trạng thái có 1 dòng nhật ký (trước, sau, ai, lúc nào).

#### FR-CVAT-04 · Kéo annotation đã sửa từ CVAT về
- **Role:** Admin · **Ưu tiên:** Should · **Nguồn:** F10, F11
- **Mô tả:** Lấy annotation của các job trong phạm vi về Labelpilot để so với mask AI và tính chỉ số, kể cả khi người dùng sửa trực tiếp trong CVAT.
- **Luồng chính:** **Kéo annotation từ CVAT** → chọn job → hệ thống tải annotation, khớp shape với object theo ID trong attribute → lưu bản sửa vào `annotations` với nguồn `cvat`.
- **Luồng thay thế:** A1 – Shape không có ID Labelpilot (người vẽ mới trong CVAT) → tạo object `manual`.
- **Ngoại lệ:** E1 – Shape dạng polygon → chuyển sang mask RLE trước khi lưu.
- **Positive:** P1 Sửa 3 mask trong CVAT → sau khi kéo, 3 object có bản sửa nguồn `cvat`.
- **Negative:** N1 Kéo job không thuộc batch → 422.
- **Màn hình & nút:** Nút **Kéo annotation từ CVAT**, hộp chọn job, báo cáo (số cập nhật, số object mới, số lỗi).
- **Tiêu chí chấp nhận:** Chỉ số Clicks/Object của bản sửa nguồn `cvat` để trống, không tính 0.

#### FR-CVAT-05 · Nhật ký đồng bộ
- **Role:** Admin · **Ưu tiên:** Should · **Nguồn:** Yêu cầu bổ sung
- **Mô tả:** Mọi lệnh gọi CVAT (đẩy, kéo, đổi trạng thái) ghi vào `cvat_sync_log`: job, hướng, kết quả, mã lỗi, thời gian.
- **Luồng chính:** Tab **Nhật ký đồng bộ** → bảng có tìm kiếm và lọc theo mục 3.4.
- **Luồng thay thế:** A1 – Dòng lỗi có nút **Thử lại**.
- **Positive:** P1 Đổi trạng thái thành công → 1 dòng `success`.
- **Negative:** N1 Labeler mở tab → không thấy tab.
- **Màn hình & nút:** Bảng nhật ký, bộ lọc, **Thử lại**, **Tải CSV**.
- **Tiêu chí chấp nhận:** Không có lệnh gọi CVAT nào thiếu dòng nhật ký.
