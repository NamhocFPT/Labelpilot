# SRS · CLS – Quản lý class

## 📝 CHANGELOG & REVISION HISTORY
| Ngày | Người thực hiện | Tóm tắt thay đổi | Vị trí thay đổi |
| :--- | :--- | :--- | :--- |
| 2026-12-03 | NamhocFPT (yêu cầu) · Claude agent (soạn) | Tách module CLS từ SRS gốc; thêm khung "Cho agent" (ánh xạ code, việc còn thiếu, lưu ý cứng) | Toàn bộ file (mới) |

> Trích **nguyên văn** từ SRS gốc *"Labelpilot – Đặc tả yêu cầu phần mềm (SRS)"* (rev 13, 2026-12-03) — [https://claude.ai/artifact/FNTjUuPP9KpocK86YExA2D](https://claude.ai/artifact/FNTjUuPP9KpocK86YExA2D). Phần nguyên văn bắt đầu từ đường kẻ `---`; không sửa câu chữ, mã lỗi, thông báo UI. Muốn đổi yêu cầu → sửa SRS gốc **và** file này cùng lúc, ghi CHANGELOG (R0-5).
> Bối cảnh chung, trạng thái, ngưỡng và điểm lệch với code: [`../project-context.md`](../project-context.md). Quy ước template FR: [`00-tong-quan.md`](00-tong-quan.md) mục 2.

## Cho agent – đọc trước khi làm module này
| | |
| :--- | :--- |
| Tuần | 1 |
| Backend | Chưa có bảng `classes` (tên chuẩn, tên hiển thị, màu, phím tắt, prompt, nhóm cha, loại hình, trạng thái `active/deprecated`, phiên bản taxonomy) và route quản lý. Batch phải lưu phiên bản taxonomy lúc tạo. |
| Pipeline | `pipeline/m26_pipeline/config.py` đang hard-code `DET_PROMPTS` và đọc `classes` từ `shared/constants.json` → phải lấy class active + prompt qua API (G1, G6). |
| Frontend | Chưa có `/settings/classes`. `frontend/src/types.ts` đang lấy `CLASSES` từ `constants.json` → editor/review phải lấy từ API. |
| Lưu ý cứng | **Điểm lệch G1** với CONST-01 của Hiến pháp: phải chốt trước khi code (project-context mục 8). |

Quy trình làm một FR: [`../project-context.md`](../project-context.md) mục 9.

---

### 3.2 Quản lý class (CLS)

#### FR-CLS-01 · Thiết lập danh sách class
- **Role:** Admin · **Ưu tiên:** Must · **Nguồn:** F01
- **Mô tả:** Admin quản lý class cần gán nhãn. Mỗi class có tên chuẩn (khớp BDD100K/CVAT), tên hiển thị tiếng Việt, màu, phím tắt, prompt cho YOLO-World và nhóm cha. Mặc định nạp sẵn 8 class: pedestrian, rider, car, truck, bus, train, motorcycle, bicycle.
- **Tiền điều kiện:** Đăng nhập role Admin.
- **Luồng chính:**
  1. Vào `/settings/classes`.
  2. Bấm **Thêm class**, nhập: tên chuẩn, tên hiển thị, màu, phím tắt (1–9), prompt YOLO-World (có thể nhiều từ), nhóm cha (ví dụ `vehicle`), loại hình (mask / box / polyline).
  3. Bấm **Lưu** → class có trạng thái `active`, phiên bản taxonomy tăng 1.
- **Luồng thay thế:**
  - A1 – Nhập từ CVAT: **Nhập label từ project CVAT** → chọn project → hệ thống tạo class theo label CVAT, giữ màu CVAT.
  - A2 – Class suy ra bằng luật (ví dụ rider): bật ô "Không gửi prompt, suy ra bằng luật".
- **Ngoại lệ:**
  - E1 – Trùng tên chuẩn hoặc phím tắt → báo lỗi tại ô nhập.
  - E2 – Xoá class đã có object → không cho xoá, chỉ cho **Ẩn** (`deprecated`); object cũ giữ nguyên.
- **Positive:** P1 Thêm `traffic light` với prompt "traffic light" → batch mới chạy pipeline có class này.
- **Negative:** N1 Tên chứa ký tự đặc biệt ngoài `a–z`, số, dấu cách, `_` → báo lỗi. N2 Labeler mở trang → 403.
- **Màn hình & nút:** Bảng class (ô màu, tên chuẩn, tên hiển thị, phím tắt, nhóm, số object, trạng thái); ô tìm theo tên; lọc theo nhóm và trạng thái; nút **Thêm class**, **Nhập label từ CVAT**, **Sửa**, **Ẩn/Hiện**.
- **Hậu điều kiện:** Mỗi batch lưu phiên bản taxonomy lúc tạo; đổi class sau đó không ảnh hưởng batch cũ.
- **Tiêu chí chấp nhận:** Pipeline, editor, review và export đều đọc danh sách class từ một nguồn (bảng `classes`), không hard-code.
