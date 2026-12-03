# frontend/spec.md — React + Vite (Cloudflare Pages)

## 📝 CHANGELOG & REVISION HISTORY
| Ngày | Người thực hiện | Tóm tắt thay đổi | Vị trí thay đổi |
| :--- | :--- | :--- | :--- |
| 2026-12-03 | NamhocFPT (yêu cầu) · Claude agent (soạn) | Thêm dòng WORK LOG đính chính hash commit scaffold (lịch sử dựng lại thành chuỗi commit raw) | Mục WORK LOG |
| 2026-12-03 | NamhocFPT (yêu cầu) · Claude agent (soạn) | Cập nhật ghi chú `tsconfig.tsbuildinfo`: đã thêm `*.tsbuildinfo` vào `.gitignore`, còn bước bỏ track | Mục 4 |
| 2026-12-03 | NamhocFPT (yêu cầu) · Claude agent (soạn) | Ghi kết quả build đầu tiên, thêm lưu ý alias `@shared` trên Windows; sửa ghi chú `tsconfig.tsbuildinfo` (xin phép thay vì chờ Owner); thêm log viết lại README | Mục 4, mục 5 |
| 2026-12-03 | NamhocFPT (yêu cầu) · Claude agent (soạn) | Tạo spec.md: Owner, bản đồ trạng thái theo scaffold `e717514`, hợp đồng, WORK LOG | Toàn bộ file (mới) |

> Tuân thủ [`CONSTITUTION.md`](../CONSTITUTION.md) và [`AGENTS.md`](../AGENTS.md). Agent đọc file này **thay cho việc quét lại cấu trúc folder**: Owner → Bản đồ trạng thái → 10 dòng WORK LOG cuối → Ghi chú cho phiên sau.
> Sau mỗi phần hoàn thành: cập nhật Bản đồ trạng thái + **thêm** 1 dòng WORK LOG (R0-4), thêm 1 dòng CHANGELOG (R0-5). WORK LOG chỉ ghi thêm, không sửa dòng cũ.

## 1. Owner
| Phạm vi | Owner | Ghi chú |
| :--- | :--- | :--- |
| `frontend/**` | NamhocFPT | Người tạo scaffold. Khi phân công, tách theo `pages/<vai trò>`, `sam2/`, `components/`. |

## 2. Bản đồ trạng thái
| Hạng mục | File::hàm | Giai đoạn | Trạng thái | Test |
| :--- | :--- | :--- | :--- | :--- |
| Router + layout | `src/App.tsx::App`, `src/main.tsx` | — | 🟡 Chờ kiểm định | build |
| Client gọi API | `src/api/client.ts::api` | — | 🟡 Chờ kiểm định | build |
| Kiểu dữ liệu + constants | `src/types.ts::CLASSES, REVIEW_ERROR_CODES` | — | 🟡 Chờ kiểm định | build |
| 1.1/1.2 Admin tạo batch, upload | `pages/admin/BatchesPage.tsx::BatchesPage` | 1 | 🟡 Chờ kiểm định | — |
| 3.1 Annotator sửa mask | `pages/annotator/AnnotatePage.tsx::AnnotatePage` | 3 | 🚧 Dở — chưa có `MaskCanvas`, `USER_ID` giả (chưa auth) | — |
| Decoder SAM2 (ONNX, WebGPU/WASM) | `src/sam2/decoder.ts::loadDecoder, loadEmbedding, decode` | 3 | 🚧 Dở — chưa parse header `.npy`, chưa chuẩn hoá toạ độ 1024 | — |
| Cổng D Reviewer | `pages/reviewer/ReviewPage.tsx::ReviewPage` | 3 | 🚧 Dở — chưa có hàng đợi lấy mẫu + canvas so sánh | — |
| 4.1/4.2 Dashboard | `pages/dashboard/DashboardPage.tsx::DashboardPage` | 4 | 🟡 Chờ kiểm định | — |
| Components dùng chung | `src/components/` (MaskCanvas, Toolbar…) | 3 | ⬜ Chưa làm | — |
| Header COOP/COEP | `public/_headers` | — | 🟡 Chờ kiểm định | — |

## 3. Hợp đồng và bất biến (không tự đổi)
- Mọi lời gọi backend đi qua `src/api/client.ts`; không `fetch` rải rác trong page (ARCH-02).
- Lớp, mã lỗi, luồng lấy từ `shared/constants.json` qua `types.ts` (CONST-01).
- TypeScript strict, không `any`; `npm run build` (= `tsc -b && vite build`) phải pass (ENG-01).
- Biến môi trường: `VITE_API_BASE_URL`, `VITE_R2_PUBLIC_BASE_URL`; không ghi URL hay secret cứng.
- Embedding fp16 `[1,256,64,64]` từ R2; đổi định dạng thì phải đồng bộ với pipeline (ARCH-04).

## 4. Ghi chú cho phiên sau
- Kết quả build đầu tiên (2026-12-03, Linux, Node 22): `tsc --noEmit` sạch, `vite build` OK.
- `vite.config.ts` đặt alias `@shared` bằng `new URL(...).pathname`, có thể lỗi trên Windows hoặc đường dẫn có dấu cách. Chưa kiểm chứng; nếu gặp lỗi thì đổi sang `fileURLToPath` (phải xin phép, R0-3).
- Các mục 🚧 tương ứng với các `TODO` ở `AnnotatePage.tsx:10,37`, `ReviewPage.tsx:20`, `decoder.ts:24,31`.
- `tsconfig.tsbuildinfo` là file build: đã thêm `*.tsbuildinfo` vào `.gitignore` (2026-12-03) nhưng file vẫn đang được track; cần chạy `git rm --cached frontend/tsconfig.tsbuildinfo` để bỏ track.

## 5. WORK LOG
| Ngày | Người yêu cầu | Thực hiện bởi | Hành động | Phạm vi (file::hàm) | Kiểm định | Được phép bởi | Ghi chú cho phiên sau |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 2026-12-03 | NamhocFPT | Human: NamhocFPT | Tạo scaffold frontend (commit `e717514`) | `frontend/**` | Chưa ghi kết quả build | — | Xem mục 2 |
| 2026-12-03 | NamhocFPT | Claude agent | Tạo `frontend/spec.md` | `frontend/spec.md` | Đối chiếu tên component/hàm với code bằng grep | — | Không sửa code |
| 2026-12-03 | NamhocFPT | Claude agent | Viết lại `frontend/README.md` theo chuẩn DOC-02 | `frontend/README.md` | Chạy trên bản sao, Linux, Node 22: `npm ci` OK, `npm run lint` sạch, `npm run build` OK (dist 171 kB JS) | — | Vite chỉ đọc env trong `frontend/` → dùng `frontend/.env.local`. Chưa build thử trên Windows |
| 2026-12-03 | NamhocFPT | Claude agent | Viết lại `.gitignore` theo SEC-03 (9 nhóm file cấm push), thêm `*.tsbuildinfo` | `.gitignore` | `git check-ignore`: 13 mẫu cấm đều bị chặn; `.env.example`, `package.json`, `tsconfig.json` vẫn commit được; quét secret trong file đang track: sạch | — | `tsconfig.tsbuildinfo` vẫn đang được track |
| 2026-12-03 | NamhocFPT | Claude agent | Đính chính: lịch sử git dựng lại thành 7 commit raw theo `docs/git-workflow.md` mục 4; hash `e717514` ở các dòng trên không còn trên GitHub | — | — | — | Tra commit thật bằng `git log --oneline -- frontend/` |
