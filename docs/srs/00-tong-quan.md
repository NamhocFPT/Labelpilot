# SRS · Tổng quan, role, thuật ngữ, quy ước template

## 📝 CHANGELOG & REVISION HISTORY
| Ngày | Người thực hiện | Tóm tắt thay đổi | Vị trí thay đổi |
| :--- | :--- | :--- | :--- |
| 2026-12-03 | NamhocFPT (yêu cầu) · Claude agent (soạn) | Tách mục 1 (giới thiệu, phạm vi, role, thuật ngữ, tham chiếu) và mục 2 (template FR, quy ước danh sách) từ SRS gốc | Toàn bộ file (mới) |

> Trích **nguyên văn** từ SRS gốc *"Labelpilot – Đặc tả yêu cầu phần mềm (SRS)"* (rev 13, 2026-12-03) — [https://claude.ai/artifact/FNTjUuPP9KpocK86YExA2D](https://claude.ai/artifact/FNTjUuPP9KpocK86YExA2D). Phần nguyên văn bắt đầu từ đường kẻ `---`; không sửa câu chữ, mã lỗi, thông báo UI. Muốn đổi yêu cầu → sửa SRS gốc **và** file này cùng lúc, ghi CHANGELOG (R0-5).
> Bối cảnh chung, trạng thái, ngưỡng và điểm lệch với code: [`../project-context.md`](../project-context.md). Quy ước template FR: [`00-tong-quan.md`](00-tong-quan.md) mục 2.

---

## 1. Giới thiệu
Labelpilot là web tool gán nhãn segmentation giao thông bán tự động (YOLO-World + SAM2) trên BDD100K, có 4 cổng QC và liên kết trực tiếp với CVAT. Tài liệu này đặc tả các yêu cầu cho bản làm trong **3 tuần**; phần mở rộng (mục 5) để sau.

### 1.1 Phạm vi
- **Trong phạm vi:** đăng nhập bằng CVAT, quản lý class, batch và upload, pipeline AI (F02–F08), hàng đợi và editor (F09), review Cổng D, đồng bộ trạng thái job CVAT, dashboard (F11), xuất dataset (F12), tìm kiếm và lọc trên mọi danh sách.
- **Ngoài phạm vi 3 tuần:** học từ lịch sử chỉnh sửa (F10, chỉ lưu dữ liệu), webhook CVAT, gold set ẩn, phân quyền theo từng batch, các nhãn mở rộng ở mục 5.

### 1.2 Role
| Role | Mô tả | Map với role trong organization CVAT |
|---|---|---|
| Admin | Tạo batch, upload, quản lý class, chỉnh ngưỡng QC, gán việc, đồng bộ CVAT, xuất dataset | owner, maintainer |
| Labeler | Gộp annotator và reviewer: sửa mask trong hàng đợi, review ở Cổng D | supervisor, worker |
| Pipeline (hệ thống) | Job GPU gọi API bằng token cố định trong `.env`, không đăng nhập giao diện | – |
Quy tắc chung: một Labeler **không được review object chính mình đã sửa**.

### 1.3 Thuật ngữ
| Thuật ngữ | Nghĩa |
|---|---|
| Batch | Lô ảnh do Admin tạo, có mục tiêu và ngân sách giờ công |
| Object | Một đối tượng cần mask trong ảnh (do AI tìm hoặc người thêm) |
| Luồng (lane) | Kết quả Cổng C: Xanh (tự chấp nhận), Vàng (xem nhanh), Đỏ (sửa kỹ) |
| Cổng A–D | 4 điểm kiểm soát chất lượng: dữ liệu vào, box, mask, review |
| Job CVAT | Đơn vị công việc trong CVAT, có `stage` (annotation, validation, acceptance) và `state` (new, in progress, completed, rejected) |
| PAT | Personal Access Token của CVAT |
| RLE | Định dạng nén mask của COCO |

### 1.4 Tài liệu tham chiếu
- SmartSeg – Function (F01–F12)
- Sơ đồ kiến trúc quy trình gán nhãn M26 (4 giai đoạn, 4 cổng QC)
- CVAT Jobs API (https://docs.cvat.ai/docs/api_sdk/sdk/reference/apis/jobs-api) · CVAT Access Tokens (https://docs.cvat.ai/docs/api_sdk/access_tokens/) · CVAT Webhooks (https://docs.cvat.ai/docs/administration/advanced/webhooks)

## 2. Quy ước template
Mỗi yêu cầu chức năng (FR) viết theo cùng một khung dưới đây. Mã có dạng `FR-<MODULE>-<số>`; yêu cầu phi chức năng dùng `NFR-<số>`, yêu cầu mở rộng dùng `EXT-<số>`.
| Trường | Nội dung |
|---|---|
| Role | Ai thực hiện: Admin, Labeler, Pipeline, Hệ thống |
| Ưu tiên | **Must** (bắt buộc trong 3 tuần) · **Should** (nên có nếu kịp) · **Could** (mở rộng) |
| Nguồn | Chức năng gốc trong SmartSeg (F01–F12) hoặc cổng QC trong sơ đồ M26 |
| Mô tả | Một hai câu: hệ thống phải làm gì |
| Tiền điều kiện | Trạng thái phải có trước khi bắt đầu |
| Luồng chính | Các bước theo thứ tự khi mọi thứ đúng |
| Luồng thay thế (A) | Cách khác hợp lệ để đạt cùng kết quả |
| Ngoại lệ (E) | Lỗi có thể xảy ra và hệ thống phản hồi thế nào |
| Positive (P) | Ca kiểm thử với dữ liệu hợp lệ, kết quả mong đợi |
| Negative (N) | Ca kiểm thử với dữ liệu sai hoặc thiếu quyền, kết quả mong đợi |
| Màn hình & nút | Màn hình, trường nhập, nút bấm, phím tắt |
| Hậu điều kiện | Dữ liệu và trạng thái sau khi xong |
| Tiêu chí chấp nhận | Điều kiện đo được để coi là xong |
Quy ước chung cho mọi màn hình danh sách (áp dụng cho FR-SRCH):
- Bộ lọc và từ khoá được ghi vào URL (`?q=...&status=...`) để chia sẻ link và giữ khi tải lại trang.
- Phân trang 25 / 50 / 100 dòng; mặc định 50.
- Nút **Xoá bộ lọc** luôn hiện khi có ít nhất một bộ lọc.
- Ô tìm kiếm chờ 300 ms sau lần gõ cuối mới gọi API (debounce).
- Không có kết quả → hiện "Không tìm thấy kết quả" kèm nút **Xoá bộ lọc**.
