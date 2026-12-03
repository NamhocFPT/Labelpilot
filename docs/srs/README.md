# docs/srs — Đặc tả yêu cầu (SRS) Labelpilot, tách theo module

## 📝 CHANGELOG & REVISION HISTORY
| Ngày | Người thực hiện | Tóm tắt thay đổi | Vị trí thay đổi |
| :--- | :--- | :--- | :--- |
| 2026-12-03 | NamhocFPT (yêu cầu) · Claude agent (soạn) | Tạo bộ SRS trong repo từ SRS gốc rev 13: 13 file theo module + bảng truy vết 31 FR (ưu tiên, tuần, file, trạng thái code) | Toàn bộ folder (mới) |

## 1. Đây là gì
SRS gốc (người viết: Nguyen Hoai Nam) nằm ở **[https://claude.ai/artifact/FNTjUuPP9KpocK86YExA2D](https://claude.ai/artifact/FNTjUuPP9KpocK86YExA2D)**, bản rev 13 ngày 2026-12-03. Folder này chứa **bản sao nguyên văn, tách theo module** để agent chỉ đọc đúng phần mình làm thay vì đọc cả tài liệu khoảng 60 KB.

- **Nguồn sự thật về yêu cầu** = SRS. Mâu thuẫn giữa SRS và code thì làm theo SRS. Mâu thuẫn giữa SRS và Hiến pháp thì **dừng và hỏi** (R0-2); danh sách lệch đã biết nằm ở [`../project-context.md`](../project-context.md) mục 8.
- **Đổi yêu cầu:** sửa SRS gốc trên Claude **và** file tương ứng ở đây trong cùng một thay đổi, rồi ghi CHANGELOG. Không sửa riêng một bên.
- Mỗi file module mở đầu bằng khung **"Cho agent"** (ánh xạ code, việc còn thiếu, lưu ý cứng). Phần dưới đường kẻ `---` là nguyên văn SRS.

## 2. Cách đọc cho agent (không lan man)
1. Đọc [`../project-context.md`](../project-context.md) (1 lần mỗi phiên).
2. Tìm FR của task trong bảng mục 4, mở **đúng 1 file module** chứa FR đó.
3. Cần template/thuật ngữ/quy ước danh sách thì mở [`00-tong-quan.md`](00-tong-quan.md); cần NFR thì mở [`20-nfr.md`](20-nfr.md).
4. **Không** mở [`30-mo-rong.md`](30-mo-rong.md) trừ khi task ghi rõ mã `EXT-xx`.

## 3. Danh mục file
| File | Nội dung |
| :--- | :--- |
| [00-tong-quan.md](00-tong-quan.md) | Giới thiệu, phạm vi 3 tuần, role, thuật ngữ, tham chiếu, template FR, quy ước mọi màn hình danh sách |
| [01-auth.md](01-auth.md) | FR-AUTH-01 → 03: đăng nhập bằng CVAT, đăng xuất/hết phiên, thành viên & role |
| [02-cls.md](02-cls.md) | FR-CLS-01: quản lý class, taxonomy |
| [03-data.md](03-data.md) | FR-DATA-01 → 03: batch, upload + Cổng A, xem batch/ảnh |
| [04-srch.md](04-srch.md) | FR-SRCH-01 → 02: tìm kiếm, lọc, lưu bộ lọc |
| [05-ai.md](05-ai.md) | FR-AI-01 → 06: pipeline, detect, tìm lại, mask + vật nhỏ, Cổng B, Cổng C |
| [06-ann.md](06-ann.md) | FR-ANN-01 → 04: hàng đợi + khoá, editor, nộp, thêm/xoá/đổi class |
| [07-rev.md](07-rev.md) | FR-REV-01 → 02: review Cổng D, nghiệm thu batch |
| [08-cvat.md](08-cvat.md) | FR-CVAT-01 → 05 + bảng map trạng thái job CVAT |
| [09-eval.md](09-eval.md) | FR-EVAL-01 → 03: dashboard, so sánh V0–V3, lịch sử chỉnh sửa |
| [10-exp.md](10-exp.md) | FR-EXP-01 → 02: xuất dataset, đẩy dataset vào CVAT |
| [20-nfr.md](20-nfr.md) | NFR-01 → 15 |
| [30-mo-rong.md](30-mo-rong.md) | ⛔ Ngoài phạm vi: nhãn mở rộng, EXT-01 → 08 |

## 4. Bảng truy vết 31 FR (ưu tiên · tuần · file · trạng thái code)
Có 31 yêu cầu chức năng chia 10 module: 25 Must cho 3 tuần, 6 Should. Trạng thái code tính theo scaffold ngày 2026-12-03: ⬜ chưa làm · 🚧 có khung/dở · 🟡 chờ kiểm định · ✅ đã kiểm định. Khi làm xong một FR phải cập nhật cột này (R0-4).

| ID | Tên | Ưu tiên | Tuần | Nguồn | File | Trạng thái code |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| FR-AUTH-01 | Đăng nhập bằng CVAT | Must | 1 | Bổ sung | [01-auth.md](01-auth.md) | ⬜ chưa làm |
| FR-AUTH-02 | Đăng xuất và hết hạn phiên | Must | 1 | Bổ sung | [01-auth.md](01-auth.md) | ⬜ chưa làm |
| FR-AUTH-03 | Quản lý thành viên và role | Must | 1 | Bổ sung | [01-auth.md](01-auth.md) | ⬜ chưa làm |
| FR-CLS-01 | Thiết lập danh sách class | Must | 1 | F01 | [02-cls.md](02-cls.md) | ⬜ chưa làm |
| FR-DATA-01 | Tạo batch | Must | 1 | M26 1.1 | [03-data.md](03-data.md) | 🚧 khung |
| FR-DATA-02 | Upload ảnh và Cổng A | Must | 1 | F01, Cổng A | [03-data.md](03-data.md) | 🚧 khung |
| FR-DATA-03 | Xem chi tiết batch và ảnh | Must | 1 | F01 | [03-data.md](03-data.md) | ⬜ chưa làm |
| FR-AI-01 | Chạy pipeline cho batch | Must | 1 | M26 giai đoạn 2 | [05-ai.md](05-ai.md) | 🚧 khung |
| FR-AI-02 | Nhận diện đối tượng | Must | 1 | F02 | [05-ai.md](05-ai.md) | 🚧 khung |
| FR-AI-05 | Cổng B – kiểm tra box | Must | 1 | Cổng B | [05-ai.md](05-ai.md) | 🚧 logic + test |
| FR-AI-03 | Tìm lại đối tượng bị bỏ sót | Must | 2 | F03 | [05-ai.md](05-ai.md) | 🚧 khung |
| FR-AI-04 | Tạo mask và cải thiện vật nhỏ | Must | 2 | F04, F05 | [05-ai.md](05-ai.md) | 🚧 khung |
| FR-AI-06 | Cổng C – kiểm tra chéo, tự sửa, phân luồng | Must | 2 | F06, F07, F08 | [05-ai.md](05-ai.md) | 🚧 logic + test |
| FR-ANN-01 | Hàng đợi và khoá object | Must | 2 | M26 3.1 | [06-ann.md](06-ann.md) | 🚧 khung |
| FR-ANN-02 | Editor chỉnh mask | Must | 2 | F09 | [06-ann.md](06-ann.md) | 🚧 khung |
| FR-ANN-03 | Nộp và kiểm tra khi nộp | Must | 2 | F09 | [06-ann.md](06-ann.md) | 🚧 khung |
| FR-ANN-04 | Thêm, xoá object và đổi class | Must | 2 | F09 | [06-ann.md](06-ann.md) | ⬜ chưa làm |
| FR-CVAT-01 | Liên kết CVAT và phạm vi đồng bộ | Must | 2 | Bổ sung | [08-cvat.md](08-cvat.md) | ⬜ chưa làm |
| FR-CVAT-02 | Đẩy kết quả AI vào job CVAT | Must | 2 | Bổ sung, F12 | [08-cvat.md](08-cvat.md) | ⬜ chưa làm |
| FR-SRCH-01 | Tìm kiếm và lọc danh sách | Must | 3 | F01, bổ sung | [04-srch.md](04-srch.md) | ⬜ chưa làm |
| FR-REV-01 | Review object | Must | 3 | F09, Cổng D | [07-rev.md](07-rev.md) | 🚧 khung |
| FR-REV-02 | Nghiệm thu batch | Must | 3 | Cổng D | [07-rev.md](07-rev.md) | 🚧 khung |
| FR-CVAT-03 | Đổi trạng thái job theo CVAT | Must | 3 | Bổ sung | [08-cvat.md](08-cvat.md) | ⬜ chưa làm |
| FR-EVAL-01 | Dashboard chỉ số | Must | 3 | F11 | [09-eval.md](09-eval.md) | 🚧 khung |
| FR-EXP-01 | Xuất dataset | Must | 3 | F12 | [10-exp.md](10-exp.md) | 🚧 khung |
| FR-SRCH-02 | Lưu bộ lọc | Should | 3+ | Bổ sung | [04-srch.md](04-srch.md) | ⬜ chưa làm |
| FR-CVAT-04 | Kéo annotation đã sửa từ CVAT về | Should | 3+ | F10, F11 | [08-cvat.md](08-cvat.md) | ⬜ chưa làm |
| FR-CVAT-05 | Nhật ký đồng bộ | Should | 3+ | Bổ sung | [08-cvat.md](08-cvat.md) | ⬜ chưa làm |
| FR-EVAL-02 | So sánh phương pháp V0–V3 | Should | 3+ | F11 | [09-eval.md](09-eval.md) | ⬜ chưa làm |
| FR-EVAL-03 | Lưu lịch sử chỉnh sửa | Should | 3+ | F10 | [09-eval.md](09-eval.md) | ⬜ chưa làm |
| FR-EXP-02 | Đẩy dataset đã duyệt vào CVAT | Should | 3+ | Bổ sung | [10-exp.md](10-exp.md) | ⬜ chưa làm |

Thứ tự tuần (nguyên văn SRS mục 6): 25 yêu cầu Must chia đều vào 3 tuần: tuần 1 làm nền tảng và pipeline cơ bản, tuần 2 làm các cải tiến AI và editor, tuần 3 làm review, CVAT, dashboard và xuất. 6 yêu cầu Should chỉ làm nếu tuần 3 còn thời gian. Mọi chức năng F01–F12 trong tài liệu SmartSeg đều có ít nhất một yêu cầu; riêng phần học máy của F10 để ngoài phạm vi, chỉ lưu dữ liệu (FR-EVAL-03).
