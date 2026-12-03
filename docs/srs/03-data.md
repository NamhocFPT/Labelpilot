# SRS · DATA – Batch và dữ liệu

## 📝 CHANGELOG & REVISION HISTORY
| Ngày | Người thực hiện | Tóm tắt thay đổi | Vị trí thay đổi |
| :--- | :--- | :--- | :--- |
| 2026-12-03 | NamhocFPT (yêu cầu) · Claude agent (soạn) | Tách module DATA từ SRS gốc; thêm khung "Cho agent" (ánh xạ code, việc còn thiếu, lưu ý cứng) | Toàn bộ file (mới) |

> Trích **nguyên văn** từ SRS gốc *"Labelpilot – Đặc tả yêu cầu phần mềm (SRS)"* (rev 13, 2026-12-03) — [https://claude.ai/artifact/FNTjUuPP9KpocK86YExA2D](https://claude.ai/artifact/FNTjUuPP9KpocK86YExA2D). Phần nguyên văn bắt đầu từ đường kẻ `---`; không sửa câu chữ, mã lỗi, thông báo UI. Muốn đổi yêu cầu → sửa SRS gốc **và** file này cùng lúc, ghi CHANGELOG (R0-5).
> Bối cảnh chung, trạng thái, ngưỡng và điểm lệch với code: [`../project-context.md`](../project-context.md). Quy ước template FR: [`00-tong-quan.md`](00-tong-quan.md) mục 2.

## Cho agent – đọc trước khi làm module này
| | |
| :--- | :--- |
| Tuần | 1 |
| Backend | Có khung: `routes/batches.py` (`create_batch`, `list_batches`, `upload_images`), `services/gate_a.py`, `services/storage.py`, model `Batch`, `Image`, `GtObject`. Thiếu: ZIP, nạp GT vào `gt_objects`, báo cáo Cổng A + CSV, nhân bản batch, nhập từ CVAT task, trạng thái batch đầy đủ. |
| Lệch mã lý do Cổng A | Code: `unreadable_image`, `wrong_size_{w}x{h}`, `test_leak_into_calibration`. SRS: `unsupported_format`, `wrong_size`, `duplicate_hash`, `test_leak` → **dùng đúng mã của SRS** (G5). |
| Frontend | `pages/admin/BatchesPage.tsx` (khung). Thiếu trang `/batches/:id` với tab Tổng quan/Ảnh/Object/Review, trình xem ảnh (D/F). |
| Lưu ý cứng | Ảnh tập test không bao giờ lọt vào batch hiệu chỉnh (DATA-02 Hiến pháp). Giới hạn 20 MB/ảnh, 2 GB/ZIP, kích thước 1280×720. |

Quy trình làm một FR: [`../project-context.md`](../project-context.md) mục 9.

---

### 3.3 Batch và dữ liệu (DATA)

#### FR-DATA-01 · Tạo batch
- **Role:** Admin · **Ưu tiên:** Must · **Nguồn:** Sơ đồ M26 bước 1.1
- **Mô tả:** Admin tạo lô ảnh với tên, mục tiêu cải thiện, ngân sách giờ công và tập class áp dụng.
- **Tiền điều kiện:** Có ít nhất 1 class `active`.
- **Luồng chính:**
  1. `/batches` → **Tạo batch**.
  2. Nhập tên (bắt buộc, ≤ 100 ký tự), mục tiêu (ví dụ "người đi bộ nhỏ lúc chạng vạng"), giờ công, chọn class (mặc định tất cả class active), tập dữ liệu (train / val / test).
  3. **Tạo** → batch ở trạng thái `created`, mở trang chi tiết batch.
- **Luồng thay thế:** A1 – **Nhân bản batch**: copy cấu hình batch cũ, không copy ảnh.
- **Ngoại lệ:** E1 – Trùng tên batch → "Tên batch đã tồn tại".
- **Positive:** P1 Tạo batch "Night-pedestrian-01" với 3 class → có trong danh sách, trạng thái `created`.
- **Negative:** N1 Tên rỗng → nút Tạo bị khoá. N2 Giờ công âm → báo lỗi.
- **Màn hình & nút:** Modal "Tạo batch": các ô trên, nút **Tạo** / **Huỷ**.
- **Tiêu chí chấp nhận:** Batch mới hiện ở đầu danh sách trong 1 giây.

#### FR-DATA-02 · Upload ảnh và Cổng A
- **Role:** Admin · **Ưu tiên:** Must · **Nguồn:** F01, Cổng A
- **Mô tả:** Upload 1 ảnh, nhiều ảnh hoặc file ZIP (kèm file nhãn BDD100K tuỳ chọn). Mỗi ảnh qua Cổng A: đọc được, đúng kích thước, không trùng hash, nhãn đọc được, ảnh tập test không lẫn vào tập hiệu chỉnh.
- **Tiền điều kiện:** Batch ở trạng thái `created` hoặc `ingested`.
- **Luồng chính:**
  1. Trang chi tiết batch → **Upload** → kéo thả hoặc chọn file (.jpg, .png, .zip).
  2. Chọn tập (train / val / test), metadata mặc định (ngày/đêm, thời tiết) nếu file nhãn không có.
  3. **Bắt đầu upload** → thanh tiến độ theo file.
  4. Xong → bảng **Báo cáo Cổng A**: số ảnh nhận, số ảnh loại, lý do từng ảnh loại.
  5. Batch chuyển `ingested`.
- **Luồng thay thế:** A1 – Upload từ CVAT task: **Nhập từ CVAT** → chọn task → tải ảnh và annotation hiện có. A2 – Upload tiếp vào batch đã có ảnh: chỉ thêm ảnh mới, ảnh trùng bị loại.
- **Ngoại lệ:** E1 – Mất mạng giữa chừng → file chưa xong đánh dấu lỗi, nút **Thử lại file lỗi**. E2 – ZIP hỏng → "Không giải nén được file".
- **Positive:** P1 ZIP 100 ảnh 1280×720 → nhận 100. P2 ZIP có 2 ảnh trùng → nhận 98, loại 2 với lý do `duplicate_hash`.
- **Negative:** N1 File .gif → loại `unsupported_format`. N2 Ảnh 640×480 → loại `wrong_size`. N3 Ảnh tập test upload vào batch hiệu chỉnh → loại `test_leak`. N4 File > 20 MB/ảnh hoặc ZIP > 2 GB → chặn trước khi upload.
- **Màn hình & nút:** Vùng kéo thả, danh sách file với trạng thái (chờ / đang tải / xong / lỗi), nút **Bắt đầu upload**, **Huỷ**, **Thử lại file lỗi**; bảng Báo cáo Cổng A có nút **Tải CSV lý do loại**.
- **Hậu điều kiện:** Ảnh đạt lên R2, metadata vào `images`, ground truth vào `gt_objects`; ảnh loại vẫn có bản ghi với `gate_a_status = reject`.
- **Tiêu chí chấp nhận:** 100% ảnh lỗi/trùng trong bộ test bị loại đúng lý do; không ảnh tập test nào lọt vào batch hiệu chỉnh.

#### FR-DATA-03 · Xem chi tiết batch và ảnh
- **Role:** Admin, Labeler (chỉ xem) · **Ưu tiên:** Must · **Nguồn:** F01
- **Mô tả:** Trang chi tiết batch hiện thông tin chung, tiến độ theo luồng và lưới ảnh; bấm ảnh mở trình xem với box, mask, class.
- **Luồng chính:** `/batches/:id` → tab **Tổng quan** (trạng thái, số ảnh, số object theo luồng Xanh/Vàng/Đỏ, % hoàn thành) và tab **Ảnh** (lưới thumbnail có badge số object và luồng cao nhất) → bấm ảnh → trình xem.
- **Luồng thay thế:** A1 – Bật/tắt lớp hiển thị: box, mask, ground truth (chỉ Admin).
- **Ngoại lệ:** E1 – Ảnh chưa tải được từ R2 → khung xám + **Tải lại**.
- **Positive:** P1 Batch 500 ảnh → lưới tải trang đầu dưới 2 giây.
- **Negative:** N1 Labeler bật lớp ground truth → không có nút này.
- **Màn hình & nút:** Header batch (tên, trạng thái, nút **Chạy pipeline**, **Đồng bộ CVAT**, **Xuất**); tab Tổng quan, Ảnh, Object, Review; trình xem có **Ảnh trước / Ảnh sau** (phím D / F như CVAT).
- **Tiêu chí chấp nhận:** Số liệu tiến độ khớp truy vấn DB tại thời điểm tải trang.
