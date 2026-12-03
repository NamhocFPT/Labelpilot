# Backend — API FastAPI (Hugging Face Spaces, CPU)

## 📝 CHANGELOG & REVISION HISTORY
| Ngày | Người thực hiện | Tóm tắt thay đổi | Vị trí thay đổi |
| :--- | :--- | :--- | :--- |
| 2026-12-03 | NamhocFPT (yêu cầu) · Claude agent (soạn) | Viết lại theo chuẩn DOC-02 (10 mục): chức năng, stack, cấu trúc, cài thư viện, biến môi trường, chạy dev, test/lint, deploy, lỗi thường gặp; lệnh cho Windows và macOS/Linux | Toàn bộ file |

> Lệnh bash trong file này đã chạy thử trên Linux ngày 2026-12-03 (`ruff` sạch, `pytest` 8 passed). Lệnh PowerShell là bản tương đương, **chưa kiểm chứng** trên Windows. Mọi lệnh chạy **từ thư mục `backend/`**, trừ khi có ghi khác.

## 1. Chức năng

API trung tâm của Labelpilot, phục vụ **giai đoạn 1, 3, 4**:
- Tạo batch, upload ảnh lên R2, chạy **Cổng A** (kiểm tra dữ liệu vào).
- Cấp ảnh cho pipeline GPU và nhận suggestion + luồng xanh/vàng/đỏ (xác thực bằng `X-Pipeline-Token`).
- Hàng đợi annotator (đỏ → vàng), khoá object, nhận mask, kiểm tra khi nộp, ghi `events`.
- **Cổng D**: review lấy mẫu theo rủi ro, nghiệm thu batch.
- Export **COCO RLE** cho CVAT và thống kê.

## 2. Tech stack

| Thành phần | Version |
| :--- | :--- |
| Python | 3.11 (`requires-python >= 3.11`) |
| FastAPI + Uvicorn | ≥ 0.115 / ≥ 0.30 |
| Pydantic + pydantic-settings | v2 |
| SQLAlchemy / Alembic / psycopg | 2.x / ≥ 1.13 / 3.x |
| boto3 (Cloudflare R2), pycocotools, numpy, pillow | xem `pyproject.toml` |
| Dev: pytest, httpx, ruff | ≥ 8 / ≥ 0.27 / ≥ 0.5 |

## 3. Cấu trúc thư mục

```
backend/
├── app/
│   ├── main.py                  # khởi tạo FastAPI, CORS, gắn router
│   ├── core/config.py           # Settings (biến môi trường) + get_constants() đọc shared/constants.json
│   ├── db/
│   │   ├── models.py            # 9 bảng: batches, images, gt_objects, objects, suggestions, sessions, annotations, events, qa_reviews
│   │   └── session.py           # engine + get_db()
│   ├── schemas/__init__.py      # Pydantic request/response
│   ├── api/routes/
│   │   ├── health.py            # GET /health, GET /constants
│   │   ├── batches.py           # 1.1 tạo/liệt kê batch · 1.2 upload ảnh → Cổng A
│   │   ├── pipeline.py          # pipeline GPU lấy ảnh, đẩy suggestion (token riêng)
│   │   ├── annotate.py          # 3.1 hàng đợi đỏ→vàng, nộp mask · 3.2 events
│   │   ├── review.py            # Cổng D: review + nghiệm thu batch
│   │   └── export.py            # 4.1 export COCO RLE · 4.2 thống kê
│   └── services/
│       ├── gate_a.py            # Cổng A: ảnh hỏng, sai kích thước, trùng, lẫn tập test
│       ├── submit_validation.py # kiểm tra khi nộp mask (không phải cổng)
│       ├── gate_d.py            # lấy mẫu theo rủi ro, tiêu chí đạt, tỷ lệ lỗi batch
│       ├── coco_export.py       # dựng file COCO
│       └── storage.py           # client Cloudflare R2, key ảnh/embedding, presigned URL
├── migrations/                  # Alembic (chưa `alembic init`)
├── tests/                       # test_health.py, test_gates.py (không cần DB)
├── Dockerfile                   # image cho HF Spaces (cổng 7860), build từ gốc repo
├── pyproject.toml               # dependency + cấu hình ruff
└── spec.md                      # trạng thái từng hàm + WORK LOG
```

## 4. Yêu cầu cài sẵn

- Python **3.11** (Windows: cài từ python.org, có `py` launcher).
- Docker Desktop, để chạy Postgres local.

## 5. Cài thư viện

Windows (PowerShell):
```powershell
cd backend
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1          # bị chặn script? chạy: Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
python -m pip install --upgrade pip
pip install -e ".[dev]"
```
macOS/Linux:
```bash
cd backend
python3.11 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -e ".[dev]"
```

Thêm thư viện mới: thêm vào `dependencies` (hoặc `[project.optional-dependencies].dev`) trong `pyproject.toml`, chạy lại `pip install -e ".[dev]"`, rồi cập nhật bảng mục 2 (DOC-05).

## 6. Biến môi trường

Backend đọc file **`backend/.env`**, tức `.env` trong thư mục đang chạy, **không** đọc `.env` ở gốc repo. Tạo từ mẫu:

```powershell
Copy-Item ..\.env.example .env        # Windows
```
```bash
cp ../.env.example .env               # macOS/Linux
```

| Biến | Ý nghĩa | Mặc định dev |
| :--- | :--- | :--- |
| `DATABASE_URL` | chuỗi kết nối Postgres (driver `postgresql+psycopg`) | `postgresql+psycopg://m26:m26@localhost:5432/m26` |
| `API_CORS_ORIGINS` | origin frontend được phép, cách nhau bằng dấu phẩy | `http://localhost:5173` |
| `API_SECRET_KEY` | khoá bí mật của API | `change-me` |
| `PIPELINE_TOKEN` | token pipeline gửi qua header `X-Pipeline-Token` | `change-me` |
| `R2_ACCOUNT_ID`, `R2_ACCESS_KEY_ID`, `R2_SECRET_ACCESS_KEY` | khoá Cloudflare R2 | trống |
| `R2_BUCKET` | tên bucket | `m26-labeling` |
| `R2_PUBLIC_BASE_URL` | URL public của bucket | trống |
| `M26_CONSTANTS_PATH` | đường dẫn `constants.json` (Docker đặt `/shared/constants.json`) | tự tìm `../shared/constants.json` |

Không commit `.env` (SEC-01).

## 7. Khởi động dev

```bash
# từ thư mục gốc repo: bật Postgres
docker compose up -d db

# từ backend/ (đã kích hoạt venv)
uvicorn app.main:app --reload --port 8000
```
- Swagger UI: http://localhost:8000/docs
- Kiểm tra nhanh: http://localhost:8000/health

Chạy cả DB lẫn API bằng Docker (từ gốc repo; đọc `.env` ở gốc): `docker compose up --build` → API ở http://localhost:8000 `(chưa kiểm chứng)`.

## 8. Test / lint

```bash
pytest -q            # 8 test: health, constants, Cổng A, kiểm tra khi nộp, Cổng D
ruff check .         # lint
ruff check . --fix   # tự sửa lỗi import/format đơn giản
```
CI (`.github/workflows/ci.yml`) chạy đúng `ruff check .` và `pytest -q` trên Python 3.11.

## 9. Deploy (Hugging Face Spaces, Docker)

Image build **từ gốc repo** để copy được `shared/`:
```bash
docker build -f backend/Dockerfile -t labelpilot-api .
docker run -p 8000:7860 --env-file .env labelpilot-api      # thử local (chưa kiểm chứng)
```
Trên HF Spaces: chọn Space loại Docker, cổng 7860, đặt các secret `DATABASE_URL`, `R2_*`, `PIPELINE_TOKEN`, `API_SECRET_KEY`, `API_CORS_ORIGINS` (domain Cloudflare Pages) trong phần Settings.

## 10. Lỗi thường gặp

| Triệu chứng | Cách xử lý |
| :--- | :--- |
| `Activate.ps1 cannot be loaded because running scripts is disabled` | `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` |
| `requires a different Python: 3.10` | venv đang dùng Python cũ; tạo lại bằng `py -3.11 -m venv .venv` |
| `connection refused ... 5432` | chưa bật DB: `docker compose up -d db` |
| R2 / token không nhận giá trị trong `.env` | đang để `.env` ở gốc repo; backend chỉ đọc `backend/.env` |
| Frontend gọi API bị lỗi CORS | thêm origin của frontend vào `API_CORS_ORIGINS` |
| `FileNotFoundError: ... constants.json` | chạy ngoài cấu trúc repo; đặt `M26_CONSTANTS_PATH` |
