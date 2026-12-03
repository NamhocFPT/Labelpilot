# SRS · REV – Review (Cổng D)

## 📝 CHANGELOG & REVISION HISTORY
| Ngày | Người thực hiện | Tóm tắt thay đổi | Vị trí thay đổi |
| :--- | :--- | :--- | :--- |
| 2026-12-03 | NamhocFPT (yêu cầu) · Claude agent (soạn) | Tách module REV từ SRS gốc; thêm khung "Cho agent" (ánh xạ code, việc còn thiếu, lưu ý cứng) | Toàn bộ file (mới) |

> Trích **nguyên văn** từ SRS gốc *"Labelpilot – Đặc tả yêu cầu phần mềm (SRS)"* (rev 13, 2026-12-03) — [https://claude.ai/artifact/FNTjUuPP9KpocK86YExA2D](https://claude.ai/artifact/FNTjUuPP9KpocK86YExA2D). Phần nguyên văn bắt đầu từ đường kẻ `---`; không sửa câu chữ, mã lỗi, thông báo UI. Muốn đổi yêu cầu → sửa SRS gốc **và** file này cùng lúc, ghi CHANGELOG (R0-5).
> Bối cảnh chung, trạng thái, ngưỡng và điểm lệch với code: [`../project-context.md`](../project-context.md). Quy ước template FR: [`00-tong-quan.md`](00-tong-quan.md) mục 2.

## Cho agent – đọc trước khi làm module này
| | |
| :--- | :--- |
| Tuần | 3 |
| Backend | Có khung: `routes/review.py` (`submit_review`, `batch_acceptance`), `services/gate_d.py` (`should_sample`, `passes`, `batch_verdict`). Thiếu: chặn reviewer review object chính mình sửa (403), đưa object bị trả lại lên đầu hàng đợi, áp dụng ngưỡng mới cho lần chạy pipeline sau. |
| Frontend | Khung `pages/reviewer/ReviewPage.tsx`. Labeler dùng chung trang này (không có role reviewer riêng – G2). |
| Lưu ý cứng | Lấy mẫu Đỏ 100% / Vàng ~20% / Xanh ~5%; Đạt khi IoU ≥ 0.9 (vật nhỏ/bị che ≥ 0.8); batch lỗi ≤ 5%. Giá trị lấy từ cấu hình, không hard-code. 5 mã lỗi đã có trong `shared/constants.json`. |

Quy trình làm một FR: [`../project-context.md`](../project-context.md) mục 9.

---

### 3.7 Review – Cổng D (REV)

#### FR-REV-01 · Review object
- **Role:** Labeler (khác người đã sửa object) · **Ưu tiên:** Must · **Nguồn:** F09, Cổng D
- **Mô tả:** Hệ thống lấy mẫu theo rủi ro: Đỏ 100%, Vàng ~20%, Xanh ~5%. Reviewer xem mask AI và mask đã sửa, chọn Đạt hoặc Trả lại kèm mã lỗi. Tiêu chí Đạt: IoU ≥ 0.9 (vật nhỏ/bị che ≥ 0.8), đúng class, không bỏ sót phần nhìn thấy.
- **Tiền điều kiện:** Object `submitted` hoặc `auto_accepted` được chọn vào mẫu.
- **Luồng chính:**
  1. `/review` → chọn batch → **Bắt đầu review**.
  2. Canvas hiện mask đã nộp; phím C đổi qua mask AI.
  3. **Đạt** (P) → object `accepted`; hoặc **Trả lại** (R) → chọn mã lỗi bằng phím 1–5 → object `returned`, quay lại đầu hàng đợi của người sửa.
- **Luồng thay thế:** A1 – Reviewer tự sửa nhẹ rồi Đạt: chỉ cho nếu cấu hình batch bật "Reviewer được sửa".
- **Ngoại lệ:** E1 – Object bị xoá trong lúc review → bỏ qua, chuyển object kế.
- **Positive:** P1 Trả lại với mã `missing_region` → người sửa thấy banner đỏ "Bị trả lại: Thiếu vùng".
- **Negative:** N1 Trả lại không chọn mã lỗi → bị chặn. N2 Reviewer mở object chính mình sửa → không có trong hàng review, mở bằng URL → 403.
- **Màn hình & nút:** Header (tiến độ review theo luồng, tỷ lệ lỗi hiện tại so với ngưỡng); canvas có công tắc **Mask AI / Mask đã nộp**; panel (người sửa, số lần bị trả lại, lịch sử thao tác rút gọn); footer **Đạt**, **Trả lại** + menu 5 mã lỗi (Thiếu vùng, Thừa vùng, Sai class, Bỏ sót object, Gộp/tách sai) và ô ghi chú.
- **Tiêu chí chấp nhận:** Tỷ lệ lấy mẫu thực tế lệch ≤ 2 điểm % so với cấu hình trên batch ≥ 500 object.

#### FR-REV-02 · Nghiệm thu batch
- **Role:** Admin · **Ưu tiên:** Must · **Nguồn:** Cổng D, vòng tự điều chỉnh
- **Mô tả:** Tỷ lệ lỗi batch tính tự động từ các mẫu đã review. Dưới ngưỡng (mặc định 5%) → batch `accepted`; vượt → batch `returned`, mọi object lỗi về hàng đợi. Tỷ lệ lỗi luồng Xanh > 5% → đề xuất siết ngưỡng Xanh ở Cổng C.
- **Tiền điều kiện:** Mọi object trong mẫu đã được review.
- **Luồng chính:** Tab Review của batch → **Nghiệm thu** → hiện kết quả (số mẫu, số lỗi, tỷ lệ lỗi tổng và theo luồng) → **Xác nhận**.
- **Luồng thay thế:** A1 – Có đề xuất siết ngưỡng → nút **Áp dụng ngưỡng mới** (Admin xác nhận, áp dụng cho lần chạy pipeline sau).
- **Ngoại lệ:** E1 – Còn mẫu chưa review → nút Nghiệm thu bị khoá, tooltip "Còn N object chưa review".
- **Positive:** P1 200 mẫu, 6 lỗi (3%) → batch accepted.
- **Negative:** N1 200 mẫu, 14 lỗi (7%) → batch returned, 14 object về hàng đợi.
- **Màn hình & nút:** Thẻ kết quả nghiệm thu, nút **Nghiệm thu**, **Xác nhận**, **Áp dụng ngưỡng mới**.
- **Tiêu chí chấp nhận:** Chỉ batch `accepted` mới xuất được dataset.
