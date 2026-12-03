# Frontend — Web app React + TypeScript (Cloudflare Pages)

## 📝 CHANGELOG & REVISION HISTORY
| Ngày | Người thực hiện | Tóm tắt thay đổi | Vị trí thay đổi |
| :--- | :--- | :--- | :--- |
| 2026-12-03 | NamhocFPT (yêu cầu) · Claude agent (soạn) | Viết lại theo chuẩn DOC-02 (10 mục): chức năng, stack, cấu trúc, cài thư viện, biến môi trường (`.env.local` trong `frontend/`), chạy dev, lint/build, deploy, lỗi thường gặp | Toàn bộ file |

> Lệnh trong file này đã chạy thử trên Linux ngày 2026-12-03 với Node 22 (`npm ci`, `npm run lint`, `npm run build` đều OK). Lệnh npm giống nhau trên Windows/macOS/Linux; chỗ nào khác nhau thì ghi riêng. Mọi lệnh chạy **từ thư mục `frontend/`**.

## 1. Chức năng

Giao diện web cho 4 vai trò, phục vụ **giai đoạn 1, 3, 4**:
- **Admin**: tạo batch, upload ảnh BDD100K (1.1, 1.2).
- **Annotator**: lấy object theo hàng đợi đỏ → vàng, sửa mask bằng click/box, nộp (3.1).
- **Reviewer**: review mẫu theo rủi ro, chấm mã lỗi, nghiệm thu batch (**Cổng D**).
- **Dashboard**: export COCO, xem chỉ số (4.1, 4.2).

Decoder **SAM2** chạy ngay trên trình duyệt (WebGPU/WASM qua `onnxruntime-web`), dùng embedding fp16 do pipeline tính sẵn trên R2, nên sửa mask không cần gọi GPU server.

## 2. Tech stack

| Thành phần | Version |
| :--- | :--- |
| Node.js / npm | **20 LTS** trở lên (CI dùng 20) |
| React + React DOM | 18.3 |
| TypeScript | 5.5 (strict) |
| Vite + @vitejs/plugin-react | 5.4 / 4.3 |
| react-router-dom | 6.26 |
| onnxruntime-web | 1.20 |

Đây là dự án **React + TypeScript build bằng Vite**, không dùng Create React App hay Next.js.

## 3. Cấu trúc thư mục

```
frontend/
├── index.html                       # trang HTML gốc của Vite
├── src/
│   ├── main.tsx                     # mount React vào #root
│   ├── App.tsx                      # router + layout, điều hướng 4 trang
│   ├── api/client.ts                # MỌI lời gọi FastAPI đi qua đây (đọc VITE_API_BASE_URL)
│   ├── sam2/decoder.ts              # loadDecoder / loadEmbedding / decode theo click hoặc box
│   ├── pages/
│   │   ├── admin/BatchesPage.tsx        # 1.1 tạo batch · 1.2 upload
│   │   ├── annotator/AnnotatePage.tsx   # 3.1 hàng đợi đỏ→vàng, sửa mask
│   │   ├── reviewer/ReviewPage.tsx      # Cổng D
│   │   └── dashboard/DashboardPage.tsx  # 4.1 export · 4.2 chỉ số
│   ├── components/                  # component dùng chung (MaskCanvas, Toolbar… – sẽ thêm)
│   ├── types.ts                     # kiểu dữ liệu; import shared/constants.json qua alias @shared
│   └── styles.css
├── public/_headers                  # COOP/COEP cho Cloudflare Pages (cần cho WASM đa luồng)
├── vite.config.ts                   # plugin React, header COOP/COEP khi dev, alias @shared → ../shared
├── tsconfig.json
├── package.json / package-lock.json # dependency + scripts
└── spec.md                          # trạng thái từng component + WORK LOG
```

## 4. Yêu cầu cài sẵn

- Node.js **20 LTS** trở lên (kèm npm). Kiểm tra bằng `node -v` và `npm -v`.
- Backend đang chạy ở http://localhost:8000 (xem [../backend/README.md](../backend/README.md)) thì các trang mới có dữ liệu.

## 5. Cài thư viện

```bash
cd frontend
npm install          # cài theo package.json, cập nhật package-lock.json nếu cần
# hoặc, để cài đúng y như lock (giống CI, nhanh hơn):
npm ci
```

Thêm thư viện:
```bash
npm install <ten-goi>            # dependency chạy app
npm install -D <ten-goi>         # chỉ dùng khi dev/build
```
Thêm thư viện mới phải được người yêu cầu đồng ý (ENG-04, STACK-01), rồi cập nhật bảng mục 2 (DOC-05). Commit cả `package.json` lẫn `package-lock.json`.

## 6. Biến môi trường

Vite chỉ đọc file env **trong thư mục `frontend/`**, không đọc `.env` ở gốc repo. Biến phải có tiền tố `VITE_` thì code mới thấy.

Tạo `frontend/.env.local` (đã được `.gitignore` bỏ qua):

Windows (PowerShell):
```powershell
Set-Content .env.local "VITE_API_BASE_URL=http://localhost:8000`nVITE_R2_PUBLIC_BASE_URL="
```
macOS/Linux:
```bash
printf 'VITE_API_BASE_URL=http://localhost:8000\nVITE_R2_PUBLIC_BASE_URL=\n' > .env.local
```

| Biến | Ý nghĩa | Mặc định |
| :--- | :--- | :--- |
| `VITE_API_BASE_URL` | URL backend FastAPI | `http://localhost:8000` (nếu không đặt) |
| `VITE_R2_PUBLIC_BASE_URL` | URL public bucket R2 để tải embedding/ONNX | trống |

Không đưa secret vào biến `VITE_*`, vì chúng bị nhúng nguyên văn vào JavaScript gửi cho trình duyệt.

## 7. Khởi động dev

```bash
npm run dev          # http://localhost:5173 (hot reload, đã bật COOP/COEP)
npm run preview      # chạy thử bản build trong dist/
```

## 8. Lint / build

```bash
npm run lint         # tsc --noEmit: kiểm tra kiểu, không sinh file
npm run build        # tsc -b && vite build → dist/
```
CI chạy `npm install` rồi `npm run build` trên Node 20. Chưa có unit test frontend.

## 9. Deploy (Cloudflare Pages)

| Cài đặt | Giá trị |
| :--- | :--- |
| Root directory | `frontend` |
| Build command | `npm run build` |
| Output directory | `dist` |
| Biến môi trường | `VITE_API_BASE_URL` (URL HF Space), `VITE_R2_PUBLIC_BASE_URL` |

Bucket R2 phải bật CORS và trả header `Cross-Origin-Resource-Policy: cross-origin`; nếu không, trình duyệt sẽ chặn embedding/ONNX vì trang bật COEP.

## 10. Lỗi thường gặp

| Triệu chứng | Cách xử lý |
| :--- | :--- |
| `'vite' is not recognized` / `command not found` | chưa cài thư viện: `npm install` |
| Trang gọi API báo lỗi CORS | thêm `http://localhost:5173` vào `API_CORS_ORIGINS` của backend |
| Gọi nhầm URL API | `.env.local` phải nằm trong `frontend/`; đổi env xong phải khởi động lại `npm run dev` |
| `SharedArrayBuffer is not defined` | thiếu COOP/COEP: chạy qua `npm run dev`/`preview`, không mở file HTML trực tiếp |
| Tải embedding/ONNX từ R2 bị chặn | thiếu CORS hoặc `Cross-Origin-Resource-Policy` trên bucket R2 |
| Không resolve được `@shared/constants.json` trên Windows | alias trong `vite.config.ts` dùng `URL.pathname`, có thể lỗi với ổ đĩa Windows hoặc đường dẫn có dấu cách `(chưa kiểm chứng)`; báo lại để sửa theo R0-3 |
