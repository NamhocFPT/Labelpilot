# SRS · SRCH – Tìm kiếm, lọc và sắp xếp

## 📝 CHANGELOG & REVISION HISTORY
| Ngày | Người thực hiện | Tóm tắt thay đổi | Vị trí thay đổi |
| :--- | :--- | :--- | :--- |
| 2026-12-03 | NamhocFPT (yêu cầu) · Claude agent (soạn) | Tách module SRCH từ SRS gốc; thêm khung "Cho agent" (ánh xạ code, việc còn thiếu, lưu ý cứng) | Toàn bộ file (mới) |

> Trích **nguyên văn** từ SRS gốc *"Labelpilot – Đặc tả yêu cầu phần mềm (SRS)"* (rev 13, 2026-12-03) — [https://claude.ai/artifact/FNTjUuPP9KpocK86YExA2D](https://claude.ai/artifact/FNTjUuPP9KpocK86YExA2D). Phần nguyên văn bắt đầu từ đường kẻ `---`; không sửa câu chữ, mã lỗi, thông báo UI. Muốn đổi yêu cầu → sửa SRS gốc **và** file này cùng lúc, ghi CHANGELOG (R0-5).
> Bối cảnh chung, trạng thái, ngưỡng và điểm lệch với code: [`../project-context.md`](../project-context.md). Quy ước template FR: [`00-tong-quan.md`](00-tong-quan.md) mục 2.

## Cho agent – đọc trước khi làm module này
| | |
| :--- | :--- |
| Tuần | 3 (FR-SRCH-01 Must), FR-SRCH-02 Should |
| Backend | Chưa có. Mọi endpoint danh sách lọc/sắp xếp/phân trang **phía server**, cùng một kiểu tham số (`q`, các bộ lọc, `sort`, `page`, `page_size` ∈ {25, 50, 100}, mặc định 50). Labeler chỉ thấy batch được giao (403 nếu sửa URL). |
| Frontend | Chưa có. Một bộ component dùng chung (ô tìm có debounce 300 ms, panel bộ lọc, chip, Xoá bộ lọc, trạng thái rỗng, phân trang) trong `frontend/src/components/`; trạng thái lọc ghi vào URL. |
| Lưu ý cứng | Quy ước danh sách ở `00-tong-quan.md` mục 2 áp dụng cho **mọi** màn hình danh sách. ≤ 1 giây với 10.000 object (NFR-02). |

Quy trình làm một FR: [`../project-context.md`](../project-context.md) mục 9.

---

### 3.4 Tìm kiếm, lọc và sắp xếp (SRCH)
Áp dụng quy ước danh sách ở mục 2. Bảng dưới liệt kê trường tìm và bộ lọc cho từng danh sách.
| Danh sách | Tìm theo (ô tìm kiếm) | Bộ lọc | Sắp xếp mặc định |
|---|---|---|---|
| Batch | Tên, mục tiêu | Trạng thái batch, người tạo, khoảng ngày tạo, class, có liên kết CVAT | Mới tạo trước |
| Ảnh trong batch | Tên file, ID ảnh | Tập (train/val/test), ngày/đêm, thời tiết, kết quả Cổng A, có object Đỏ, số object (khoảng), trạng thái ảnh | Nhiều object Đỏ trước |
| Object | ID object, ID ảnh | Class, luồng, nguồn (detected/recovered/manual), vật nhỏ, trạng thái, người sửa, mã lỗi trả lại, khoảng điểm rủi ro, khoảng IoU dự đoán | Điểm rủi ro giảm dần |
| Job CVAT | Tên task, ID job | Project, task, stage, state, assignee, đã liên kết batch hay chưa | Cập nhật gần nhất trước |
| Lịch sử review | ID object | Kết quả (đạt/trả lại), mã lỗi, reviewer, luồng lúc review, khoảng ngày | Mới nhất trước |
| Nhật ký đồng bộ | ID job | Hướng (đẩy/kéo), kết quả (thành công/lỗi), khoảng ngày | Mới nhất trước |

#### FR-SRCH-01 · Tìm kiếm và lọc danh sách
- **Role:** Admin (mọi danh sách), Labeler (Ảnh, Object, Lịch sử review của batch được giao) · **Ưu tiên:** Must · **Nguồn:** F01, bổ sung
- **Mô tả:** Mỗi danh sách trong bảng trên có ô tìm kiếm, bộ lọc, sắp xếp theo cột và phân trang; kết quả lọc phía server.
- **Luồng chính:**
  1. Gõ từ khoá vào ô **Tìm kiếm** → sau 300 ms danh sách cập nhật.
  2. Bấm **Bộ lọc** → panel bên phải hiện các bộ lọc; chọn giá trị → **Áp dụng**.
  3. Bộ lọc đang dùng hiện thành chip phía trên bảng, mỗi chip có nút × để bỏ riêng.
  4. Bấm tiêu đề cột để đổi sắp xếp tăng/giảm.
- **Luồng thay thế:** A1 – Mở link có sẵn query → bộ lọc tự áp dụng. A2 – Từ dashboard bấm vào một số liệu (ví dụ "12 object Đỏ") → mở danh sách Object đã lọc sẵn.
- **Ngoại lệ:** E1 – Không có kết quả → trạng thái rỗng + **Xoá bộ lọc**. E2 – Khoảng giá trị ngược (từ > đến) → báo lỗi tại ô, không gọi API.
- **Positive:** P1 Lọc Object: class = pedestrian, luồng = Đỏ, vật nhỏ = có → chỉ ra đúng các object thoả cả 3. P2 Tìm "b1c66a42" trong Ảnh → ra ảnh có tên chứa chuỗi đó.
- **Negative:** N1 Labeler sửa URL để lọc batch không được giao → 403. N2 Từ khoá chỉ có khoảng trắng → coi như rỗng.
- **Màn hình & nút:** Ô **Tìm kiếm** (phím `/` để focus), nút **Bộ lọc** có số bộ lọc đang bật, chip bộ lọc, **Xoá bộ lọc**, chọn số dòng/trang, tiêu đề cột bấm được.
- **Tiêu chí chấp nhận:** Danh sách 10.000 object trả kết quả lọc dưới 1 giây.

#### FR-SRCH-02 · Lưu bộ lọc
- **Role:** Admin, Labeler · **Ưu tiên:** Should · **Nguồn:** Bổ sung
- **Mô tả:** Lưu tổ hợp bộ lọc thành chế độ xem có tên để dùng lại, ví dụ "Người đi bộ nhỏ ban đêm – Đỏ".
- **Luồng chính:** Đang lọc → **Lưu bộ lọc** → nhập tên → **Lưu** → xuất hiện trong dropdown **Bộ lọc đã lưu**.
- **Ngoại lệ:** E1 – Trùng tên → hỏi ghi đè.
- **Positive:** P1 Chọn bộ lọc đã lưu → áp dụng đúng các điều kiện.
- **Negative:** N1 Bộ lọc tham chiếu class đã ẩn → vẫn mở được, chip class hiện gạch ngang.
- **Màn hình & nút:** Dropdown **Bộ lọc đã lưu**, nút **Lưu bộ lọc**, **Xoá** trong dropdown.
- **Tiêu chí chấp nhận:** Bộ lọc lưu theo người dùng, không thấy của người khác.
