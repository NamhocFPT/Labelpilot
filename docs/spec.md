# docs/spec.md — Tài liệu dự án

## 📝 CHANGELOG & REVISION HISTORY
| Ngày | Người thực hiện | Tóm tắt thay đổi | Vị trí thay đổi |
| :--- | :--- | :--- | :--- |
| 2026-12-03 | NamhocFPT (yêu cầu) · Claude agent (soạn) | Thêm `project-context.md`, `srs/` vào danh mục; log đưa SRS vào repo | Mục 2, WORK LOG |
| 2026-12-03 | NamhocFPT (yêu cầu) · Claude agent (soạn) | Thêm log luật nhánh R0-7 | Mục WORK LOG |
| 2026-12-03 | NamhocFPT (yêu cầu) · Claude agent (soạn) | Thêm log bổ sung mục 6 (GH007) cho git-workflow.md | Mục WORK LOG |
| 2026-12-03 | NamhocFPT (yêu cầu) · Claude agent (soạn) | Thêm dòng WORK LOG đính chính hash commit scaffold (lịch sử dựng lại thành chuỗi commit raw) | Mục WORK LOG |
| 2026-12-03 | NamhocFPT (yêu cầu) · Claude agent (soạn) | Thêm log cập nhật `docs/README.md` | Mục 4 |
| 2026-12-03 | NamhocFPT (yêu cầu) · Claude agent (soạn) | Tạo spec.md: Owner, danh mục tài liệu + trạng thái đồng bộ với code, quy tắc ADR, WORK LOG | Toàn bộ file (mới) |

> Tuân thủ [`CONSTITUTION.md`](../CONSTITUTION.md) và [`AGENTS.md`](../AGENTS.md). Agent đọc file này **thay cho việc quét lại cấu trúc folder**: Owner → Bản đồ trạng thái → 10 dòng WORK LOG cuối → Ghi chú cho phiên sau.
> Sau mỗi phần hoàn thành: cập nhật Bản đồ trạng thái + **thêm** 1 dòng WORK LOG (R0-4), thêm 1 dòng CHANGELOG (R0-5). WORK LOG chỉ ghi thêm, không sửa dòng cũ.

## 1. Owner
| Phạm vi | Owner | Ghi chú |
| :--- | :--- | :--- |
| `docs/**` | NamhocFPT | ADR mới phải được cả nhóm duyệt |

## 2. Danh mục tài liệu
| File | Nội dung | Phải cập nhật khi | Trạng thái |
| :--- | :--- | :--- | :--- |
| `architecture.md` | 4 giai đoạn, hạ tầng, luồng dữ liệu, 2 vòng phản hồi | Đổi luồng/thành phần | 🟡 Chờ kiểm định |
| `qc-gates.md` | 4 cổng QC: vị trí, quy tắc, xử lý khi không đạt | Đổi logic cổng | 🟡 Chờ kiểm định |
| `data-model.md` | Bảng Postgres | Mọi thay đổi `backend/app/db/models.py` (ARCH-05) | 🟡 Chờ kiểm định |
| `api.md` | Endpoint FastAPI | Mọi thay đổi `backend/app/api/routes/*` (ARCH-06) | 🟡 Chờ kiểm định |
| `adr/0001-monorepo-structure.md` | Monorepo, vị trí cổng, pipeline qua API | — | ✅ Chấp nhận (2026-12-03) |
| `So-do-kien-truc-M26.pdf` | Sơ đồ gốc | — | Tham chiếu |
| `project-context.md` | Bối cảnh tổng hợp từ SRS cho agent | Đổi SRS, chốt một điểm lệch G, đổi trạng thái lớn | 🟡 Chờ kiểm định |
| `srs/*.md` (14 file) | SRS rev 13 tách theo module + bảng truy vết FR | Đổi SRS gốc (sửa cả hai nơi) · xong một FR (cột Trạng thái code) | 🟡 Chờ kiểm định |
| `git-workflow.md` | Cấu trúc folder, quy ước commit/branch, dựng repo raw | Đổi cấu trúc folder hoặc quy ước git | 🟡 Chờ kiểm định |

## 3. Quy tắc
- Mọi `.md` ở đây đều phải có bảng CHANGELOG ở đầu file (R0-5). 4 file trên chưa có bảng, nên lần sửa đầu tiên phải thêm bảng.
- ADR đặt tên `adr/NNNN-ten-ngan.md`, gồm các mục: Trạng thái, Ngày, Bối cảnh, Quyết định, Hệ quả. ADR đã chấp nhận thì không sửa nội dung; muốn thay thì viết ADR mới ghi "Thay thế ADR NNNN".
- Tài liệu phải mô tả đúng code. Thấy lệch thì báo theo R0-2, không tự sửa một phía.

## 4. WORK LOG
| Ngày | Người yêu cầu | Thực hiện bởi | Hành động | Phạm vi (file::hàm) | Kiểm định | Được phép bởi | Ghi chú cho phiên sau |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 2026-12-03 | NamhocFPT | Human: NamhocFPT | Tạo bộ tài liệu + ADR 0001 (commit `e717514`) | `docs/**` | — | — | — |
| 2026-12-03 | NamhocFPT | Claude agent | Tạo `docs/spec.md` | `docs/spec.md` | — | — | Không sửa tài liệu cũ |
| 2026-12-03 | NamhocFPT | Claude agent | Cập nhật `docs/README.md`: thêm CHANGELOG, `spec.md`, link Hiến pháp | `docs/README.md` | — | — | — |
| 2026-12-03 | NamhocFPT | Claude agent | Đính chính: lịch sử git dựng lại thành 7 commit raw theo `docs/git-workflow.md` mục 4; hash `e717514` ở các dòng trên không còn trên GitHub | — | — | — | Tra commit thật bằng `git log --oneline -- docs/` |
| 2026-12-03 | NamhocFPT | Claude agent | Tạo `docs/git-workflow.md` (cấu trúc folder, đặt file mới, quy ước commit/branch, chuỗi 7 commit raw, quy trình hằng ngày) | `docs/git-workflow.md` | Chạy thử chuỗi lệnh dựng repo trên bản sao (Linux) | — | Đã thêm vào bảng mục 2 |
| 2026-12-03 | NamhocFPT | Claude agent | `git-workflow.md`: thêm bước đặt email noreply và mục 6 xử lý lỗi GH007 | `docs/git-workflow.md` | Đối chiếu: 7 commit local mang email gmail riêng → nguyên nhân bị chặn | — | Commit dựng raw phải được ghi lại tác giả bằng `rebase --exec ... --reset-author` trước khi push |
| 2026-12-03 | NamhocFPT | Claude agent | Thêm luật nhánh cá nhân R0-7 vào CONSTITUTION/AGENTS, viết lại mục 3, 5, 6 của `git-workflow.md` | `docs/git-workflow.md` (+ `CONSTITUTION.md`, `AGENTS.md` ở gốc) | Đối chiếu chéo tên luật/mục giữa 3 file; kiểm tra UTF-8 | — | Thay đổi này nên đi qua nhánh `namhocfpt/docs/branch-rule` (áp dụng R0-7 ngay) |
| 2026-12-03 | NamhocFPT | Claude agent | Đưa SRS rev 13 vào repo: `docs/srs/` (13 file module nguyên văn + khung "Cho agent" + README truy vết 31 FR); tạo `docs/project-context.md`; cập nhật CONSTITUTION v1.6, AGENTS, docs/README | `docs/srs/*`, `docs/project-context.md` | Đối chiếu: mọi dòng SRS có mặt trong bộ file (trừ 3 dòng tiêu đề/tóm tắt đã viết lại trong srs/README), đủ 31 FR; điểm lệch G1–G12 đối chiếu với code bằng grep | — | G1–G12 chưa chốt; ưu tiên chốt G1, G2, G3 trước tuần 1 |
