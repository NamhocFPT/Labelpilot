# Tài liệu dự án Labelpilot (M26)

## 📝 CHANGELOG & REVISION HISTORY
| Ngày | Người thực hiện | Tóm tắt thay đổi | Vị trí thay đổi |
| :--- | :--- | :--- | :--- |
| 2026-12-03 | NamhocFPT (yêu cầu) · Claude agent (soạn) | Thêm dòng `git-workflow.md` | Bảng mục 3 |
| 2026-12-03 | NamhocFPT (yêu cầu) · Claude agent (soạn) | Thêm bảng CHANGELOG, dòng `spec.md`, link Hiến pháp và chuẩn README | Tiêu đề, bảng file, cuối file |

## 1. Chức năng
Tài liệu kỹ thuật chính thức. Khi có mâu thuẫn, thứ tự ưu tiên: ADR > các file dưới đây > code (xem [CONSTITUTION.md](../CONSTITUTION.md)).

## 3. Cấu trúc

| File | Nội dung |
|---|---|
| [architecture.md](architecture.md) | 4 giai đoạn, thành phần hạ tầng, luồng dữ liệu |
| [qc-gates.md](qc-gates.md) | 4 cổng QC: vị trí, quy tắc, xử lý khi không đạt, code tương ứng |
| [data-model.md](data-model.md) | Bảng Postgres |
| [api.md](api.md) | Endpoint FastAPI |
| [adr/](adr/) | Quyết định kiến trúc (Architecture Decision Records) |
| `So-do-kien-truc-M26.pdf` | Sơ đồ gốc (đặt file PDF vào thư mục này) |
| [git-workflow.md](git-workflow.md) | Cấu trúc folder chuẩn, quy ước commit/branch, dựng repo raw |
| [spec.md](spec.md) | Danh mục tài liệu, trạng thái đồng bộ với code, WORK LOG |

Luật dự án: [CONSTITUTION.md](../CONSTITUTION.md) · Hướng dẫn agent: [AGENTS.md](../AGENTS.md) · Chuẩn README: CONSTITUTION Tầng 3B.
