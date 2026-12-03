# CLAUDE.md — Bộ nhớ dự án cho Claude Code · Labelpilot (M26)

## 📝 CHANGELOG & REVISION HISTORY
| Ngày | Người thực hiện | Tóm tắt thay đổi | Vị trí thay đổi |
| :--- | :--- | :--- | :--- |
| 2026-12-03 | NamhocFPT (yêu cầu) · Claude agent (soạn) | Tạo CLAUDE.md: import CONSTITUTION + AGENTS, thêm Manual Memory riêng cho Claude Code | Toàn bộ file (mới) |

> Claude Code tự nạp file này mỗi phiên. Hai dòng `@` dưới đây nạp toàn bộ Hiến pháp và hướng dẫn agent.
> **Không chép** nội dung của `AGENTS.md` vào đây; muốn sửa luật hay quy trình thì sửa ở `AGENTS.md` / `CONSTITUTION.md`.

@CONSTITUTION.md
@AGENTS.md

## MANUAL MEMORY (người duy trì)

### Quyết định kiến trúc
- ADR-0001: Monorepo `frontend/ backend/ pipeline/ shared/ docs/`. Cổng A, D ở backend; Cổng B, C ở pipeline; pipeline chỉ đi qua API.

### Bài học / lưu ý
- Máy dev là Windows + PowerShell. Không truyền tiếng Việt qua heredoc/stdin của PowerShell vào Python (dễ lỗi font). Sửa `.md` theo từng mục nhỏ.
- Frontend bật COOP/COEP (`public/_headers`), nên R2 phải trả `Cross-Origin-Resource-Policy: cross-origin` thì mới tải được embedding/ONNX.

## AUTO MEMORY (Claude Code tự thêm bên dưới; dọn mỗi tuần)
