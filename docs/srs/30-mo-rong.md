# SRS · Gợi ý mở rộng (Could / EXT – NGOÀI phạm vi 3 tuần)

## 📝 CHANGELOG & REVISION HISTORY
| Ngày | Người thực hiện | Tóm tắt thay đổi | Vị trí thay đổi |
| :--- | :--- | :--- | :--- |
| 2026-12-03 | NamhocFPT (yêu cầu) · Claude agent (soạn) | Tách mục 5 (nhãn mở rộng, EXT-01 → 08) từ SRS gốc | Toàn bộ file (mới) |

> Trích **nguyên văn** từ SRS gốc *"Labelpilot – Đặc tả yêu cầu phần mềm (SRS)"* (rev 13, 2026-12-03) — [https://claude.ai/artifact/FNTjUuPP9KpocK86YExA2D](https://claude.ai/artifact/FNTjUuPP9KpocK86YExA2D). Phần nguyên văn bắt đầu từ đường kẻ `---`; không sửa câu chữ, mã lỗi, thông báo UI. Muốn đổi yêu cầu → sửa SRS gốc **và** file này cùng lúc, ghi CHANGELOG (R0-5).
> Bối cảnh chung, trạng thái, ngưỡng và điểm lệch với code: [`../project-context.md`](../project-context.md). Quy ước template FR: [`00-tong-quan.md`](00-tong-quan.md) mục 2.

## Cho agent
⛔ **Không triển khai** bất kỳ mục nào trong file này nếu người yêu cầu không ghi rõ mã `EXT-xx` trong task. File này chỉ để **thiết kế không chặn đường mở rộng** (ví dụ: bảng `classes` có nhóm cha, loại hình) – không thêm màn hình, bảng hay API cho EXT.

---

## 5. Gợi ý mở rộng
Thiết kế class ngay từ đầu theo taxonomy có nhóm, loại hình và thuộc tính, để sau này thêm nhãn mà không sửa code. YOLO-World nhận prompt bằng chữ, nên thêm class mới chỉ cần thêm prompt, không cần huấn luyện lại.

### 5.1 Nhãn dự kiến mở rộng
| Nhóm | Nhãn | Loại hình | Thuộc tính đề xuất | Ghi chú |
|---|---|---|---|---|
| Hạ tầng giao thông | traffic light | mask | màu đèn (đỏ / vàng / xanh / tắt) | Có trong tập detection của BDD100K |
| Hạ tầng giao thông | traffic sign | mask | loại biển (cấm / nguy hiểm / hiệu lệnh / chỉ dẫn) | Có trong tập detection của BDD100K |
| Mặt đường | drivable area | mask (vùng) | trực tiếp / thay thế | Vùng lớn, không đếm từng cái; SAM2 xử lý tốt với point |
| Mặt đường | lane marking | polyline | liền / đứt, màu, hướng | Cần công cụ vẽ polyline, không dùng mask |
| Phương tiện (Việt Nam) | three-wheeler (xe ba gác, xe lôi) | mask | chở hàng / chở người | Thường bị nhận nhầm là motorcycle |
| Phương tiện (Việt Nam) | e-scooter / e-bike | mask | – | Tách khỏi motorcycle, bicycle |
| Phương tiện | container truck | mask | có / không rơ-moóc | Nhóm con của truck |
| Vật cản | traffic cone, barrier | mask | – | Vật nhỏ, dùng chế độ vật nhỏ F05 |
| Vật cản | animal | mask | chó, mèo, trâu bò | Hiếm, nên để luồng Đỏ mặc định |
| Thuộc tính chung | – | – | occluded, truncated | Áp cho mọi class; dùng cho ngưỡng IoU 0.8 ở Cổng D |
| Thuộc tính người | – | – | rider: có / không mũ bảo hiểm; pedestrian: trẻ em / người lớn | Phục vụ bài toán an toàn giao thông |
| Thuộc tính xe | – | – | đang đỗ / đang chạy | – |

### 5.2 Yêu cầu mở rộng
Các yêu cầu dưới đều là Could (ngoài 3 tuần), viết gọn theo cùng template.
| ID | Tên | Role | Mô tả và luồng chính | Ngoại lệ / Negative | Màn hình & nút | Tiêu chí chấp nhận |
|---|---|---|---|---|---|---|
| EXT-01 | Taxonomy nhiều cấp | Admin | Class có nhóm cha (vehicle → truck → container truck); xuất được ở cấp cha hoặc cấp lá | Xoá nhóm cha còn class con → chặn | Cây class kéo thả, **Thêm nhóm** | Xuất ở cấp cha gộp đúng số object của các class con |
| EXT-02 | Thuộc tính theo class | Admin, Labeler | Admin định nghĩa thuộc tính (loại: chọn 1, nhiều, số, chữ) cho từng class; Labeler chọn trong panel object; đồng bộ thành attribute của label CVAT | Thiếu thuộc tính bắt buộc khi nộp → chặn nộp | Tab **Thuộc tính** trong trang class; nhóm nút chọn trong editor | Thuộc tính xuất đúng trong COCO và CVAT |
| EXT-03 | Loại hình polyline và vùng | Labeler | Class loại polyline (lane) dùng công cụ vẽ đường; class vùng (drivable area) dùng point SAM2 không cần box | Polyline dưới 2 điểm → chặn | Công cụ **Polyline** trên toolbar | Polyline xuất đúng định dạng CVAT |
| EXT-04 | Thêm class giữa chừng dự án | Admin | Thêm class vào batch đã xong → hệ thống chỉ chạy pipeline cho class mới trên ảnh cũ, không đụng object đã duyệt | Batch đã exported → tạo phiên bản batch mới | Nút **Chạy cho class mới** | Object đã duyệt giữ nguyên; dataset có phiên bản taxonomy mới |
| EXT-05 | Gộp / tách class | Admin | Gộp 2 class (ví dụ e-bike vào bicycle) hoặc tách 1 class; object cũ được map lại, ghi lịch sử | Tách class → object cũ vào hàng đợi để gán lại | **Gộp class**, **Tách class**, bảng xem trước | Không mất object; có thể hoàn tác trong 24 giờ |
| EXT-06 | Kiểm tra prompt class mới | Admin | Trước khi dùng class mới, chạy thử YOLO-World trên 20 ảnh mẫu, hiện kết quả để chỉnh prompt | Không phát hiện được gì → gợi ý thử từ đồng nghĩa | Nút **Thử prompt**, lưới ảnh kết quả | Admin lưu được prompt tốt nhất cho class |
| EXT-07 | Webhook CVAT | Hệ thống | Nhận sự kiện cập nhật job từ CVAT để đồng bộ trạng thái gần thời gian thực thay cho bấm tay | Chữ ký webhook sai → bỏ qua, ghi log | Cài đặt webhook trong trang CVAT | Trạng thái cập nhật trong 10 giây sau thay đổi trên CVAT |
| EXT-08 | Gold set ẩn | Hệ thống, Admin | Trộn ~5% object có ground truth vào hàng review mà reviewer không biết, đo độ chính xác của chính reviewer | – | Chỉ Admin thấy kết quả gold set | Tỷ lệ gold đúng mức cấu hình ±1 điểm % |
