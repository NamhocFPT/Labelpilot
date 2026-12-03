# SRS · Yêu cầu phi chức năng (NFR)

## 📝 CHANGELOG & REVISION HISTORY
| Ngày | Người thực hiện | Tóm tắt thay đổi | Vị trí thay đổi |
| :--- | :--- | :--- | :--- |
| 2026-12-03 | NamhocFPT (yêu cầu) · Claude agent (soạn) | Tách mục 4 (15 NFR) từ SRS gốc | Toàn bộ file (mới) |

> Trích **nguyên văn** từ SRS gốc *"Labelpilot – Đặc tả yêu cầu phần mềm (SRS)"* (rev 13, 2026-12-03) — [https://claude.ai/artifact/FNTjUuPP9KpocK86YExA2D](https://claude.ai/artifact/FNTjUuPP9KpocK86YExA2D). Phần nguyên văn bắt đầu từ đường kẻ `---`; không sửa câu chữ, mã lỗi, thông báo UI. Muốn đổi yêu cầu → sửa SRS gốc **và** file này cùng lúc, ghi CHANGELOG (R0-5).
> Bối cảnh chung, trạng thái, ngưỡng và điểm lệch với code: [`../project-context.md`](../project-context.md). Quy ước template FR: [`00-tong-quan.md`](00-tong-quan.md) mục 2.

## Cho agent
NFR áp dụng cho **mọi** FR. Khi xong một FR, kiểm tra lại các NFR liên quan (cột "Cách kiểm tra") và ghi kết quả vào WORK LOG.

---

## 4. Yêu cầu phi chức năng
Các mục dưới áp dụng cho mọi module; con số là mục tiêu đo được khi nghiệm thu.
| ID | Nhóm | Yêu cầu | Cách kiểm tra |
|---|---|---|---|
| NFR-01 | Hiệu năng | Mask mới sau click hiện ≤ 100 ms (WebGPU), ≤ 500 ms (WASM) | Đo trong trình duyệt, 50 click mẫu |
| NFR-02 | Hiệu năng | API danh sách, tìm kiếm, lọc trả về ≤ 1 giây với 10.000 object | Test tải với dữ liệu giả |
| NFR-03 | Hiệu năng | Mở object kế tiếp trong hàng đợi ≤ 1,5 giây (đã có cache decoder) | Đo thời gian từ bấm Nộp tới canvas sẵn sàng |
| NFR-04 | Bảo mật | Token CVAT mã hoá khi lưu, không trả về frontend, không ghi log | Rà soát code và log |
| NFR-05 | Bảo mật | Mọi API kiểm tra role ở backend; Labeler không đọc được ground truth | Test 403 cho từng endpoint |
| NFR-06 | Bảo mật | Token pipeline riêng, đổi được qua biến môi trường | Kiểm tra cấu hình |
| NFR-07 | Truy vết | Bảng `events` chỉ ghi thêm; mọi đổi trạng thái object, batch, job có người thực hiện và thời điểm | Thử UPDATE/DELETE bị từ chối |
| NFR-08 | Tin cậy | Pipeline chạy lại được theo shard; không tạo object trùng | Ngắt Colab giữa chừng rồi chạy lại |
| NFR-09 | Tin cậy | Lỗi CVAT ở một job không chặn các job khác | Giả lập 1 job trả 500 |
| NFR-10 | Tương thích | File COCO xuất ra import được vào CVAT; tên class khớp label CVAT | Import thử vào CVAT |
| NFR-11 | Tương thích | Chạy trên Chrome và Edge bản mới; màn hình tối thiểu 1366×768 | Kiểm tra thủ công |
| NFR-12 | Khả dụng | Giao diện tiếng Việt; tên class giữ tiếng Anh; phím tắt trùng nghĩa với CVAT (N, Del, Ctrl+Z, Ctrl+S, D/F) | Checklist UI |
| NFR-13 | Khả dụng | Luồng và trạng thái luôn có icon + chữ, không chỉ màu | Checklist UI |
| NFR-14 | Bảo trì | Ngưỡng QC, tỷ lệ lấy mẫu, danh sách class đọc từ cấu hình/DB, không hard-code | Rà soát code |
| NFR-15 | Dữ liệu | Postgres (không dùng SQLite) vì có nhiều người ghi cùng lúc và khoá object | Kiểm tra cấu hình triển khai |
