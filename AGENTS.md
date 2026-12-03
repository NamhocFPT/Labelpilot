# AGENTS.md — Hướng dẫn cho AI Agent · Labelpilot (M26)

## 📝 CHANGELOG & REVISION HISTORY
| Ngày | Người thực hiện | Tóm tắt thay đổi | Vị trí thay đổi |
| :--- | :--- | :--- | :--- |
| 2026-12-03 | NamhocFPT (yêu cầu) · Claude agent (soạn) | Mục 7: dẫn chiếu danh mục file cấm push SEC-03 + bước kiểm tra trước commit | Mục 7 |
| 2026-12-03 | NamhocFPT (yêu cầu) · Claude agent (soạn) | Trỏ tới chuẩn README (Tầng 3B), thêm việc cập nhật README vào bước 7 | Mục 3, mục 4 bước 7 |
| 2026-12-03 | NamhocFPT (yêu cầu) · Claude agent (soạn) | Đồng bộ R0-3 v1.1: xin phép người yêu cầu (không chờ Owner); kiểm định bằng test/lint/CI/người, ✅ cần bằng chứng | Mục 1 (R0-3), mục 4 bước 3, mục 5, mục 6 |
| 2026-12-03 | NamhocFPT (yêu cầu) · Claude agent (soạn) | Tạo AGENTS.md v1.0: TL;DR, Luật Tối Thượng (tóm tắt, dẫn chiếu CONSTITUTION), thứ tự ưu tiên tài liệu, bản đồ repo, quy trình 8 bước mỗi phiên, mẫu WORK LOG | Toàn bộ file (mới) |

> Đây là file đầu tiên mọi AI agent phải đọc. `CLAUDE.md` trỏ về file này nên **chỉ sửa nội dung ở đây**, không chép sang `CLAUDE.md`, để hai file không lệch nhau.
> Luật đầy đủ nằm ở [`CONSTITUTION.md`](CONSTITUTION.md). Hai file có mâu thuẫn thì **CONSTITUTION thắng**.

---

## 0. TL;DR — Đọc trong 60 giây

**Labelpilot** tự động hoá gán nhãn segmentation trên **BDD100K** cho **CVAT**:
YOLO-World phát hiện box → SAM2 tạo mask → **4 cổng QC** (A, B, C tự động; D do người) → xuất **COCO (mask RLE)** mở trong CVAT.

- 8 lớp cố định: `pedestrian, rider, car, truck, bus, train, motorcycle, bicycle`.
- 3 luồng rủi ro: `green / yellow / red`. Annotator xử lý đỏ rồi tới vàng; reviewer lấy mẫu theo rủi ro.
- Monorepo, mỗi môi trường chạy một folder (ADR 0001).

Labelpilot **không phải** công cụ vẽ tay thay CVAT, **không phải** nền tảng train model. Mọi tính năng phải phục vụ luồng *gợi ý AI → người sửa → QC → dataset*.

## 1. LUẬT TỐI THƯỢNG (tóm tắt, chi tiết ở CONSTITUTION Tầng R0)

**[R0-1] BẮT BUỘC ĐỌC TÀI LIỆU:** đọc `CONSTITUTION.md` → `AGENTS.md` → `spec.md` của mọi folder sẽ chạm tới, **trước** khi plan hoặc code. Chưa đọc thì không được suy đoán cấu trúc.

**[R0-2] TUYỆT ĐỐI TUÂN THỦ CONTEXT DỰ ÁN:** không mở rộng scope, không đổi stack, không tự thêm bảng/endpoint/lớp/cổng/thư viện. Tài liệu và code lệch nhau thì báo và hỏi, không tự chọn.

**[R0-3] KHÔNG SINH/SỬA CODE CỦA NGƯỜI KHÁC KHI CHƯA ĐƯỢC KIỂM ĐỊNH VÀ XIN PHÉP:** file mà người yêu cầu không phải Owner thì nêu rõ thay đổi (file, hàm, lý do) và chờ **người yêu cầu đồng ý trong phiên**, không cần chờ Owner duyệt. Mọi thay đổi phải được **kiểm định** bằng test/lint do agent chạy, CI, hoặc người review, và ghi bằng chứng vào log. Chưa kiểm định thì để 🟡.

**[R0-4] GHI LOG VÀO `spec.md` SAU MỖI PHẦN HOÀN THÀNH:** cập nhật Bản đồ trạng thái và thêm 1 dòng WORK LOG (ai yêu cầu, ai làm, làm gì, ở `file::hàm` nào, test gì, ai cho phép, phiên sau cần biết gì) ở **từng** folder bị chạm.

**[R0-5] GHI CHANGELOG KHI SỬA BẤT KỲ FILE `.md` NÀO:** thêm 1 dòng vào bảng CHANGELOG đầu file (ngày, người, tóm tắt, vị trí).

**[R0-6] MỌI PHẢN HỒI GỬI NGƯỜI DÙNG PHẢI BẮT ĐẦU CHÍNH XÁC BẰNG `[Xin Chào Thiếu Chủ]`**, không có gì đứng trước.

## 2. Thứ tự ưu tiên khi tài liệu mâu thuẫn

1. Yêu cầu trực tiếp, mới nhất của người dùng trong phiên (nhưng **không** được phá R0/Tầng 1).
2. `CONSTITUTION.md`
3. `docs/adr/*.md`
4. `docs/architecture.md`, `docs/qc-gates.md`, `docs/data-model.md`, `docs/api.md`
5. `shared/constants.json` (nguồn duy nhất cho lớp, luồng, mã lỗi, ngưỡng)
6. `<folder>/spec.md`
7. `README.md` các cấp
8. Code hiện tại

## 3. Bản đồ repo → file spec cần đọc

| Folder | Vai trò | Chạy ở | Đọc trước khi sửa |
| :--- | :--- | :--- | :--- |
| `backend/` | FastAPI: batch, hàng đợi, khoá object, nộp mask, Cổng A, Cổng D, export COCO, thống kê | HF Spaces (CPU) | [`backend/spec.md`](backend/spec.md) |
| `frontend/` | React: admin, annotator, reviewer, dashboard; decoder SAM2 trên trình duyệt | Cloudflare Pages | [`frontend/spec.md`](frontend/spec.md) |
| `pipeline/` | YOLO-World, tìm lại object sót, vật nhỏ, Cổng B, SAM2, Cổng C, shard | Colab/Kaggle GPU | [`pipeline/spec.md`](pipeline/spec.md) |
| `shared/` | `constants.json` dùng chung cho cả ba nơi | — | [`shared/spec.md`](shared/spec.md) |
| `docs/` | Kiến trúc, cổng QC, data model, API, ADR | — | [`docs/spec.md`](docs/spec.md) |
| gốc | `CONSTITUTION.md`, `AGENTS.md`, `CLAUDE.md`, CI, compose, Makefile | — | file này |

Cách cài và chạy từng phần nằm trong `README.md` của từng folder (chuẩn README: CONSTITUTION Tầng 3B). Lệnh nhanh (cần `make`, mặc định không có trên Windows): `make backend-test` · `make pipeline-test` · `make frontend-build` · `make lint` (xem `Makefile`).

## 4. Quy trình bắt buộc cho MỖI phiên làm việc

1. **Đọc** `CONSTITUTION.md` và `AGENTS.md` (R0-1).
2. **Xác định folder** sẽ chạm tới, rồi đọc `spec.md` của chúng: bảng Owner, Bản đồ trạng thái, 10 dòng WORK LOG gần nhất, mục "Ghi chú cho phiên sau". **Không quét lại cả repo** nếu `spec.md` đã đủ thông tin; chỉ mở đúng file/hàm cần sửa.
3. **Xác định người yêu cầu** (hỏi, hoặc `git config user.name`) và **Owner** của từng file sẽ sửa (R0-3). File của người khác thì nêu thay đổi và xin phép người yêu cầu trước khi ghi.
4. **Lên plan** gồm file::hàm sẽ sửa, test sẽ viết, tài liệu sẽ cập nhật. Task nhiều file hoặc có đổi schema/API/hằng số thì **chờ duyệt plan** rồi mới code.
5. **Thực hiện** đúng phạm vi plan, không refactor hay format lan ra ngoài.
6. **Kiểm định:** chạy test/lint liên quan và ghi lại lệnh cùng kết quả. Không chạy được (thiếu GPU, thiếu DB...) thì ghi rõ "chưa kiểm định: lý do".
7. **Ghi log + README** (R0-4, R0-5, DOC-05): cập nhật Bản đồ trạng thái, thêm dòng WORK LOG ở từng folder, thêm CHANGELOG ở mọi `.md` đã sửa. Đổi thư viện/script/biến môi trường/cổng/cấu trúc thì phải sửa README của folder đó.
8. **Báo cáo** cho người dùng (mở đầu bằng `[Xin Chào Thiếu Chủ]`): đã làm gì, file nào, test nào, cái gì còn dở, cái gì chưa kiểm định được.

## 5. Mẫu dòng WORK LOG (dùng chung cho mọi `spec.md`)

```
| Ngày | Người yêu cầu | Thực hiện bởi | Hành động | Phạm vi (file::hàm) | Kiểm định | Được phép bởi | Ghi chú cho phiên sau |
| 2026-12-05 | NamhocFPT | Claude agent | Thêm nạp GT vào gt_objects khi upload | backend/app/api/routes/batches.py::upload_images; services/gate_a.py::check_gt_label | `pytest -q tests/test_gates.py` 8 passed | — | Chưa xử lý file GT > 10MB |
```

- **Thực hiện bởi:** `Human: <tên>` hoặc `<tên agent>` (ví dụ `Claude agent`, `Cursor`, `Copilot`).
- **Kiểm định:** ghi lệnh test và kết quả, hoặc `Chưa kiểm định — <lý do>`.
- **Được phép bởi:** người yêu cầu đã đồng ý trong phiên (ghi kèm Owner nếu khác người), hoặc `—` nếu người yêu cầu chính là Owner.

## 6. Ký hiệu trạng thái trong Bản đồ trạng thái

| Ký hiệu | Nghĩa | Ai được đặt |
| :--- | :--- | :--- |
| ⬜ Chưa làm | Có trong kiến trúc, chưa có code | Bất kỳ |
| 🚧 Khung/Dở | Có khung hoặc `TODO`, chưa chạy đủ | Bất kỳ |
| 🟡 Chờ kiểm định | Đã code xong, chưa có bằng chứng kiểm định | Agent hoặc người |
| ✅ Đã kiểm định | Có bằng chứng kiểm định trong log: test/lint pass, CI pass, hoặc người review | Agent hoặc người (bắt buộc có bằng chứng) |

## 7. Cấm tuyệt đối (nhắc nhanh)

- Commit/push file bảo mật hoặc dữ liệu cấm: `.env*` (trừ `.env.example`), `kaggle.json`, `credentials*.json`, `*.pem`/`*.key`, token HF/Cloudflare, dump DB, ảnh BDD100K, `*.npy`, `*.onnx`, `*.pt`… **Danh mục đầy đủ: CONSTITUTION SEC-03.** Trước mỗi commit phải chạy `git diff --cached --name-only` để đối chiếu.
- Hard-code lớp/ngưỡng thay vì đọc `shared/constants.json`.
- Pipeline kết nối thẳng Postgres.
- Dùng nhãn tập test để chỉnh ngưỡng hoặc train.
- Tự commit/push, tự xoá dữ liệu, tự sửa `CONSTITUTION.md`.
