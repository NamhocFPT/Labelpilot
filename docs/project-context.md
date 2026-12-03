# project-context.md — Bối cảnh dự án Labelpilot cho AI agent

## 📝 CHANGELOG & REVISION HISTORY
| Ngày | Người thực hiện | Tóm tắt thay đổi | Vị trí thay đổi |
| :--- | :--- | :--- | :--- |
| 2026-12-03 | NamhocFPT (yêu cầu) · Claude agent (soạn) | Tạo file từ SRS rev 13: TL;DR, phạm vi + danh sách KHÔNG làm, role/quyền, thực thể + máy trạng thái, luồng end-to-end ↔ FR, bảng con số nghiệp vụ, ánh xạ module → folder, kế hoạch 3 tuần, 12 điểm lệch SRS ↔ code/Hiến pháp, quy trình làm 1 FR | Toàn bộ file (mới) |

> File này **tóm tắt và hệ thống hoá** SRS cho agent. Khi cần chi tiết một FR thì mở file module trong [`srs/`](srs/README.md); khi file này và SRS lệch nhau thì **SRS thắng**. Luật làm việc: [`../CONSTITUTION.md`](../CONSTITUTION.md). Cách làm: [`../AGENTS.md`](../AGENTS.md).

---

## 0. TL;DR — đọc trong 2 phút

- **Labelpilot** là web tool gán nhãn **segmentation giao thông bán tự động** trên **BDD100K**: YOLO-World tìm box → SAM2 tạo mask → **4 cổng QC** (A dữ liệu vào · B box · C mask + phân luồng · D review của người) → người chỉ sửa object rủi ro → xuất **COCO RLE / YOLO-Seg**, **liên kết trực tiếp với CVAT** (đăng nhập bằng tài khoản CVAT, đồng bộ trạng thái job).
- **Hạn làm: 3 tuần.** 31 FR, trong đó **25 Must** (bắt buộc) và **6 Should** (chỉ làm khi tuần 3 còn thời gian). Mục 5 của SRS (EXT) **ngoài phạm vi**.
- **2 role người dùng:** `Admin` và `Labeler`. Labeler gộp cả annotator lẫn reviewer, và **không review object chính mình đã sửa**. Ngoài ra có `Pipeline`, một job GPU gọi API bằng token.
- **8 class mặc định:** pedestrian, rider, car, truck, bus, train, motorcycle, bicycle. Class do Admin quản lý trong DB, có phiên bản taxonomy (xem điểm lệch G1).
- **Luồng rủi ro:** Xanh (tự chấp nhận) · Vàng (xem nhanh) · Đỏ (sửa kỹ). Hàng đợi sửa: **bị trả lại → Đỏ → Vàng**. Lấy mẫu review: Đỏ 100%, Vàng ~20%, Xanh ~5%.
- **Mỗi task phải gắn với mã FR/NFR.** Làm đúng Luồng chính, A, E, P, N và Tiêu chí chấp nhận của FR đó, **không thêm gì khác** (mục 9).

## 1. Phạm vi

**Trong 3 tuần (theo SRS 1.1):** đăng nhập bằng CVAT, quản lý class, batch và upload, pipeline AI (F02–F08), hàng đợi và editor (F09), review Cổng D, đồng bộ trạng thái job CVAT, dashboard (F11), xuất dataset (F12), tìm kiếm và lọc trên mọi danh sách.

**⛔ KHÔNG làm (trừ khi task ghi rõ mã EXT hoặc người yêu cầu đổi phạm vi):**
- Học máy từ lịch sử chỉnh sửa (Decision Tree, Random Forest của F10). Chỉ **lưu dữ liệu** (FR-EVAL-03).
- Webhook CVAT (EXT-07), gold set ẩn (EXT-08), phân quyền theo từng batch, taxonomy nhiều cấp, thuộc tính theo class, polyline/vùng, gộp/tách class (EXT-01 → 06).
- Các nhãn mở rộng (traffic light, lane, xe ba gác…) dưới dạng tính năng riêng. Chỉ cần **thiết kế không chặn** chúng: bảng `classes` có nhóm cha và loại hình.
- Role thứ ba (annotator/reviewer tách riêng), SQLite, train/fine-tune model, chạy GPU trong API.
- Bất kỳ màn hình, nút, trường, endpoint hay bảng nào **không xuất hiện** trong SRS.

## 2. Role và quyền

| Chức năng | Admin | Labeler | Pipeline |
| :--- | :---: | :---: | :---: |
| Đăng nhập bằng CVAT, đăng xuất | ✅ | ✅ | – (token `X-Pipeline-Token`) |
| Quản lý thành viên + role (`/settings/members`) | ✅ | 403 | – |
| Quản lý class (`/settings/classes`) | ✅ | 403 | đọc class active + prompt qua API |
| Tạo batch, upload, Cổng A | ✅ | – | – |
| Xem batch/ảnh | ✅ (kể cả lớp ground truth) | chỉ xem, **không** thấy GT | – |
| Chạy pipeline | kích hoạt | 403 | thực thi, đẩy kết quả |
| Hàng đợi + editor (sửa mask) | – | ✅ batch được giao | – |
| Review Cổng D | – | ✅ trừ object mình sửa (403) | – |
| Nghiệm thu batch, áp ngưỡng mới | ✅ | – | – |
| Liên kết/đồng bộ CVAT, đổi stage/state tay | ✅ | – | – |
| Dashboard | ✅ | chỉ xem; API GT → 403 | – |
| Xuất dataset | ✅ (batch `accepted`) | – | – |
| Tìm kiếm/lọc | mọi danh sách | Ảnh, Object, Lịch sử review của batch được giao | – |

Map với CVAT: Admin ↔ owner, maintainer · Labeler ↔ supervisor, worker. **Mọi kiểm tra quyền làm ở backend** (NFR-05); ẩn nút ở frontend chỉ để thân thiện, không thay được kiểm tra backend.

## 3. Thực thể và máy trạng thái

Các tên dưới đây lấy đúng từ SRS; dùng đúng chuỗi này trong code, DB, API và test.

**Batch:** `created` → (upload) `ingested` → (chạy pipeline) `processing` → (shard cuối xong) `in_review` → (nghiệm thu) `accepted` **hoặc** `returned` (object lỗi về hàng đợi) → (xuất) `exported`.

**Ảnh (`images`):** `gate_a_status` = đạt / `reject` (kèm lý do `unsupported_format`, `wrong_size`, `duplicate_hash`, `test_leak`); cờ `embedding_missing`; thuộc `split` train / val / test.

**Object:**
```
(pipeline) ──Xanh──▶ auto_accepted ───────────────(nếu được lấy mẫu)──▶ review
           ──Vàng/Đỏ──▶ queued ──(Labeler lấy)──▶ locked ──(Nộp)──▶ submitted ──▶ review
                          ▲   (Bỏ qua / đăng xuất / quá 30 phút)  │
                          └────────────────────────────────────────┘
review: Đạt ──▶ accepted   ·   Trả lại + mã lỗi ──▶ returned (lên đầu hàng đợi người sửa)
Xoá: chỉ đánh dấu deleted (không xoá khỏi DB)
```
`source` của object ∈ `detected | recovered | manual`. Bản sửa trong `annotations` có thể mang nguồn `cvat` khi kéo từ CVAT về (FR-CVAT-04). Cờ thường gặp: `rider_by_rule`, `no_recovery_region`, `small_refined`, `crop_invalid_use_original_box`, `autofix_error`, `auto_fixed`, `embedding_missing`.

**Class:** `active` / `deprecated` (ẩn, không xoá khi đã có object). Mỗi lần đổi class thì phiên bản taxonomy tăng 1. Batch lưu phiên bản taxonomy lúc tạo.

**Job CVAT (bảng map SRS 3.8):**

| Trạng thái Labelpilot | stage | state |
| :--- | :--- | :--- |
| Chưa gán nhãn | annotation | new |
| AI đã xử lý, đang sửa | annotation | in progress |
| Đã gán nhãn | validation | new |
| Đang review | validation | in progress |
| Bị trả lại | validation | rejected |
| Đã duyệt | acceptance | completed |

Trạng thái lệch với CVAT thì **không ghi đè**; đánh dấu `out_of_sync`, cho Admin chọn **Lấy theo CVAT** / **Ghi theo Labelpilot**.

**Bảng SRS nhắc tới:** `sessions`, `events` (**chỉ ghi thêm**, UPDATE/DELETE bị DB từ chối), `images`, `gt_objects`, `annotations`, `qa_reviews`, `classes`, `cvat_links`, `cvat_sync_log`. Ngoài ra cần lưu: thành viên, bộ lọc đã lưu, lịch sử xuất, thí nghiệm V0–V3 (Should). Bảng **đang có** trong code: `batches, images, gt_objects, objects, suggestions, sessions, annotations, events, qa_reviews`.

## 4. Luồng end-to-end ↔ FR

| Giai đoạn | Bước | FR | Folder chính |
| :--- | :--- | :--- | :--- |
| 0 · Nền | Đăng nhập CVAT, thành viên, class | AUTH-01..03, CLS-01 | backend, frontend |
| 1 · Dữ liệu vào | Tạo batch → upload → **Cổng A** → xem batch | DATA-01..03 | backend, frontend |
| 2 · AI | Chạy pipeline theo shard → detect → tìm lại → **Cổng B** → SAM2 + vật nhỏ → **Cổng C** → luồng | AI-01..06 | pipeline, backend (API) |
| 3 · Người | Hàng đợi + khoá → editor → nộp → **Cổng D** review → nghiệm thu | ANN-01..04, REV-01..02 | frontend, backend |
| ↔ CVAT | Liên kết → đẩy kết quả AI → đổi stage/state | CVAT-01..03 (+04, 05 Should) | backend, frontend |
| 4 · Đầu ra | Dashboard chỉ số → xuất COCO/YOLO-Seg | EVAL-01 (+02, 03), EXP-01 (+02) | backend, frontend |
| Mọi danh sách | Tìm/lọc/sắp xếp/phân trang | SRCH-01 (+02) | backend, frontend |

Vòng tự điều chỉnh: lỗi luồng Xanh > 5% ở Cổng D → **đề xuất** siết ngưỡng Xanh ở Cổng C. Admin bấm **Áp dụng ngưỡng mới** thì ngưỡng mới áp dụng cho lần chạy pipeline sau.

## 5. Con số nghiệp vụ (dùng đúng, không tự đổi)

Mọi giá trị **ngưỡng QC, tỷ lệ lấy mẫu, danh sách class** phải đọc từ cấu hình/DB, không hard-code (NFR-14). Giá trị khởi đầu:

| Nhóm | Giá trị | FR | Đã có ở |
| :--- | :--- | :--- | :--- |
| Phiên | cookie HttpOnly 8 giờ · CVAT timeout 10 s · sai mật khẩu 5 lần/10 phút → khoá form 5 phút | AUTH-01, 02 | – |
| Upload | ảnh 1280×720 · ≤ 20 MB/ảnh · ZIP ≤ 2 GB · .jpg/.png/.zip | DATA-02 | `gate_a.py` (`EXPECTED_SIZE`) |
| Danh sách | 25/50/100 dòng, mặc định 50 · debounce 300 ms · ≤ 1 s với 10.000 object | SRCH-01, NFR-02 | – |
| Pipeline | shard 200 ảnh · cảnh báo khi 30 phút không có shard mới | AI-01 | `config.py` (`SHARD_SIZE`) |
| Detect | conf 0.25 · rider: pedestrian IoU > 0.3 với bicycle/motorcycle | AI-02 | `config.py`, `detect.py` |
| Tìm lại | conf 0.08 · ảnh đêm tăng sáng · thời gian thêm ≤ 50% lần 1 | AI-03 | `config.py` (`RECOVER_CONF`, `NIGHT_GAMMA`) |
| Vật nhỏ | < 32×32 px · crop ×4 · upload embedding thử lại 3 lần | AI-04 | `constants.json`, `config.py` |
| Cổng B | NMS 0.6 · recovered IoU < 0.5 với detected | AI-05 | `config.py`, `constants.json` |
| Cổng C | tự sửa ≤ 3 lần · rủi ro +0.15 vật nhỏ, +0.10 đêm, +0.15 recovered | AI-06 | `constants.json`, `gate_c.py` |
| Hàng đợi | khoá 30 phút · `SELECT … FOR UPDATE SKIP LOCKED` | ANN-01 | `annotate.py` (đã có skip locked) |
| Editor | mask ≤ 100 ms WebGPU / ≤ 500 ms WASM · mở object kế ≤ 1.5 s | ANN-02, NFR-01, 03 | – |
| Review | mẫu Đỏ 100% · Vàng ~20% · Xanh ~5% · Đạt IoU ≥ 0.9 (nhỏ/che ≥ 0.8) · lệch mẫu ≤ 2 điểm % | REV-01 | `constants.json` |
| Nghiệm thu | lỗi batch ≤ 5% · lỗi Xanh > 5% → đề xuất siết | REV-02 | `constants.json` |
| CVAT | 50 ảnh/job khi tạo task | CVAT-01 | – |
| Dashboard | < 30 object đã review → "Chưa đủ dữ liệu" | EVAL-01 | – |
| Xuất | link tải hết hạn 24 giờ | EXP-01 | – |

5 mã lỗi review: `missing_region` (Thiếu vùng), `extra_region` (Thừa vùng), `wrong_class` (Sai class), `missed_object` (Bỏ sót object), `merge_split` (Gộp/tách sai); đã có trong `shared/constants.json`.

## 6. Module → folder → file SRS

| Module | FR | backend | frontend | pipeline | SRS |
| :--- | :--- | :--- | :--- | :--- | :--- |
| AUTH | 01–03 | route auth + members, client CVAT (chưa có) | `/login`, `/settings/members` (chưa có) | – | [01-auth](srs/01-auth.md) |
| CLS | 01 | bảng + route `classes` (chưa có) | `/settings/classes` (chưa có) | lấy class qua API | [02-cls](srs/02-cls.md) |
| DATA | 01–03 | `routes/batches.py`, `services/gate_a.py`, `storage.py` | `pages/admin/BatchesPage.tsx`, `/batches/:id` | – | [03-data](srs/03-data.md) |
| SRCH | 01–02 | tham số list chung cho mọi endpoint | component tìm/lọc dùng chung | – | [04-srch](srs/04-srch.md) |
| AI | 01–06 | `routes/pipeline.py` | panel tiến độ shard | `m26_pipeline/*` | [05-ai](srs/05-ai.md) |
| ANN | 01–04 | `routes/annotate.py`, `services/submit_validation.py` | `pages/annotator/`, `sam2/decoder.ts`, `components/` | – | [06-ann](srs/06-ann.md) |
| REV | 01–02 | `routes/review.py`, `services/gate_d.py` | `pages/reviewer/` | – | [07-rev](srs/07-rev.md) |
| CVAT | 01–05 | client + `cvat_links`, `cvat_sync_log` (chưa có) | tab Job CVAT, nhật ký | – | [08-cvat](srs/08-cvat.md) |
| EVAL | 01–03 | `routes/export.py::batch_stats` | `pages/dashboard/` | notebook phân tích | [09-eval](srs/09-eval.md) |
| EXP | 01–02 | `routes/export.py::export_coco`, `services/coco_export.py` | modal Xuất | – | [10-exp](srs/10-exp.md) |

Đặt file mới theo [`git-workflow.md`](git-workflow.md) mục 1 (STRUCT-02).

## 7. Kế hoạch 3 tuần (SRS mục 6)

| Tuần | Must |
| :--- | :--- |
| 1 · Nền tảng + pipeline cơ bản | AUTH-01, 02, 03 · CLS-01 · DATA-01, 02, 03 · AI-01, 02, 05 |
| 2 · Cải tiến AI + editor + CVAT đẩy | AI-03, 04, 06 · ANN-01, 02, 03, 04 · CVAT-01, 02 |
| 3 · Review, CVAT trạng thái, dashboard, xuất | SRCH-01 · REV-01, 02 · CVAT-03 · EVAL-01 · EXP-01 |
| 3+ · Should (chỉ khi còn thời gian) | SRCH-02 · CVAT-04, 05 · EVAL-02, 03 · EXP-02 |

Không bắt đầu FR của tuần sau khi FR Must của tuần hiện tại chưa ✅, trừ khi người yêu cầu chỉ định.

## 8. ⚠️ Điểm lệch SRS ↔ code/Hiến pháp (phải chốt trước khi code phần liên quan)

Agent **không tự quyết** các điểm này (R0-2). Gặp task chạm tới thì nêu mã G và hỏi. Đã chốt thì ghi quyết định vào ADR hoặc cột "Quyết định" dưới đây.

| Mã | SRS yêu cầu | Hiện tại | Đề xuất | Quyết định |
| :--- | :--- | :--- | :--- | :--- |
| G1 | Class do Admin quản lý trong **bảng `classes`**, có phiên bản taxonomy | Hiến pháp **CONST-01**: class chỉ trong `shared/constants.json`; frontend/pipeline đọc file này | `constants.json` chỉ là **seed mặc định** + ngưỡng khởi đầu; lúc chạy, class lấy từ DB qua API. Cần sửa CONST-01 + ADR | _chưa chốt_ |
| G2 | 2 role `Admin`, `Labeler` | `sessions.role` = `admin, annotator, reviewer`; AGENTS/README nhắc 4 vai trò trang | Giữ folder trang theo chức năng (`admin/ annotator/ reviewer/ dashboard/`), quyền theo 2 role | _chưa chốt_ |
| G3 | Đăng nhập bằng CVAT (PAT hoặc username/password), session riêng | Không có auth; `AnnotatePage` dùng `USER_ID` giả; `.env.example` thiếu `CVAT_URL`, khoá mã hoá token | Thêm biến + client CVAT ở tuần 1 | _chưa chốt_ |
| G4 | Xuất **COCO và YOLO-Seg** | Chỉ COCO trong code/tài liệu | Thêm YOLO-Seg trong FR-EXP-01 | _chưa chốt_ |
| G5 | Mã lý do Cổng A: `unsupported_format`, `wrong_size`, `duplicate_hash`, `test_leak` | Code: `unreadable_image`, `wrong_size_{w}x{h}`, `test_leak_into_calibration` | Đổi về đúng mã SRS (kích thước để ở trường riêng) | _chưa chốt_ |
| G6 | Ngưỡng QC đọc từ cấu hình/DB; Admin áp ngưỡng mới cho lần chạy sau | `pipeline/config.py` hard-code `DET_CONF`, `NMS_IOU`, `C1_*`, `C3_GOOD`… | Pipeline lấy ngưỡng hiện hành qua API khi bắt đầu chạy | _chưa chốt_ |
| G7 | Trạng thái batch: created, ingested, processing, in_review, accepted, returned, exported | Model chỉ có `status` mặc định `created`, chưa có luồng chuyển | Thêm luồng chuyển theo mục 3 | _chưa chốt_ |
| G8 | Trạng thái object: queued, locked, submitted, auto_accepted, accepted, returned, deleted | Code dùng queued, locked, submitted | Bổ sung theo mục 3 | _chưa chốt_ |
| G9 | Hàng đợi: **bị trả lại → Đỏ → Vàng** | `annotate.py` sắp theo luồng + rủi ro, chưa ưu tiên `returned` | Sửa thứ tự trong FR-ANN-01 | _chưa chốt_ |
| G10 | `events` chỉ ghi thêm ở mức DB (NFR-07) | Chưa có ràng buộc | Trigger/permission Postgres trong migration đầu | _chưa chốt_ |
| G11 | Gold set là EXT-08 (ngoài phạm vi) | `constants.json` có `review_sampling.gold = 0.05` | Để nguyên giá trị nhưng không dùng; hoặc xoá | _chưa chốt_ |
| G12 | Tài liệu cũ (`docs/architecture.md`, `qc-gates.md`, `data-model.md`, `api.md`) viết trước SRS | Chưa có CVAT, auth, classes, YOLO-Seg | Cập nhật dần theo từng FR (ARCH-05, 06) | _chưa chốt_ |

## 9. Quy trình làm MỘT FR (chống lan man)

1. **Task phải có mã** FR/NFR, ví dụ "làm FR-DATA-02". Không có mã thì hỏi người yêu cầu mã nào. Task ngoài SRS thì hỏi trước khi làm.
2. **Đọc đúng phạm vi:** file này + **một** file module trong `srs/` + `spec.md` của folder sẽ sửa. Không đọc cả SRS, không quét cả repo.
3. **Kiểm tra điều kiện:** đúng nhánh (R0-7), FR thuộc tuần hiện tại, các FR tiền đề đã xong, điểm lệch G liên quan đã chốt.
4. **Lập plan theo đúng khung FR:** liệt kê Luồng chính, A1..An, E1..En sẽ làm, file::hàm sẽ sửa, test cho từng P và N. Task nhiều folder thì chờ duyệt plan.
5. **Code đúng chữ của SRS:**
   - Thông báo UI, tên nút, phím tắt, mã lỗi, tên trạng thái **copy nguyên văn** từ SRS.
   - Chỉ làm các màn hình, nút và trường có trong mục "Màn hình & nút".
   - Không tự thêm bộ lọc, cột, cài đặt hay "cải tiến" ngoài FR.
6. **Test bám ca kiểm thử:**
   - Mỗi `P` và `N` của FR là một test, đặt tên `test_<fr>_<p|n><số>`, ví dụ `test_fr_data_02_n3_test_leak`.
   - "Tiêu chí chấp nhận" phải thành assertion, hoặc phép đo có ghi kết quả.
7. **Ghi mã FR** vào docstring/comment ở hàm chính, thân commit (`Refs: FR-DATA-02`), dòng WORK LOG và cột "Trạng thái code" ở [`srs/README.md`](srs/README.md).
8. **Xong FR khi:** đủ Luồng chính + A + E, mọi P/N có test pass, Tiêu chí chấp nhận đạt, NFR liên quan đã kiểm tra, `spec.md` + README + `docs/api.md`/`data-model.md` cập nhật, không có file SEC-03.

## 10. Thuật ngữ nhanh

Batch (lô ảnh có mục tiêu + ngân sách giờ công) · Object (đối tượng cần mask) · Luồng/lane (Xanh/Vàng/Đỏ) · Cổng A–D (dữ liệu vào, box, mask, review) · Job CVAT (`stage` + `state`) · PAT (Personal Access Token của CVAT) · RLE (định dạng nén mask COCO) · F01–F12 (chức năng gốc trong tài liệu SmartSeg) · V0–V3 (thủ công · SAM2 + người cho prompt · YOLO-World + SAM2 nguyên bản · bản có cải tiến).
