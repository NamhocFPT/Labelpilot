# Labelpilot (M26) — Gán nhãn segmentation có SAM2 hỗ trợ, xuất cho CVAT

## 📝 CHANGELOG & REVISION HISTORY
| Ngày | Người thực hiện | Tóm tắt thay đổi | Vị trí thay đổi |
| :--- | :--- | :--- | :--- |
| 2026-12-03 | NamhocFPT (yêu cầu) · Claude agent (soạn) | Thêm link SRS và project-context | Mục 8 |
| 2026-12-03 | NamhocFPT (yêu cầu) · Claude agent (soạn) | Thêm link `docs/git-workflow.md` | Mục 8 |
| 2026-12-03 | NamhocFPT (yêu cầu) · Claude agent (soạn) | Thêm mục 9 "File bảo mật cấm push" (tóm tắt SEC-03 + lệnh kiểm tra trước commit) | Mục 9 (mới) |
| 2026-12-03 | NamhocFPT (yêu cầu) · Claude agent (soạn) | Viết lại theo chuẩn DOC-01: tech stack, cây thư mục kèm chức năng, giai đoạn ↔ folder, yêu cầu cài sẵn, khởi động nhanh (Windows + macOS/Linux), link README từng folder và file luật agent | Toàn bộ file |

## 1. Labelpilot là gì

Labelpilot tự động hoá việc gán nhãn **segmentation** trên bộ ảnh lái xe **BDD100K**:

> YOLO-World phát hiện box → SAM2 tạo mask → **4 cổng QC** (A, B, C tự động; D do người) → annotator chỉ sửa object rủi ro (đỏ → vàng) → reviewer nghiệm thu → xuất **COCO (mask RLE)** mở được trong **CVAT**.

Mục tiêu là giảm thời gian vẽ tay so với baseline CVAT mà vẫn giữ chất lượng mask (đo bằng mIoU so với ground truth).

## 2. Tech stack

| Folder | Ngôn ngữ / framework | Thư viện chính | Chạy ở đâu |
| :--- | :--- | :--- | :--- |
| `frontend/` | **TypeScript + React 18**, build bằng **Vite 5** | react-router-dom, onnxruntime-web (decoder SAM2 trên trình duyệt) | Cloudflare Pages |
| `backend/` | **Python 3.11 + FastAPI** | SQLAlchemy 2, Alembic, Pydantic v2, psycopg 3, boto3, pycocotools | Hugging Face Spaces (Docker, CPU) |
| `pipeline/` | **Python 3.11** (Colab hỗ trợ ≥ 3.10) | ultralytics (YOLO-World), SAM2, torch, numpy | Google Colab / Kaggle (GPU) |
| CSDL | PostgreSQL 16 | — | Supabase (Singapore); local chạy bằng Docker |
| Kho file | Cloudflare R2 (S3-compatible) | — | ảnh, embedding SAM2, model ONNX |

## 3. Cấu trúc thư mục và chức năng

```
Labelpilot/
├── frontend/                 # Web app React: admin, annotator, reviewer, dashboard
│   ├── src/api/              #   client gọi FastAPI (mọi request đi qua đây)
│   ├── src/pages/            #   4 trang theo vai trò: admin/ annotator/ reviewer/ dashboard/
│   ├── src/sam2/             #   decoder SAM2 (ONNX) chạy trên trình duyệt bằng WebGPU/WASM
│   ├── src/components/       #   component dùng chung (MaskCanvas, Toolbar… – sẽ thêm)
│   ├── src/types.ts          #   kiểu dữ liệu, đọc hằng số từ shared/constants.json
│   └── public/_headers       #   header COOP/COEP cho Cloudflare Pages
├── backend/                  # API FastAPI: batch, hàng đợi, nộp mask, Cổng A, Cổng D, export COCO
│   ├── app/api/routes/       #   endpoint: health, batches, pipeline, annotate, review, export
│   ├── app/services/         #   logic: gate_a, gate_d, submit_validation, coco_export, storage (R2)
│   ├── app/db/               #   model SQLAlchemy (9 bảng) + session
│   ├── app/core/config.py    #   đọc biến môi trường + shared/constants.json
│   ├── migrations/           #   Alembic (chưa khởi tạo)
│   └── tests/                #   pytest (chạy không cần DB)
├── pipeline/                 # Xử lý AI theo lô trên GPU: YOLO-World → Cổng B → SAM2 → Cổng C
│   ├── m26_pipeline/         #   từng bước: detect, recover, small_objects, gate_b, segment, gate_c, shard, run_batch
│   ├── notebooks/            #   notebook Colab/Kaggle, phân tích, xuất decoder ONNX
│   └── tests/                #   test Cổng B/C chạy trên CPU
├── shared/constants.json     # NGUỒN DUY NHẤT: 8 lớp, luồng xanh/vàng/đỏ, mã lỗi review, ngưỡng QC
├── docs/                     # Kiến trúc, 4 cổng QC, data model, API, ADR, sơ đồ PDF
├── .github/workflows/ci.yml  # CI: lint + test backend, test pipeline, build frontend
├── docker-compose.yml        # Postgres 16 (+ API) cho môi trường dev
├── Makefile                  # lệnh tắt (cần `make`)
├── .env.example              # mẫu biến môi trường (KHÔNG commit .env thật)
├── CONSTITUTION.md           # Hiến pháp dự án – luật cho mọi AI agent và thành viên
├── AGENTS.md / CLAUDE.md     # hướng dẫn làm việc cho AI agent
└── */spec.md                 # trạng thái + nhật ký công việc của từng folder
```

## 4. Bốn giai đoạn ↔ folder

| Giai đoạn | Việc chính | Cổng QC | Folder |
| :--- | :--- | :--- | :--- |
| 1 · Web app và nạp dữ liệu | Admin tạo batch, upload ảnh lên R2 | **A** – dữ liệu vào | `frontend/`, `backend/` |
| 2 · Xử lý ảnh bằng AI | YOLO-World, tìm lại object sót, vật nhỏ, SAM2 | **B** – box · **C** – mask, phân luồng | `pipeline/` |
| 3 · Con người xử lý | Annotator sửa mask (đỏ → vàng), reviewer lấy mẫu | **D** – review + nghiệm thu | `frontend/`, `backend/` |
| 4 · Đầu ra và đánh giá | Xuất COCO RLE → CVAT, dashboard chỉ số | — | `backend/`, `pipeline/notebooks/` |

Chi tiết: [docs/architecture.md](docs/architecture.md) · [docs/qc-gates.md](docs/qc-gates.md).

## 5. Cần cài sẵn

| Phần mềm | Version | Dùng cho |
| :--- | :--- | :--- |
| Git | bất kỳ | clone repo |
| Python | **3.11** | `backend/`, test `pipeline/` |
| Node.js + npm | **20 LTS** trở lên (CI dùng 20) | `frontend/` |
| Docker Desktop | bản mới | Postgres local (`docker compose`) |
| Tài khoản Google Colab / Kaggle | — | chạy `pipeline/` trên GPU |

## 6. Khởi động nhanh (dev, local)

Mở **3 terminal** ở thư mục gốc repo.

**Terminal 1 · Database**
```bash
docker compose up -d db          # Postgres 16 tại localhost:5432 (user/pass/db: m26)
```

**Terminal 2 · Backend** → http://localhost:8000/docs

Windows (PowerShell):
```powershell
cd backend
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -e ".[dev]"
Copy-Item ..\.env.example .env   # rồi điền giá trị
uvicorn app.main:app --reload --port 8000
```
macOS/Linux:
```bash
cd backend
python3.11 -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
cp ../.env.example .env          # rồi điền giá trị
uvicorn app.main:app --reload --port 8000
```

**Terminal 3 · Frontend** → http://localhost:5173
```bash
cd frontend
npm install
npm run dev
```

Pipeline GPU chạy trên Colab/Kaggle, xem [pipeline/README.md](pipeline/README.md).

Kiểm tra toàn bộ trước khi push (giống CI):
```bash
cd backend  && ruff check . && pytest -q        # (đã kích hoạt venv backend)
cd pipeline && ruff check . && pytest -q        # (venv riêng của pipeline)
cd frontend && npm run lint && npm run build
```

> Lệnh bash ở trên đã chạy thử trên Linux ngày 2026-12-03 (backend 8 test pass, pipeline 9 test pass, frontend build OK). Lệnh PowerShell là bản tương đương, **chưa kiểm chứng** trên Windows.

## 7. README từng folder

| Folder | README | Nội dung chính |
| :--- | :--- | :--- |
| `backend/` | [backend/README.md](backend/README.md) | cài thư viện Python, `.env`, chạy API, test, Docker / HF Spaces |
| `frontend/` | [frontend/README.md](frontend/README.md) | cài npm, `.env.local`, chạy Vite, build, Cloudflare Pages |
| `pipeline/` | [pipeline/README.md](pipeline/README.md) | cài GPU deps trên Colab, chạy batch, test CPU |
| `shared/` | [shared/README.md](shared/README.md) | ý nghĩa từng khoá trong `constants.json` |
| `docs/` | [docs/README.md](docs/README.md) | danh mục tài liệu |

## 8. Tài liệu và luật cho AI agent

- **Yêu cầu (SRS):** [docs/srs/](docs/srs/README.md) · **Bối cảnh cho agent:** [docs/project-context.md](docs/project-context.md)
- Quy ước commit, branch, cấu trúc folder và cách dựng repo raw: [docs/git-workflow.md](docs/git-workflow.md)
- Tài liệu kỹ thuật: [docs/architecture.md](docs/architecture.md) · [docs/qc-gates.md](docs/qc-gates.md) · [docs/data-model.md](docs/data-model.md) · [docs/api.md](docs/api.md) · [docs/adr/](docs/adr/)
- **Mọi AI agent và thành viên phải đọc trước khi làm:** [CONSTITUTION.md](CONSTITUTION.md) → [AGENTS.md](AGENTS.md) → `spec.md` của folder sẽ sửa.

## 9. ⛔ File bảo mật CẤM push lên repo

Danh mục đầy đủ ở **[CONSTITUTION.md — SEC-03](CONSTITUTION.md)**; tất cả đã được chặn trong `.gitignore`. Tóm tắt:

| Cấm push | Ví dụ |
| :--- | :--- |
| Biến môi trường thật | `.env`, `backend/.env`, `frontend/.env.local`, `.env.production`… (**chỉ `.env.example` được commit**) |
| Khoá / token dịch vụ | `kaggle.json`, `credentials*.json`, `service-account*.json`, token Hugging Face, Cloudflare (`.dev.vars`, `.wrangler/`), `.netrc`, `.npmrc`, `.pypirc` |
| Khoá mật mã | `*.pem`, `*.key`, `*.p12`, `id_rsa*`, `id_ed25519*` |
| Cấu hình agent/IDE cá nhân | `.claude/settings.local.json`, `.cursor/mcp.json`, `.vscode/` |
| Dữ liệu | dump DB (`*.sql`, `*.dump`), ảnh BDD100K (`data/`, `*.zip`), model (`*.pt`, `*.onnx`), embedding (`*.npy`), `shards/`, `*.log` |

Kiểm tra trước mỗi lần commit:
```bash
git status
git diff --cached --name-only      # không được có file nào trong bảng trên
git check-ignore -v <file>         # xem file có đang bị chặn không
```
Notebook phải **xoá hết output** trước khi commit; token lấy qua Colab Secrets, không gõ thẳng vào cell.

**Nếu lỡ push secret:** thu hồi và tạo lại khoá ngay (R2, Supabase, HF, Kaggle, `PIPELINE_TOKEN`), rồi `git rm --cached <file>` và commit. Xoá file khỏi lịch sử git chưa đủ, vì khoá cũ coi như đã lộ.

