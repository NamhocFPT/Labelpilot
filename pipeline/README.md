# Pipeline — Xử lý AI theo lô (Google Colab / Kaggle GPU)

## 📝 CHANGELOG & REVISION HISTORY
| Ngày | Người thực hiện | Tóm tắt thay đổi | Vị trí thay đổi |
| :--- | :--- | :--- | :--- |
| 2026-12-03 | NamhocFPT (yêu cầu) · Claude agent (soạn) | Viết lại theo chuẩn DOC-02 (10 mục): chức năng, stack, cấu trúc, cài thư viện (CPU local + GPU Colab), biến môi trường, chạy batch, test/lint, chạy trên Colab, lỗi thường gặp | Toàn bộ file |

> Phần **test CPU** đã chạy thử trên Linux ngày 2026-12-03 (`ruff` sạch, `pytest` 9 passed). Phần **GPU** (cài `[gpu]`, SAM2, chạy `run_batch`) **chưa kiểm chứng**; `run_batch` còn dở ở bước tải ảnh từ R2 (xem `spec.md`). Mọi lệnh chạy **từ thư mục `pipeline/`**.

## 1. Chức năng

**Giai đoạn 2**: biến ảnh đã qua Cổng A thành gợi ý mask kèm luồng rủi ro.

```
2.1 YOLO-World phát hiện → 2.2 tìm lại object bị sót → 2.3 xử lý vật nhỏ
   → Cổng B (kiểm tra box) → 2.4 SAM2 tạo mask + embedding fp16
   → Cổng C (C1 kiểm tra → C2 tự sửa → C3 điểm rủi ro) → luồng xanh / vàng / đỏ
   → đẩy suggestion lên API backend
```
Ảnh được chia **shard** để khi Colab bị ngắt, lần chạy sau bỏ qua shard đã xong. Pipeline **không** kết nối Postgres; chỉ gọi API backend với `X-Pipeline-Token` (ARCH-02).

## 2. Tech stack

| Thành phần | Version | Nhóm cài |
| :--- | :--- | :--- |
| Python | 3.11 khi dev local (Colab ≥ 3.10 vẫn chạy) | — |
| numpy, pillow, pycocotools, requests, boto3 | xem `pyproject.toml` | mặc định |
| torch | ≥ 2.3 | `[gpu]` |
| ultralytics (YOLO-World, weights `yolov8x-worldv2.pt`) | ≥ 8.2 | `[gpu]` |
| SAM2 (`sam2.1_hiera_large.pt`) | từ GitHub facebookresearch/sam2 | `[gpu]` + cài tay |
| onnx (xuất decoder cho trình duyệt) | ≥ 1.16 | `[gpu]` |
| pytest, ruff | ≥ 8 / ≥ 0.5 | `[dev]` |

## 3. Cấu trúc thư mục

```
pipeline/
├── m26_pipeline/
│   ├── config.py         # ngưỡng + đường dẫn model; lớp/ngưỡng dùng chung đọc từ shared/constants.json
│   ├── types.py          # dataclass Box, MaskResult
│   ├── geometry.py       # IoU, NMS, bbox của mask
│   ├── detect.py         # 2.1 YOLO-World + luật suy ra rider
│   ├── recover.py        # 2.2 ngưỡng thấp + chia tile + tăng sáng ảnh đêm (source=recovered)
│   ├── small_objects.py  # 2.3 vật < 32×32: gắn cờ, cắt vùng, phóng to
│   ├── gate_b.py         # Cổng B: box hợp lệ, NMS có log, loại recovered trùng
│   ├── segment.py        # 2.4 SAM2 (prompt box) + embedding fp16
│   ├── gate_c.py         # Cổng C: C1 kiểm tra box–mask → C2 tự sửa bằng điểm → C3 điểm rủi ro, phân luồng
│   ├── shard.py          # chia shard, đánh dấu shard đã xong
│   └── run_batch.py      # entrypoint: lấy ảnh từ API → xử lý từng shard → đẩy suggestion
├── notebooks/            # notebook Colab/Kaggle, phân tích 4.2, xuất decoder SAM2 → ONNX (sẽ thêm)
├── tests/test_gates.py   # test Cổng B/C, luật rider, vật nhỏ (CPU, không cần model)
├── pyproject.toml        # dependency nhóm mặc định / [gpu] / [dev] + cấu hình ruff
└── spec.md               # trạng thái từng bước + WORK LOG
```

## 4. Yêu cầu cài sẵn

- **Dev/test local:** Python 3.11; không cần GPU.
- **Chạy thật:** Google Colab hoặc Kaggle có GPU (T4 trở lên), Google Drive để lưu trạng thái shard, và backend đã deploy (URL HF Space + `PIPELINE_TOKEN`).

## 5. Cài thư viện

**Local (CPU, để code và chạy test):**

Windows (PowerShell):
```powershell
cd pipeline
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -e ".[dev]"
```
macOS/Linux:
```bash
cd pipeline
python3.11 -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
```
Dùng venv **riêng** với backend, vì hai bên có dependency khác nhau.

**Colab/Kaggle (GPU)** `(chưa kiểm chứng)`:
```bash
!git clone https://github.com/NamhocFPT/Labelpilot.git
%cd Labelpilot/pipeline
!pip install -e ".[gpu]"
!pip install "git+https://github.com/facebookresearch/sam2.git"
```
Tải checkpoint `sam2.1_hiera_large.pt` theo hướng dẫn của repo SAM2. Weights YOLO-World do `ultralytics` tự tải lần đầu.

## 6. Biến môi trường

| Biến | Ý nghĩa | Đặt ở đâu |
| :--- | :--- | :--- |
| `PIPELINE_TOKEN` | token gửi qua header `X-Pipeline-Token`, phải trùng với backend | Colab: mục **Secrets** (biểu tượng chìa khoá) rồi `os.environ[...]`; không ghi thẳng vào notebook (SEC-01) |
| `R2_*` | khoá R2 để tải ảnh / ghi embedding (khi bước này được làm) | Colab Secrets |

Ngưỡng và đường dẫn model nằm trong `m26_pipeline/config.py`; ngưỡng dùng chung lấy từ `shared/constants.json` (CONST-01).

## 7. Chạy một batch (Colab/Kaggle) `(chưa kiểm chứng)`

```python
import os
from google.colab import userdata, drive
drive.mount('/content/drive')
os.environ["PIPELINE_TOKEN"] = userdata.get("PIPELINE_TOKEN")
```
```bash
!python -m m26_pipeline.run_batch \
    --batch-id 1 \
    --api https://<space>.hf.space \
    --state /content/drive/MyDrive/m26-shards
```
- `--batch-id`: id batch đã qua Cổng A trên backend.
- `--api`: URL backend.
- `--state`: thư mục lưu shard đã xong; để trên Google Drive để chạy tiếp được sau khi runtime bị ngắt.

## 8. Test / lint

```bash
pytest -q            # 9 test: luật rider, Cổng B, vật nhỏ, Cổng C (CPU, không cần model)
ruff check .
```
CI chạy `pytest -q` trên Python 3.11.

## 9. Deploy

Pipeline không deploy thành service; nó chạy theo lô trên Colab/Kaggle (mục 7). Model `*.pt`/`*.onnx`, embedding `*.npy` và shard state **không** commit vào git (DATA-01); chúng nằm trên R2 hoặc Google Drive.

## 10. Lỗi thường gặp

| Triệu chứng | Cách xử lý |
| :--- | :--- |
| `KeyError: 'PIPELINE_TOKEN'` | chưa đặt biến môi trường / Colab Secret |
| `401/403` khi gọi API | `PIPELINE_TOKEN` khác với backend |
| `NotImplementedError: tải ảnh từ R2` | `run_batch.load_image` chưa làm (🚧 trong `spec.md`) |
| `FileNotFoundError: ... shared/constants.json` | phải cài bằng `pip install -e` trong repo đã clone đủ, không copy riêng folder `pipeline/` |
| `CUDA out of memory` | đổi runtime GPU lớn hơn, hoặc giảm `SHARD_SIZE` trong `config.py` (đổi ngưỡng/cấu hình phải xin phép, R0-3) |
| Colab ngắt giữa chừng | chạy lại cùng lệnh và cùng `--state`; shard đã xong sẽ được bỏ qua |
