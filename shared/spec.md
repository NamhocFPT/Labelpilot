# shared/spec.md — Hằng số dùng chung

## 📝 CHANGELOG & REVISION HISTORY
| Ngày | Người thực hiện | Tóm tắt thay đổi | Vị trí thay đổi |
| :--- | :--- | :--- | :--- |
| 2026-12-03 | NamhocFPT (yêu cầu) · Claude agent (soạn) | Thêm dòng WORK LOG đính chính hash commit scaffold (lịch sử dựng lại thành chuỗi commit raw) | Mục WORK LOG |
| 2026-12-03 | NamhocFPT (yêu cầu) · Claude agent (soạn) | Đổi quy tắc duyệt theo R0-3 v1.1 (người yêu cầu đồng ý, không chờ Owner); thêm log tạo `shared/README.md` | Mục 1, mục 4 |
| 2026-12-03 | NamhocFPT (yêu cầu) · Claude agent (soạn) | Tạo spec.md: Owner, danh mục khoá trong constants.json, quy tắc đổi giá trị, WORK LOG | Toàn bộ file (mới) |

> Tuân thủ [`CONSTITUTION.md`](../CONSTITUTION.md) và [`AGENTS.md`](../AGENTS.md). Agent đọc file này **thay cho việc quét lại cấu trúc folder**: Owner → Bản đồ trạng thái → 10 dòng WORK LOG cuối → Ghi chú cho phiên sau.
> Sau mỗi phần hoàn thành: cập nhật Bản đồ trạng thái + **thêm** 1 dòng WORK LOG (R0-4), thêm 1 dòng CHANGELOG (R0-5). WORK LOG chỉ ghi thêm, không sửa dòng cũ.

## 1. Owner
| Phạm vi | Owner | Ghi chú |
| :--- | :--- | :--- |
| `shared/constants.json` | NamhocFPT | Đổi giá trị nào cũng phải được người yêu cầu đồng ý trong phiên và ghi căn cứ vào WORK LOG (CONST-01) |

## 2. Danh mục khoá và nơi dùng
| Khoá | Giá trị hiện tại (tóm tắt) | Dùng ở |
| :--- | :--- | :--- |
| `classes` | 8 lớp BDD100K | backend, frontend, pipeline |
| `small_object_area_px` | 1024 (= 32×32) | pipeline (`small_objects`), backend (Cổng D) |
| `lanes` | green / yellow / red | cả ba |
| `review_sampling` | red 1.0 · yellow 0.2 · green 0.05 · gold 0.05 | backend (`gate_d.should_sample`) |
| `review_error_codes` | missing_region, extra_region, wrong_class, missed_object, merge_split | backend, frontend |
| `object_sources` | detected / recovered / manual | backend, pipeline |
| `thresholds.*` | gate_b_recovered_max_iou 0.5 · gate_c_max_point_rounds 3 · gate_d_pass_iou 0.9 · gate_d_pass_iou_small_or_occluded 0.8 · green_error_rate_max 0.05 | pipeline (B, C), backend (D) |

## 3. Quy tắc
- Đây là **nguồn duy nhất**; không chép giá trị sang code (CONST-01).
- **Thêm** khoá được phép khi có task rõ ràng. **Đổi tên/xoá** khoá thì phải sửa đồng thời cả ba nơi và chạy test cả ba.
- Đổi `classes` là thay đổi phạm vi dự án, cần cả nhóm đồng ý (R0-2).
- Ngưỡng chỉ hiệu chỉnh dựa trên **val**; ghi số liệu căn cứ vào WORK LOG (DATA-02).
- Đổi `shared/` thì phải build lại frontend (ADR 0001).

## 4. WORK LOG
| Ngày | Người yêu cầu | Thực hiện bởi | Hành động | Phạm vi (file::hàm) | Kiểm định | Được phép bởi | Ghi chú cho phiên sau |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 2026-12-03 | NamhocFPT | Human: NamhocFPT | Tạo `constants.json` với giá trị khởi đầu (commit `e717514`) | `shared/constants.json` | — | — | Ngưỡng là giá trị khởi đầu, chưa hiệu chỉnh trên val |
| 2026-12-03 | NamhocFPT | Claude agent | Tạo `shared/spec.md` | `shared/spec.md` | Đối chiếu khoá với file JSON | — | Không sửa constants |
| 2026-12-03 | NamhocFPT | Claude agent | Tạo `shared/README.md` (chức năng + cấu trúc) | `shared/README.md` | Đối chiếu nơi đọc constants trong 3 folder bằng grep | — | — |
| 2026-12-03 | NamhocFPT | Claude agent | Đính chính: lịch sử git dựng lại thành 7 commit raw theo `docs/git-workflow.md` mục 4; hash `e717514` ở các dòng trên không còn trên GitHub | — | — | — | Tra commit thật bằng `git log --oneline -- shared/` |
