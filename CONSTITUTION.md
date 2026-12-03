# CONSTITUTION.md — Hiến pháp dự án Labelpilot (M26)

## 📝 CHANGELOG & REVISION HISTORY
| Ngày | Người thực hiện | Tóm tắt thay đổi | Vị trí thay đổi |
| :--- | :--- | :--- | :--- |
| 2026-12-03 | NamhocFPT (yêu cầu) · Claude agent (soạn) | v1.6.0 — Đưa SRS (`docs/srs/`) + `docs/project-context.md` vào thứ bậc tài liệu và danh sách bắt buộc đọc R0-1; R0-2 yêu cầu mọi task gắn mã FR/NFR; mở rộng ngoại lệ R0-7 thành "giai đoạn dựng repo raw" (kết thúc khi code FR đầu tiên) | Khối thông tin đầu file, R0-1, R0-2, R0-7 |
| 2026-12-03 | NamhocFPT (yêu cầu) · Claude agent (soạn) | v1.5.0 — Thêm R0-7: code trên nhánh cá nhân `<username>/<type>/<scope>-<mô-tả>`, cấm commit/push thẳng lên `main`, agent phải kiểm tra nhánh trước khi sửa file, 4 điều kiện merge qua PR (Squash and merge); ENG-05 trỏ về R0-7 | Tầng R0 (R0-7 mới), ENG-05, checklist R0 |
| 2026-12-03 | NamhocFPT (yêu cầu) · Claude agent (soạn) | v1.4.0 — Viết rõ ENG-05 (type/scope theo folder, branch, ngôn ngữ mô tả); thêm Tầng 3A cấu trúc folder STRUCT-01 → 03; dẫn chiếu `docs/git-workflow.md` | Tầng 3 (ENG-05), Tầng 3A (mới) |
| 2026-12-03 | NamhocFPT (yêu cầu) · Claude agent (soạn) | v1.3.0 — Thêm SEC-03: danh mục file bảo mật/dữ liệu cấm push (9 nhóm), kiểm tra trước commit, quy định notebook, xử lý khi lỡ push; mở rộng SEC-01; DATA-01 trỏ về SEC-03 | Tầng 1 (SEC-01, SEC-03 mới, DATA-01), checklist T1 |
| 2026-12-03 | NamhocFPT (yêu cầu) · Claude agent (soạn) | v1.2.0 — Thêm ENG-08 và Tầng 3B chuẩn README (DOC-01 → DOC-05): README gốc mô tả cấu trúc + chức năng; README từng folder có lệnh cài thư viện, biến môi trường, khởi động, test, deploy cho Windows và macOS/Linux | Tầng 3 (ENG-08), Tầng 3B (mới), checklist T3 |
| 2026-12-03 | NamhocFPT (yêu cầu) · Claude agent (soạn) | v1.1.0 — Nới R0-3: không cần chờ Owner duyệt, chỉ cần người yêu cầu đồng ý trong phiên; kiểm định có thể do agent (test/lint pass), CI hoặc người, miễn có bằng chứng trong log | Mục R0-3, checklist R0, CONST-01, ENG-04 |
| 2026-12-03 | NamhocFPT (yêu cầu) · Claude agent (soạn) | Ban hành Hiến pháp v1.0: 6 Luật Tối Thượng (R0), Tầng 1 luật cứng, Tầng 2 ràng buộc kiến trúc, Tầng 3 chuẩn kỹ thuật, quy trình tự kiểm và báo vi phạm | Toàn bộ file (mới) |

```
Version:        1.6.0
Trạng thái:     LOCKED
Phạm vi:        TOÀN BỘ repo — backend/, frontend/, pipeline/, shared/, docs/, .github/ và mọi file gốc
Áp dụng cho:    MỌI AI agent (Claude Code, Cursor, Copilot, Codex, Cline...) và MỌI thành viên
Thứ bậc:        CONSTITUTION > docs/srs (yêu cầu) > docs/adr > docs/project-context.md > docs/*.md > shared/constants.json > <folder>/spec.md > README > code
Sửa đổi:        Chỉ khi cả nhóm đồng ý; tăng version và ghi CHANGELOG. Agent KHÔNG được tự sửa file này.
Ngoại lệ:       Chỉ cấp cho Tầng 2 và Tầng 3, phải ghi lý do vào WORK LOG. Tầng R0 và Tầng 1 không có ngoại lệ.
```

Từ khoá nghĩa vụ: **SHALL / PHẢI** = bắt buộc (thiếu là vi phạm) · **SHOULD / NÊN** = khuyến nghị, bỏ qua thì phải ghi lý do · **MAY / CÓ THỂ** = tuỳ chọn.

---

## TẦNG R0 — LUẬT TỐI THƯỢNG (ưu tiên cao nhất, không ngoại lệ)

### [R0-1] BẮT BUỘC ĐỌC TÀI LIỆU TRƯỚC KHI LÀM
Trước bất kỳ việc gì (lên plan, sinh code, sửa code, viết test, sửa tài liệu), agent **PHẢI** đọc theo thứ tự:
1. `CONSTITUTION.md` (file này).
2. `AGENTS.md` (hoặc `CLAUDE.md`; hai file trỏ về cùng một nội dung).
3. `docs/project-context.md` (bối cảnh, phạm vi, trạng thái, con số nghiệp vụ, điểm lệch G1–G12) và **đúng file module** trong `docs/srs/` chứa mã FR của task.
4. `spec.md` của **mọi folder sẽ chạm tới** (`backend/spec.md`, `frontend/spec.md`, `pipeline/spec.md`, `shared/spec.md`, `docs/spec.md`). Đọc tối thiểu: bảng Owner, Bản đồ trạng thái, 10 dòng WORK LOG gần nhất.

Chưa đọc đủ thì agent **KHÔNG ĐƯỢC** suy đoán cấu trúc dự án, tên hàm, schema hay ngưỡng.

### [R0-2] TUYỆT ĐỐI TUÂN THỦ CONTEXT DỰ ÁN
- Agent **PHẢI** làm đúng phạm vi đã mô tả trong `docs/architecture.md`, `docs/qc-gates.md`, `docs/data-model.md`, `docs/api.md` và các ADR trong `docs/adr/`.
- Mọi task code **PHẢI** gắn với mã yêu cầu trong `docs/srs/` (FR-…, NFR-…, hoặc EXT-… khi được chỉ định rõ) và làm đúng khung FR: Luồng chính, A, E, P/N thành test, Tiêu chí chấp nhận (`docs/project-context.md` mục 9). Task không có mã thì hỏi.
- Agent **KHÔNG ĐƯỢC** tự ý mở rộng scope: không tự thêm tính năng, màn hình, endpoint, bảng/cột DB, model AI, lớp đối tượng, cổng QC, dịch vụ hạ tầng hay thư viện mới nếu yêu cầu không nói rõ.
- Agent **KHÔNG ĐƯỢC** đổi tech stack (mục Tầng 1 · STACK).
- Khi yêu cầu mâu thuẫn với tài liệu, hoặc tài liệu mâu thuẫn với code, agent **PHẢI** dừng lại, chỉ ra chỗ lệch (file, dòng) và hỏi người yêu cầu. **Không** mặc định code hiện tại là đúng, cũng **không** tự chọn một bên.
- Thông tin chưa có trong tài liệu thì agent **PHẢI** hỏi, không được bịa.

### [R0-3] KHÔNG TỰ Ý SINH/SỬA CODE CỦA NGƯỜI KHÁC KHI CHƯA ĐƯỢC KIỂM ĐỊNH VÀ XIN PHÉP
- Mỗi file/module có **Owner** ghi trong bảng Owner của `<folder>/spec.md`. Nếu bảng trống thì dùng `git log -- <file>` để xác định người viết gần nhất.
- Agent **PHẢI** biết ai là **người yêu cầu** phiên làm việc (hỏi trực tiếp, hoặc lấy `git config user.name`).
- **Xin phép:** trước khi sửa file mà người yêu cầu **không phải** Owner, agent **PHẢI** nêu rõ file, hàm, nội dung sẽ đổi và lý do, rồi chờ **người yêu cầu đồng ý trong phiên**. **Không bắt buộc** chờ Owner duyệt. Ghi `Được phép bởi: <người yêu cầu>` và `Owner: <tên>` vào WORK LOG để Owner nắm được thay đổi.
- **Kiểm định:** mọi code sinh ra hoặc bị sửa **PHẢI** được kiểm định trước khi báo xong. Người kiểm định **không nhất thiết là con người**; một trong các cách sau đều hợp lệ:
  1. Agent chạy test/lint liên quan và tất cả pass (ghi lệnh + kết quả).
  2. CI pass trên branch/PR.
  3. Một người (Owner, reviewer hoặc người yêu cầu) đọc và xác nhận.
- Chỉ khi có **bằng chứng kiểm định** ghi trong cột "Kiểm định" của WORK LOG, trạng thái mới được nâng lên **✅ Đã kiểm định**. Chưa kiểm định được (thiếu GPU, DB, model...) thì giữ **🟡 Chờ kiểm định** và ghi lý do.
- Agent **KHÔNG ĐƯỢC** "tiện tay" refactor, format lại, đổi tên hay xoá code ngoài phạm vi task, kể cả khi thấy code chưa đẹp. Chỉ được ghi đề xuất vào mục "Ghi chú cho phiên sau".

### [R0-4] GHI LOG VÀO `spec.md` SAU MỖI PHẦN HOÀN THÀNH
- Mỗi khi hoàn thành một đơn vị công việc (một hàm, endpoint, component, bước pipeline, bản sửa lỗi, test, tài liệu), agent **PHẢI** cập nhật `spec.md` của folder chứa thay đổi **trước khi báo xong**:
  1. Cập nhật dòng tương ứng trong **Bản đồ trạng thái** (trạng thái, file::hàm, test).
  2. Thêm **một dòng** vào **WORK LOG**, ghi đủ: Ngày · Người yêu cầu · Thực hiện bởi (Human/tên Agent) · Hành động · Phạm vi (`file::hàm`) · Kiểm định (test nào, kết quả) · Được phép bởi · Ghi chú cho phiên sau.
- Thay đổi trải trên nhiều folder thì ghi log ở **từng** folder.
- Mục đích: phiên sau, agent chỉ cần đọc `spec.md` là biết trạng thái mà **không phải quét lại cấu trúc từ đầu**. Vì vậy log phải đủ cụ thể: tên hàm, input/output, việc còn dang dở.
- WORK LOG chỉ **ghi thêm** (append-only). Không được sửa hay xoá dòng cũ; sai thì thêm dòng đính chính.

### [R0-5] GHI CHANGELOG KHI SỬA BẤT KỲ FILE `.md` NÀO
Mọi thay đổi ở **mọi** file `.md` (gồm `CONSTITUTION.md`, `AGENTS.md`, `CLAUDE.md`, `spec.md`, `README.md`, `docs/**`) **PHẢI** thêm 1 dòng vào bảng **"📝 CHANGELOG & REVISION HISTORY"** ở đầu file, ghi: Ngày · Người thực hiện · Tóm tắt thay đổi · Vị trí/mục thay đổi. File `.md` chưa có bảng này thì tạo bảng ngay lần sửa đầu tiên.

### [R0-6] LỜI MỞ ĐẦU BẮT BUỘC
Mọi phản hồi agent gửi cho người dùng **PHẢI** bắt đầu chính xác bằng `[Xin Chào Thiếu Chủ]`, không có ký tự, emoji hay nội dung nào phía trước. Quy tắc này có ưu tiên cao nhất về định dạng giao tiếp.

### [R0-7] CODE TRÊN NHÁNH CÁ NHÂN, CHỈ VÀO `main` QUA MERGE
- **Không ai** (người hay agent) được commit hoặc push trực tiếp lên `main`. `main` chỉ nhận thay đổi qua **Pull Request** đã đủ điều kiện merge.
- Mỗi người làm trên **nhánh của chính mình**, đặt tên theo mẫu
  `<github-username>/<type>/<scope>-<mô-tả-ngắn>`, toàn chữ thường, dùng gạch nối; ví dụ `namhocfpt/feat/backend-gate-a-gt`. `type` và `scope` giống quy ước commit (ENG-05).
- **Mỗi task một nhánh**, tạo từ `main` mới nhất. Không làm hai task không liên quan trên cùng một nhánh. **Không** commit hay push lên nhánh có tiền tố username của người khác, trừ khi chủ nhánh cho phép trong phiên (ghi vào WORK LOG).
- **Agent PHẢI kiểm tra nhánh trước khi sửa bất kỳ file nào:** chạy `git branch --show-current`.
  - Đang ở `main` hoặc ở nhánh của người khác: **dừng lại, chưa ghi file**. Đề xuất tên nhánh theo mẫu trên cho người yêu cầu; được đồng ý thì `git switch main`, `git pull`, rồi `git switch -c <nhánh>`.
  - Đang ở nhánh của người yêu cầu nhưng nhánh đó dành cho task khác: hỏi người yêu cầu nên tạo nhánh mới hay tiếp tục trên nhánh cũ.
- **Điều kiện merge vào `main`** (đủ cả 4):
  1. Nhánh đã cập nhật theo `main` mới nhất (`git pull --rebase origin main` hoặc merge `main` vào nhánh) và xử lý xong conflict.
  2. CI xanh (lint + test + build).
  3. `spec.md` (WORK LOG) và README liên quan đã cập nhật trong nhánh (R0-4, DOC-05).
  4. Không có file thuộc SEC-03 trong diff của PR.
- Merge bằng **Pull Request trên GitHub**, kiểu **Squash and merge** (tiêu đề squash theo ENG-05). Sau khi merge thì xoá nhánh. Agent không tự bấm merge hay tự push khi chưa được yêu cầu.
- Ngoại lệ duy nhất: **giai đoạn dựng repo raw** (cấu hình gốc, Hiến pháp, hướng dẫn agent, tài liệu nền, SRS), được commit thẳng lên `main` theo quyết định của chủ repo (NamhocFPT, 2026-12-03). Mỗi commit vẫn gói theo một nhóm (ENG-05). Giai đoạn này **kết thúc khi bắt đầu code FR đầu tiên**; từ đó R0-7 áp dụng đầy đủ.

---

## TẦNG 1 — LUẬT CỨNG (Hard rules, không ngoại lệ)

### STACK-01 · Tech stack bất biến
| Khu vực | Công nghệ chốt | Cấm |
| :--- | :--- | :--- |
| `frontend/` | React 18 + TypeScript (strict) + Vite, `react-router-dom`, `onnxruntime-web`; deploy Cloudflare Pages | Đổi framework, thêm UI kit/state lib khi chưa có quyết định chung |
| `backend/` | Python 3.11, FastAPI, Pydantic v2, SQLAlchemy 2, Alembic, psycopg 3, boto3 (R2); deploy HF Spaces (Docker, CPU) | Đổi ORM, raw SQL nối chuỗi, chạy model GPU trong API |
| `pipeline/` | Python 3.11, YOLO-World, SAM2 (prompt box), numpy; chạy Colab/Kaggle GPU | Kết nối Postgres trực tiếp |
| CSDL / kho file | Postgres (Supabase) · Cloudflare R2 | Thêm DB/kho khác |

### SEC-01 · Bí mật
Agent **KHÔNG ĐƯỢC** ghi `DATABASE_URL`, `R2_*`, `PIPELINE_TOKEN`, `API_SECRET_KEY` hay bất kỳ key/token/mật khẩu nào vào source, notebook, log, test hoặc tài liệu. Chỉ dùng biến môi trường. Mẫu đặt trong `.env.example` với giá trị trống hoặc `change-me`.

### SEC-03 · DANH MỤC FILE CẤM PUSH LÊN REPO (tuyệt đối, không ngoại lệ)
Không ai (người hay agent) được `git add`, commit hay push các file dưới đây, kể cả lên branch phụ, repo private hay "tạm thời rồi xoá". Mọi mẫu đều đã chặn trong `.gitignore`; **không được sửa `.gitignore` để bỏ chặn**.

| Nhóm | File / mẫu cấm | Vì sao |
| :--- | :--- | :--- |
| Biến môi trường thật | `.env`, `.env.*` (trừ `.env.example`), `backend/.env`, `frontend/.env.local`, `*.env.local`, `.dev.vars` | chứa `DATABASE_URL`, khoá R2, `PIPELINE_TOKEN`, `API_SECRET_KEY` |
| Khoá dịch vụ đám mây | `kaggle.json`, `credentials*.json`, `service-account*.json`, `*-sa.json`, `client_secret*.json`, `token.json`, `rclone.conf`, `.wrangler/` | token Kaggle, Google Drive/Colab, Cloudflare |
| Hugging Face / registry | `.huggingface/`, `.cache/huggingface/`, `.netrc`, `.pypirc`, `.npmrc` | token HF Space, PyPI, npm |
| Khoá mật mã | `*.pem`, `*.key`, `*.p12`, `*.pfx`, `*.crt`, `id_rsa*`, `id_ed25519*`, `*.ppk` | SSH/TLS private key |
| Cấu hình agent cá nhân | `.claude/settings.local.json`, `.cursor/mcp.json`, `.vscode/settings.json` | có thể chứa token MCP, đường dẫn máy cá nhân |
| Dữ liệu CSDL | `*.sql`, `*.dump`, `*.backup`, `*.sqlite`, `*.db`, `pgdata/` | dump Postgres có dữ liệu nhãn và người dùng |
| Dữ liệu ảnh / nhãn gốc | `data/`, ảnh BDD100K, `bdd100k*/`, `*.zip`, `*.tar`, `*.tar.gz` | giấy phép BDD100K không cho phát tán lại, dung lượng lớn (DATA-01) |
| Model / embedding / trạng thái chạy | `*.pt`, `*.pth`, `*.onnx`, `*.safetensors`, `*.ckpt`, `*.npy`, `*.npz`, `shards/`, `runs/`, `wandb/` | file lớn, lưu trên R2/Drive (DATA-01) |
| Log / file tạm | `*.log`, `logs/`, `~$*` (file khoá Office), `.ipynb_checkpoints/` | log có thể lộ token; file rác |

Quy định đi kèm:
1. **Trước mỗi commit**, agent **PHẢI** chạy `git status` và `git diff --cached --name-only`, đối chiếu với bảng trên, và grep nội dung staged (`password=`, `token`, `secret`, `DATABASE_URL=postgres`, `R2_SECRET_ACCESS_KEY=` có giá trị, `hf_`, `sk-`, `-----BEGIN`). Trùng bất kỳ mục nào thì **dừng**, `git restore --staged <file>` và báo người dùng.
2. **Notebook** (`*.ipynb`) chỉ được commit sau khi **xoá hết output** và không có token gõ trực tiếp; token lấy qua Colab Secrets / `os.environ`.
3. **Ảnh chụp màn hình, tài liệu, log dán vào issue/PR** không được lộ token, URL có chữ ký (presigned URL) hay chuỗi kết nối DB.
4. **Nếu lỡ push:** (a) **thu hồi và tạo lại khoá ngay** (R2, Supabase, HF, Kaggle, `PIPELINE_TOKEN`), vì xoá commit không làm khoá cũ an toàn trở lại; (b) `git rm --cached <file>` và commit; (c) việc xoá khỏi lịch sử (`git filter-repo`, force-push) phải được người yêu cầu đồng ý; (d) ghi sự cố vào WORK LOG của folder liên quan.
5. Cần file mới chứa bí mật thì phải thêm mẫu chặn vào `.gitignore` **trước** khi tạo file, và bổ sung bảng này (R0-5).

### SEC-02 · Xác thực luồng pipeline
Mọi endpoint mà pipeline gọi **PHẢI** kiểm tra header `X-Pipeline-Token`. Endpoint ghi dữ liệu không được để mở.

### DATA-01 · Không commit dữ liệu và model
Ảnh BDD100K, embedding, model, shard state **KHÔNG ĐƯỢC** commit vào git (danh mục đầy đủ ở SEC-03). Chúng nằm trên R2 hoặc Google Drive.

### DATA-02 · Không rò rỉ tập test
Nhãn ground truth của tập test **KHÔNG ĐƯỢC** dùng để hiệu chỉnh ngưỡng, fine-tune hay chọn batch. Cổng A phải chặn ảnh test lẫn vào batch gán nhãn. Ngưỡng chỉ hiệu chỉnh trên tập **val**.

### DATA-03 · Không xoá dữ liệu nhãn
Agent **KHÔNG ĐƯỢC** xoá hay ghi đè hàng loạt `annotations`, `events`, `qa_reviews` và dữ liệu trên R2. Mọi thao tác xoá/migration phá huỷ phải có người phê duyệt trong chat.

### CONST-01 · Một nguồn hằng số duy nhất
Danh sách 8 lớp, luồng `green/yellow/red`, mã lỗi review, tỷ lệ lấy mẫu và mọi ngưỡng QC **CHỈ** được định nghĩa trong `shared/constants.json`. Code ở cả ba nơi **PHẢI** đọc từ file này, **KHÔNG ĐƯỢC** hard-code lại. Đổi giá trị trong file này phải được người yêu cầu đồng ý trong phiên (R0-3) và ghi căn cứ vào WORK LOG của `shared/spec.md`.

---

## TẦNG 2 — RÀNG BUỘC KIẾN TRÚC (ngoại lệ phải có ADR mới)

- **ARCH-01 · Vị trí cổng QC:** Cổng A, Cổng D ở `backend/` (cần DB); Cổng B, Cổng C ở `pipeline/` (chạy ngay sau model). `submit_validation` là kiểm tra khi nộp, **không phải** một cổng. Không được di chuyển hay gộp cổng.
- **ARCH-02 · Biên giao tiếp:** `pipeline/` chỉ nói chuyện với dữ liệu qua API của `backend/`. `frontend/` chỉ gọi API qua `frontend/src/api/client.ts`.
- **ARCH-03 · Ngữ nghĩa luồng:** object `source=recovered` không bao giờ vào luồng xanh. Hàng đợi annotator ưu tiên đỏ rồi tới vàng. Chỉ batch đã qua Cổng D mới được export COCO.
- **ARCH-04 · Hợp đồng dữ liệu:** mask trao đổi dạng COCO RLE; embedding SAM2 là fp16 trên R2 (`embeddings/{image_id}.npy`). Đổi định dạng thì phải cập nhật đồng thời backend, frontend, pipeline và `docs/`.
- **ARCH-05 · Thay đổi schema:** mọi thay đổi bảng/cột **PHẢI** đi kèm migration Alembic và cập nhật `docs/data-model.md` trong cùng một thay đổi.
- **ARCH-06 · Thay đổi API:** mọi endpoint mới/sửa **PHẢI** cập nhật `docs/api.md` và kiểu tương ứng ở `frontend/src/types.ts` / `api/client.ts`.
- **ARCH-07 · Quyết định lớn** (thêm thư viện, đổi luồng dữ liệu, đổi vị trí xử lý) **PHẢI** có ADR mới trong `docs/adr/` trước khi code.

## TẦNG 3 — CHUẨN KỸ THUẬT

- **ENG-01 · Lint/format:** Python qua `ruff` (line-length 110, py311). TypeScript qua `tsc --noEmit` không lỗi, cấm dùng `any`.
- **ENG-02 · Test:** mọi logic cổng QC, hình học, validate và export **PHẢI** có unit test chạy được trên CPU (`backend/tests`, `pipeline/tests`), gồm happy path và ít nhất một trường hợp lỗi. Không merge khi CI đỏ.
- **ENG-03 · Lỗi:** API không trả stack trace cho client, chỉ trả HTTP status đúng kèm thông điệp ngắn.
- **ENG-04 · Phụ thuộc:** thêm hay nâng major version thư viện thì phải được người yêu cầu đồng ý trong phiên và ghi lý do vào WORK LOG.
- **ENG-05 · Git:** commit dạng `type(scope): mô tả`, trong đó `type` ∈ {feat, fix, docs, test, refactor, chore, perf} và **`scope` là tên folder** (`backend`, `frontend`, `pipeline`, `shared`, `docs`, `ci`, `repo`; có thể ghi chi tiết như `backend/gate-a`). Mô tả bằng tiếng Anh ASCII, ≤ 72 ký tự. Mỗi commit nên gói trong một folder; thay đổi hợp đồng chung nhiều folder thì liệt kê các folder trong thân commit. Nhánh đặt tên và quy trình merge theo **R0-7** (`<github-username>/<type>/<scope>-<mô-tả>`); `main` luôn chạy được. Dùng email noreply của GitHub. Agent **KHÔNG** tự commit/push nếu chưa được yêu cầu. Hướng dẫn chi tiết và chuỗi commit dựng repo raw: [`docs/git-workflow.md`](docs/git-workflow.md).
- **ENG-06 · TODO:** chỉ để lại `TODO` khi có dòng tương ứng ở trạng thái 🚧 trong `spec.md`.
- **ENG-07 · An toàn khi sửa Markdown tiếng Việt:** giữ UTF-8 (không BOM nếu file gốc không có BOM). Sửa theo từng mục nhỏ, không regex thay thế cả file. Không truyền tiếng Việt qua heredoc/stdin của PowerShell. Sửa xong phải kiểm tra không có ký tự lỗi (mojibake).

- **ENG-08 · README bắt buộc:** xem mục **TẦNG 3B** ngay dưới.

## TẦNG 3A — CẤU TRÚC FOLDER (STRUCT-01 → 03)

- **STRUCT-01 · Cấu trúc gốc cố định:** gốc repo chỉ gồm `backend/`, `frontend/`, `pipeline/`, `shared/`, `docs/`, `.github/` và các file cấu hình gốc (`README.md`, `CONSTITUTION.md`, `AGENTS.md`, `CLAUDE.md`, `.gitignore`, `.env.example`, `docker-compose.yml`, `Makefile`). Thêm folder hay file mới ở gốc **PHẢI** có ADR mới (ARCH-07).
- **STRUCT-02 · Đúng chỗ:** file mới **PHẢI** đặt theo bảng "Đặt file mới ở đâu" trong [`docs/git-workflow.md`](docs/git-workflow.md) mục 1. Đổi tên hay di chuyển file/folder có sẵn là thay đổi cấu trúc: phải xin phép (R0-3) và cập nhật README + `spec.md` liên quan.
- **STRUCT-03 · Mỗi folder chính có `README.md` + `spec.md`:** folder rỗng giữ bằng `.gitkeep`. Không tạo folder rác như `temp/`, `old/`, `backup/`, `test2/`.

## TẦNG 3B — CHUẨN README (DOC-01 → DOC-05)

- **DOC-01 · README gốc (`/README.md`)** **PHẢI** có đủ các mục: (1) Labelpilot là gì, giải quyết việc gì; (2) bảng tech stack theo từng folder; (3) **cây thư mục repo, mỗi folder/file chính có một dòng mô tả chức năng**; (4) luồng 4 giai đoạn ↔ folder; (5) phần mềm cần cài sẵn kèm version; (6) khởi động nhanh toàn bộ dự án; (7) link README từng folder; (8) link tài liệu và các file luật cho agent.
- **DOC-02 · README folder chạy được (`backend/`, `frontend/`, `pipeline/`)** **PHẢI** có đủ các mục, theo đúng thứ tự:
  1. Chức năng của folder (thuộc giai đoạn nào).
  2. Tech stack + version (Python/Node, framework, thư viện chính).
  3. Cấu trúc thư mục: mỗi file/folder con một dòng chức năng.
  4. Yêu cầu cài sẵn.
  5. **Cài thư viện** (lệnh tạo môi trường + cài dependency).
  6. **Biến môi trường** (tên biến, ý nghĩa, đặt ở file nào).
  7. **Khởi động dev** (lệnh chạy + URL/cổng).
  8. **Test / lint / build.**
  9. Deploy.
  10. Lỗi thường gặp.
- **DOC-03 · Lệnh cho cả hai hệ điều hành:** mọi lệnh ở DOC-02 mục 5–8 **PHẢI** có bản **Windows PowerShell** và bản **macOS/Linux (bash)** nếu hai bản khác nhau. Lệnh phải chạy từ thư mục nào thì **PHẢI** ghi rõ.
- **DOC-04 · Lệnh phải chạy được thật:** chỉ ghi lệnh đã được chạy thử (bởi người, agent hoặc CI). Lệnh chưa chạy thử được thì đánh dấu `(chưa kiểm chứng)`.
- **DOC-05 · Cập nhật đồng bộ:** thêm hay đổi thư viện, script, biến môi trường, cổng, folder hoặc file chính thì **PHẢI** cập nhật README tương ứng (và `.env.example` nếu có biến mới) **trong cùng thay đổi**, rồi ghi CHANGELOG (R0-5). Folder không chạy được (`shared/`, `docs/`) chỉ cần mục 1 và 3.

---

## QUY TRÌNH TỰ KIỂM CỦA AGENT (trước khi báo "xong")

```
R0:   [ ] Đã đọc CONSTITUTION, AGENTS/CLAUDE và spec.md của các folder liên quan
      [ ] `git branch --show-current` là nhánh cá nhân của người yêu cầu cho đúng task, không phải `main` (R0-7)
      [ ] Không ra ngoài scope; chỗ lệch tài liệu/code đã hỏi, không tự quyết
      [ ] File không phải của người yêu cầu: đã xin phép trong phiên, ghi "Được phép bởi" + Owner vào log
      [ ] Đã kiểm định (test/lint/CI/người) và ghi bằng chứng vào cột Kiểm định
      [ ] Đã cập nhật Bản đồ trạng thái + thêm dòng WORK LOG ở mọi folder bị chạm
      [ ] Mọi file .md bị sửa đã có dòng CHANGELOG
T1:   [ ] Không có secret (grep: password=, token=, key=, DATABASE_URL, R2_, hf_, -----BEGIN)
      [ ] `git diff --cached --name-only` không có file nào thuộc danh mục SEC-03
      [ ] Không commit dữ liệu/model; không dùng nhãn tập test
      [ ] Không hard-code lớp/ngưỡng (đọc shared/constants.json)
T2:   [ ] Cổng QC đúng chỗ; pipeline không chạm DB; schema/API đổi thì docs đổi theo
T3:   [ ] ruff / tsc sạch; test mới chạy được và đã pass (ghi lệnh + kết quả vào log)
      [ ] Đổi thư viện/script/env/cổng/cấu trúc → README + .env.example đã cập nhật (DOC-05)
```

## KHI PHÁT HIỆN VI PHẠM
Agent **PHẢI** báo theo mẫu:
`[CONSTITUTION VIOLATION] Rule: <ID> · File: <path>:<dòng> · Hành động: <đã dừng / đề xuất sửa>`
- Vi phạm R0 hoặc Tầng 1: **dừng ngay**, không ghi file, không nộp code.
- Vi phạm Tầng 2 hoặc 3: hỏi người dùng phê duyệt trước khi tiếp tục, rồi ghi quyết định vào WORK LOG.
