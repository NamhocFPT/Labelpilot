# SRS · ANN – Hàng đợi và chỉnh sửa

## 📝 CHANGELOG & REVISION HISTORY
| Ngày | Người thực hiện | Tóm tắt thay đổi | Vị trí thay đổi |
| :--- | :--- | :--- | :--- |
| 2026-12-03 | NamhocFPT (yêu cầu) · Claude agent (soạn) | Tách module ANN từ SRS gốc; thêm khung "Cho agent" (ánh xạ code, việc còn thiếu, lưu ý cứng) | Toàn bộ file (mới) |

> Trích **nguyên văn** từ SRS gốc *"Labelpilot – Đặc tả yêu cầu phần mềm (SRS)"* (rev 13, 2026-12-03) — [https://claude.ai/artifact/FNTjUuPP9KpocK86YExA2D](https://claude.ai/artifact/FNTjUuPP9KpocK86YExA2D). Phần nguyên văn bắt đầu từ đường kẻ `---`; không sửa câu chữ, mã lỗi, thông báo UI. Muốn đổi yêu cầu → sửa SRS gốc **và** file này cùng lúc, ghi CHANGELOG (R0-5).
> Bối cảnh chung, trạng thái, ngưỡng và điểm lệch với code: [`../project-context.md`](../project-context.md). Quy ước template FR: [`00-tong-quan.md`](00-tong-quan.md) mục 2.

## Cho agent – đọc trước khi làm module này
| | |
| :--- | :--- |
| Tuần | 2 |
| Backend | Có khung: `routes/annotate.py` (`next_object` đã dùng `with_for_update(skip_locked=True)`, `submit_annotation`, `log_events`), `services/submit_validation.py`. Thiếu: thứ tự **bị trả lại → Đỏ → Vàng**, tự nhả khoá sau 30 phút, Bỏ qua + lý do, lưu nháp, thêm/xoá (soft-delete `deleted`)/đổi class. |
| Frontend | Có khung: `pages/annotator/AnnotatePage.tsx`, `sam2/decoder.ts`. Thiếu: `MaskCanvas`, toolbar, phím tắt theo SRS, chế độ WASM khi không có WebGPU, chế độ vẽ tay khi thiếu embedding, so sánh trước/sau (C). |
| Lưu ý cứng | Mỗi thao tác ghi 1 dòng `events` (Clicks/Object). Lỗi nộp hiện cạnh nút, **không popup**. Object xoá chỉ đánh dấu, không xoá khỏi DB. |

Quy trình làm một FR: [`../project-context.md`](../project-context.md) mục 9.

---

### 3.6 Hàng đợi và chỉnh sửa (ANN)

#### FR-ANN-01 · Hàng đợi và khoá object
- **Role:** Labeler · **Ưu tiên:** Must · **Nguồn:** Sơ đồ M26 bước 3.1
- **Mô tả:** Labeler bấm lấy việc, hệ thống giao object kế tiếp theo thứ tự: bị trả lại → Đỏ → Vàng, trong cùng luồng thì điểm rủi ro cao trước. Object được khoá cho người đó 30 phút.
- **Tiền điều kiện:** Batch `in_review`; Labeler được giao batch.
- **Luồng chính:**
  1. `/queue` → chọn batch → **Bắt đầu**.
  2. Hệ thống khoá object kế tiếp (`locked`), mở editor.
  3. Nộp xong → tự mở object kế tiếp.
- **Luồng thay thế:** A1 – **Bỏ qua**: nhả khoá, object về cuối luồng của nó, ghi lý do (chọn từ danh sách). A2 – Mở thẳng một object từ danh sách Object (nếu chưa bị người khác khoá).
- **Ngoại lệ:** E1 – Hết hàng đợi → "Không còn object cần sửa trong batch này" + nút **Về danh sách batch**. E2 – Khoá quá 30 phút không thao tác → tự nhả, lưu nháp.
- **Positive:** P1 Hai Labeler bấm cùng lúc → nhận 2 object khác nhau.
- **Negative:** N1 Mở object đang bị người khác khoá → chỉ xem, banner "Đang được <tên> sửa".
- **Màn hình & nút:** Trang `/queue`: thẻ batch được giao (số Đỏ / Vàng / bị trả lại còn lại), nút **Bắt đầu**; trong editor: **Bỏ qua**, bộ đếm thời gian.
- **Tiêu chí chấp nhận:** Không có 2 người cùng giữ 1 object (khoá ở DB, `SELECT … FOR UPDATE SKIP LOCKED`).

#### FR-ANN-02 · Editor chỉnh mask
- **Role:** Labeler · **Ưu tiên:** Must · **Nguồn:** F09
- **Mô tả:** Editor hiển thị ảnh, box, mask, class; cho zoom/pan; click dương/âm để decoder SAM2 trên trình duyệt tạo lại mask; kéo box; bút tô/tẩy; vẽ polygon khi AI không xử lý được; so sánh trước/sau tự sửa.
- **Tiền điều kiện:** Object đang khoá cho người dùng; embedding ảnh có trên R2.
- **Luồng chính:**
  1. Editor tải ảnh, embedding và decoder ONNX (lần đầu), hiện mask gợi ý.
  2. Click trái = điểm dương, click phải = điểm âm → mask mới hiện ngay.
  3. Dùng bút (B) / tẩy (E) / kéo box nếu cần.
  4. **Chấp nhận** (A) nếu gợi ý đã đúng, hoặc **Nộp bản sửa** (Enter).
- **Luồng thay thế:** A1 – Không có WebGPU → chạy WASM, banner "Chế độ chậm". A2 – Thiếu embedding → tắt click SAM2, chỉ cho bút/tẩy/polygon. A3 – **So sánh**: bật thanh trượt giữa mask trước và sau tự sửa (C).
- **Ngoại lệ:** E1 – Decoder lỗi → giữ mask hiện tại, báo "Không tạo được mask, thử lại hoặc vẽ tay".
- **Positive:** P1 Thêm 1 điểm dương vào chân người đi bộ → mask phủ thêm chân. P2 Ctrl+Z hoàn tác đúng thứ tự.
- **Negative:** N1 Click ngoài ảnh → bỏ qua, không ghi event.
- **Màn hình & nút:** Header (batch, ID object, class, badge luồng, điểm rủi ro, đồng hồ); toolbar trái (Chọn, Điểm dương, Điểm âm, Box, Bút, Tẩy, Polygon, Undo, Redo); canvas; panel phải (danh sách object trong ảnh, Tín hiệu AI); footer (**Bỏ qua**, **Chấp nhận**, **Nộp bản sửa**). Phím tắt: 1–9 đổi class, B, E, Q (làm mờ object khác), Ctrl+Z, Ctrl+Shift+Z, Ctrl+S lưu nháp, ? bảng phím tắt.
- **Hậu điều kiện:** Mỗi thao tác ghi 1 dòng vào `events` (loại, toạ độ, thời điểm).
- **Tiêu chí chấp nhận:** Mask mới hiện ≤ 100 ms với WebGPU, ≤ 500 ms với WASM; số click được đếm đúng cho chỉ số Clicks/Object.

#### FR-ANN-03 · Nộp và kiểm tra khi nộp
- **Role:** Labeler · **Ưu tiên:** Must · **Nguồn:** F09, kiểm tra đầu vào API
- **Mô tả:** API kiểm tra mask không rỗng, đúng kích thước ảnh, class hợp lệ trước khi nhận. Lỗi thì chặn nộp, không mất mask.
- **Luồng chính:** **Nộp bản sửa** → API kiểm tra → lưu `annotations` → object `submitted` → mở object kế tiếp.
- **Luồng thay thế:** A1 – **Lưu nháp** (Ctrl+S): lưu không kiểm tra, object vẫn khoá.
- **Ngoại lệ:** E1 – Mất mạng khi nộp → giữ mask, nút **Thử lại**.
- **Positive:** P1 Mask hợp lệ → lưu, chuyển object kế tiếp dưới 1 giây.
- **Negative:** N1 Mask rỗng → "Mask rỗng – tô lại vùng object rồi nộp". N2 Mask sai kích thước → "Mask không khớp kích thước ảnh". N3 Class bị ẩn → "Class không còn hiệu lực, chọn class khác".
- **Màn hình & nút:** Lỗi hiện ngay cạnh nút **Nộp bản sửa**, không dùng popup.
- **Tiêu chí chấp nhận:** 0 annotation rỗng hoặc sai kích thước trong DB.

#### FR-ANN-04 · Thêm, xoá object và đổi class
- **Role:** Labeler · **Ưu tiên:** Must · **Nguồn:** F09
- **Mô tả:** Thêm object AI bỏ sót (`source = manual`), xoá object nhận nhầm, đổi class của object.
- **Luồng chính:** **Thêm object** (N) → kéo box → SAM2 tạo mask → chọn class → nộp. Xoá: chọn object → **Xoá** (Del) → chọn lý do (nhận nhầm / trùng / không thuộc class nào).
- **Ngoại lệ:** E1 – Xoá object đã được review Đạt → hỏi xác nhận.
- **Positive:** P1 Thêm 1 xe đạp bị sót → object mới có nguồn manual, vào hàng chờ review.
- **Negative:** N1 Xoá không chọn lý do → nút xác nhận bị khoá.
- **Màn hình & nút:** Nút **Thêm object**, **Xoá**, dropdown class trong panel object.
- **Tiêu chí chấp nhận:** Object xoá chỉ đánh dấu `deleted`, không xoá khỏi DB (giữ cho F10, F11).
