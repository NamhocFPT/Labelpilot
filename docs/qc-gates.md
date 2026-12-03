# 4 cổng QC

Các tỷ lệ và ngưỡng là giá trị khởi đầu (`shared/constants.json`, `pipeline/m26_pipeline/config.py`),
cần chỉnh theo số liệu thực tế trên tập val có ground truth.

| Cổng | Vị trí | Kiểm tra | Không đạt thì | Loại | Code |
|---|---|---|---|---|---|
| A | Sau upload, trước AI | Ảnh đọc được, đúng kích thước; không trùng (hash); nhãn GT đọc được; tập test không lẫn vào tập hiệu chỉnh | Loại ảnh khỏi batch, ghi lý do | Tự động | `backend/app/services/gate_a.py` |
| B | YOLO-World → SAM2 | Box trong ảnh, > 0; đúng 8 lớp; NMS; object tìm lại IoU < 0.5 với box cũ; vùng cắt vật nhỏ hợp lệ | Bỏ box lỗi/trùng; vùng cắt lỗi → dùng box gốc; ghi cờ | Tự động | `pipeline/m26_pipeline/gate_b.py` |
| C | AI → người | C1 box–mask (rỗng, lấp đầy, tràn, khung bao lệch, nhiều mảnh) → C2 tự sửa bằng point → C3 gộp 3 tín hiệu thành điểm rủi ro | Vàng hoặc đỏ; mask rỗng hoặc sửa không cải thiện → đỏ | Tự động | `pipeline/m26_pipeline/gate_c.py` |
| D | Sau annotator, trước xuất | Lấy mẫu đỏ 100%, vàng ~20%, xanh ~5% + gold ~5%; đạt: IoU ≥ 0.9 (nhỏ/che ≥ 0.8), đúng lớp, không bỏ sót | Trả object kèm mã lỗi; tỷ lệ lỗi batch vượt ngưỡng → trả cả batch | Người + tự động | `backend/app/services/gate_d.py` |

Kiểm tra khi annotator nộp mask (không rỗng, đúng kích thước, đúng lớp) là kiểm tra đầu vào của API,
không tính là cổng: `backend/app/services/submit_validation.py`.

## Cổng C – quy tắc phân luồng

| Điều kiện | Luồng |
|---|---|
| 3 tín hiệu (điểm YOLO-World, IoU SAM2 dự đoán, độ khớp box–mask) đều tốt, C1 không lỗi | Xanh – tự chấp nhận, Cổng D lấy mẫu ~5% |
| Hai tín hiệu mâu thuẫn | Tối thiểu vàng |
| Vật nhỏ hoặc object tìm lại | Không bao giờ xanh |
| Mask rỗng, hoặc C2 tự sửa không cải thiện | Đỏ – sửa kỹ, làm trước |

Rủi ro cộng thêm: vật nhỏ, ảnh đêm, object tìm lại.

## Mã lỗi khi trả lại (Cổng D)

`missing_region` thiếu vùng · `extra_region` thừa vùng · `wrong_class` sai lớp ·
`missed_object` bỏ sót · `merge_split` gộp/tách sai.

## Gộp từ 9 cổng cũ

| Cũ | Mới | Lý do |
|---|---|---|
| QC-0 | A | Lỗi dữ liệu vào và rò rỉ tập test làm hỏng mọi kết quả phía sau |
| QC-1, 2, 3 | B | Ba bước cùng xử lý box, kiểm tra một lần khi box sang SAM2 |
| QC-4, 5, chấm rủi ro | C | Tự sửa là nhánh bên trong cổng; tín hiệu kiểm tra là đầu vào của điểm rủi ro |
| QC-6 | (API) | Chỉ là kiểm tra định dạng đầu vào |
| QC-7, 8 | D | Tỷ lệ lỗi batch tính từ chính các mẫu đã review |
