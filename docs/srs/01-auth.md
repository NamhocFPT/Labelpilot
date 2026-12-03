# SRS · AUTH – Đăng nhập và phiên

## 📝 CHANGELOG & REVISION HISTORY
| Ngày | Người thực hiện | Tóm tắt thay đổi | Vị trí thay đổi |
| :--- | :--- | :--- | :--- |
| 2026-12-03 | NamhocFPT (yêu cầu) · Claude agent (soạn) | Tách module AUTH từ SRS gốc; thêm khung "Cho agent" (ánh xạ code, việc còn thiếu, lưu ý cứng) | Toàn bộ file (mới) |

> Trích **nguyên văn** từ SRS gốc *"Labelpilot – Đặc tả yêu cầu phần mềm (SRS)"* (rev 13, 2026-12-03) — [https://claude.ai/artifact/FNTjUuPP9KpocK86YExA2D](https://claude.ai/artifact/FNTjUuPP9KpocK86YExA2D). Phần nguyên văn bắt đầu từ đường kẻ `---`; không sửa câu chữ, mã lỗi, thông báo UI. Muốn đổi yêu cầu → sửa SRS gốc **và** file này cùng lúc, ghi CHANGELOG (R0-5).
> Bối cảnh chung, trạng thái, ngưỡng và điểm lệch với code: [`../project-context.md`](../project-context.md). Quy ước template FR: [`00-tong-quan.md`](00-tong-quan.md) mục 2.

## Cho agent – đọc trước khi làm module này
| | |
| :--- | :--- |
| Tuần | 1 (cả 3 FR Must) |
| Backend | Chưa có: route đăng nhập/đăng xuất/thành viên, client gọi CVAT, mã hoá token. Bảng `sessions` có sẵn trong `backend/app/db/models.py` nhưng cột `role` đang là `admin | annotator | reviewer` → phải theo SRS: `admin | labeler` (xem project-context mục 8, G2). Bảng thành viên: chưa có. |
| Frontend | Chưa có trang `/login`, `/settings/members`, menu avatar; route guard theo role. |
| Cấu hình | Cần thêm `CVAT_URL` và khoá mã hoá token vào `.env.example` + `backend/README.md` (DOC-05). |
| Lưu ý cứng | Token CVAT **không bao giờ** ra frontend, log, response (NFR-04). Cookie HttpOnly 8 giờ. Mọi API kiểm tra role ở backend (NFR-05). |

Quy trình làm một FR: [`../project-context.md`](../project-context.md) mục 9.

---

### 3.1 Đăng nhập và phiên (AUTH)

#### FR-AUTH-01 · Đăng nhập bằng CVAT
- **Role:** Admin, Labeler · **Ưu tiên:** Must · **Nguồn:** Yêu cầu bổ sung (tích hợp CVAT)
- **Mô tả:** Người dùng đăng nhập Labelpilot bằng tài khoản CVAT. Backend xác thực với CVAT, lưu token đã mã hoá và cấp session riêng của Labelpilot.
- **Tiền điều kiện:** Có tài khoản trên server CVAT đã cấu hình (biến `CVAT_URL`). Người dùng được Admin thêm vào danh sách thành viên Labelpilot.
- **Luồng chính (PAT):**
  1. Người dùng mở `/login`, chọn tab **Personal Access Token**.
  2. Dán PAT, bấm **Đăng nhập**.
  3. Backend gọi `GET /api/users/self` của CVAT bằng token để lấy username, email.
  4. Backend lưu token đã mã hoá, tạo session cookie (HttpOnly, 8 giờ), chuyển tới trang theo role: Admin → `/batches`, Labeler → `/queue`.
- **Luồng thay thế:**
  - A1 – Username/password: chọn tab **Tài khoản CVAT**, nhập username + mật khẩu → backend gọi `POST /api/auth/login`, nhận token, không lưu mật khẩu.
  - A2 – Đã có session còn hạn: vào `/login` tự chuyển thẳng về trang chính.
- **Ngoại lệ:**
  - E1 – Token sai hoặc hết hạn: "Token CVAT không hợp lệ hoặc đã hết hạn", giữ nguyên form.
  - E2 – CVAT không phản hồi sau 10 giây: "Không kết nối được CVAT", nút **Thử lại**.
  - E3 – Tài khoản CVAT hợp lệ nhưng chưa được thêm vào Labelpilot: "Tài khoản chưa có quyền truy cập, liên hệ Admin".
- **Positive:** P1 PAT đúng → vào `/queue` với role Labeler. P2 Username/mật khẩu đúng → vào `/batches` với role Admin.
- **Negative:** N1 PAT rỗng → nút Đăng nhập bị khoá. N2 PAT sai → E1, không tạo session. N3 Sai mật khẩu 5 lần trong 10 phút → khoá form 5 phút.
- **Màn hình & nút:** Trang `/login`: logo, 2 tab (Personal Access Token · Tài khoản CVAT), ô nhập, ô ẩn/hiện mật khẩu, nút **Đăng nhập** (Enter), link "Cách tạo PAT trong CVAT".
- **Hậu điều kiện:** Có bản ghi `sessions`; sự kiện `login` ghi vào `events`.
- **Tiêu chí chấp nhận:** Đăng nhập thành công dưới 3 giây khi CVAT bình thường; token không xuất hiện ở frontend, log hay response.

#### FR-AUTH-02 · Đăng xuất và hết hạn phiên
- **Role:** Admin, Labeler · **Ưu tiên:** Must · **Nguồn:** Bổ sung
- **Mô tả:** Người dùng đăng xuất chủ động; phiên tự hết hạn sau 8 giờ hoặc khi token CVAT bị thu hồi.
- **Luồng chính:** Bấm avatar → **Đăng xuất** → xoá session, nhả mọi object đang khoá của người đó, về `/login`.
- **Luồng thay thế:** A1 – Token CVAT bị thu hồi: lệnh gọi CVAT kế tiếp trả 401 → tự đăng xuất, báo "Phiên CVAT đã hết hạn".
- **Ngoại lệ:** E1 – Đang sửa mask dở: hỏi "Bạn có thay đổi chưa nộp. Lưu nháp và đăng xuất?" với nút **Lưu nháp & thoát** / **Huỷ**.
- **Positive:** P1 Đăng xuất → object đang khoá chuyển về `queued`.
- **Negative:** N1 Dùng lại cookie cũ sau đăng xuất → 401.
- **Màn hình & nút:** Menu avatar góc phải: tên, role, **Đăng xuất**.
- **Tiêu chí chấp nhận:** Sau đăng xuất mọi API trả 401; không còn object bị khoá bởi người đó.

#### FR-AUTH-03 · Quản lý thành viên và role
- **Role:** Admin · **Ưu tiên:** Must · **Nguồn:** Bổ sung
- **Mô tả:** Admin thêm thành viên theo username CVAT và gán role Admin hoặc Labeler.
- **Luồng chính:** `/settings/members` → **Thêm thành viên** → nhập username CVAT → chọn role → **Lưu**.
- **Luồng thay thế:** A1 – Gợi ý username từ danh sách thành viên organization CVAT khi gõ.
- **Ngoại lệ:** E1 – Username không tồn tại trên CVAT → "Không tìm thấy người dùng trên CVAT". E2 – Gỡ Admin cuối cùng → chặn, "Phải còn ít nhất 1 Admin".
- **Positive:** P1 Thêm user `hieudd3` với role Labeler → user đăng nhập được.
- **Negative:** N1 Labeler mở `/settings/members` → 403.
- **Màn hình & nút:** Bảng thành viên (username, email, role, lần đăng nhập cuối); ô tìm theo tên; lọc theo role; nút **Thêm thành viên**, dropdown đổi role, nút **Gỡ**.
- **Tiêu chí chấp nhận:** Đổi role có hiệu lực từ request kế tiếp.
