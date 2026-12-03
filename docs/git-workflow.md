# Git workflow — Cấu trúc folder, quy ước commit và dựng repo raw · Labelpilot

## 📝 CHANGELOG & REVISION HISTORY
| Ngày | Người thực hiện | Tóm tắt thay đổi | Vị trí thay đổi |
| :--- | :--- | :--- | :--- |
| 2026-12-03 | NamhocFPT (yêu cầu) · Claude agent (soạn) | Viết lại mục 3 theo R0-7: tên nhánh cá nhân, quy trình 8 bước tới merge, bật bảo vệ `main`, agent kiểm tra nhánh; mục 5 rút gọn trỏ về 3.2; mục 6 thêm lỗi commit nhầm `main` và push sau rebase | Mục 3, 5, 6 |
| 2026-12-03 | NamhocFPT (yêu cầu) · Claude agent (soạn) | Thêm mục 6: xử lý lỗi push GH007 (lộ email riêng), đặt email noreply cho repo trước khi commit | Mục 4 (bước 0), mục 6 (mới) |
| 2026-12-03 | NamhocFPT (yêu cầu) · Claude agent (soạn) | Tạo file: cấu trúc folder chuẩn và nơi đặt file mới, quy ước commit (type/scope theo folder), branch, chuỗi 7 commit dựng repo raw, quy trình hằng ngày | Toàn bộ file (mới) |

> Luật ràng buộc nằm ở [CONSTITUTION.md](../CONSTITUTION.md) (**R0-7**, **STRUCT-01 → 03**, **ENG-05**, **SEC-03**). File này là hướng dẫn thao tác chi tiết; nếu hai bên mâu thuẫn thì CONSTITUTION thắng.

## 1. Cấu trúc folder chuẩn (raw)

```
Labelpilot/
├── .github/workflows/ci.yml   # CI
├── .gitignore                 # chặn file cấm push (SEC-03)
├── .env.example               # mẫu biến môi trường, KHÔNG có giá trị thật
├── docker-compose.yml         # Postgres (+ API) cho dev
├── Makefile                   # lệnh tắt
├── README.md                  # tổng quan repo (DOC-01)
├── CONSTITUTION.md            # Hiến pháp
├── AGENTS.md · CLAUDE.md      # hướng dẫn AI agent
├── docs/                      # tài liệu + ADR + git-workflow.md (file này)
├── shared/                    # constants.json — nguồn hằng số duy nhất
├── backend/                   # FastAPI
│   ├── app/{api/routes, core, db, schemas, services}/
│   ├── migrations/            # Alembic
│   └── tests/
├── pipeline/                  # GPU theo lô
│   ├── m26_pipeline/
│   ├── notebooks/
│   └── tests/
└── frontend/                  # React + Vite
    ├── public/
    └── src/{api, components, pages/<vai trò>, sam2}/
```

Mỗi folder `backend/ frontend/ pipeline/ shared/ docs/` luôn có `README.md` và `spec.md`. Folder rỗng giữ bằng `.gitkeep`.

### Đặt file mới ở đâu

| Loại file | Đặt tại | Không đặt tại |
| :--- | :--- | :--- |
| Endpoint FastAPI | `backend/app/api/routes/<tên>.py` (gắn router trong `main.py`) | trong `services/` |
| Logic nghiệp vụ / cổng QC backend | `backend/app/services/<tên>.py` | trong route |
| Bảng DB | `backend/app/db/models.py` + migration trong `backend/migrations/` | — |
| Schema request/response | `backend/app/schemas/` | — |
| Test backend / pipeline | `backend/tests/test_<tên>.py` · `pipeline/tests/test_<tên>.py` | cạnh file code |
| Bước xử lý AI | `pipeline/m26_pipeline/<bước>.py` | `backend/` |
| Notebook Colab/Kaggle | `pipeline/notebooks/<NN>-<tên>.ipynb` (đã xoá output) | gốc repo |
| Trang theo vai trò | `frontend/src/pages/<admin|annotator|reviewer|dashboard>/<Tên>Page.tsx` | — |
| Component dùng chung | `frontend/src/components/<Tên>.tsx` | trong `pages/` |
| Gọi API | `frontend/src/api/client.ts` | `fetch` trong component |
| Hằng số / ngưỡng / lớp | `shared/constants.json` | hard-code trong code |
| Tài liệu / quyết định | `docs/<chủ-đề>.md` · `docs/adr/NNNN-<tên>.md` | gốc repo |
| Ảnh, model, embedding, dump DB | **R2 / Google Drive**, không vào git (SEC-03) | bất kỳ đâu trong repo |

Đặt tên: Python `snake_case.py`; component React `PascalCase.tsx`; tiện ích TS `camelCase.ts`; tài liệu `kebab-case.md`.

## 2. Quy ước commit

```
<type>(<scope>): <mô tả ngắn, tiếng Anh, thể mệnh lệnh, ≤ 72 ký tự>

[thân (tuỳ chọn): tiếng Việt được — vì sao thay đổi, ảnh hưởng gì]
[Refs: spec.md / ADR liên quan]
```

**type**

| type | Khi nào |
| :--- | :--- |
| `feat` | thêm chức năng mới |
| `fix` | sửa lỗi |
| `docs` | chỉ sửa tài liệu / README / spec.md |
| `test` | thêm/sửa test, không đổi code chạy |
| `refactor` | đổi cấu trúc code, không đổi hành vi |
| `chore` | cấu hình, dependency, `.gitignore`, CI, script |
| `perf` | tối ưu hiệu năng |

**scope = tên folder** (bắt buộc): `backend` · `frontend` · `pipeline` · `shared` · `docs` · `ci` · `repo` (file ở gốc). Có thể ghi cụ thể hơn bằng dấu `/`: `backend/gate-a`, `pipeline/gate-c`, `frontend/annotator`.

Ví dụ:
```
feat(backend/gate-a): load ground truth into gt_objects on upload
fix(pipeline/gate-c): keep recovered objects out of green lane
docs(frontend): document .env.local setup
chore(repo): block secret files in .gitignore
```

Quy tắc:
1. **Một commit gói trong một folder (một scope).** Ngoại lệ: thay đổi hợp đồng chung (API, `shared/constants.json`, định dạng mask/embedding) có thể sửa nhiều folder trong một commit, khi đó scope ghi folder gốc của thay đổi và thân commit liệt kê các folder bị kéo theo.
2. Mô tả bằng **tiếng Anh ASCII**, vì tiếng Việt có dấu trong `-m` dễ lỗi font trên PowerShell 5. Thân commit dùng tiếng Việt được.
3. Commit kèm cập nhật `spec.md` (WORK LOG) của folder đó (R0-4), không tách thành commit riêng.
4. Email tác giả dùng noreply GitHub. Không commit file trong SEC-03; kiểm tra bằng `git diff --cached --name-only` trước mỗi commit.

## 3. Nhánh cá nhân và merge vào `main` (R0-7)

### 3.1 Đặt tên nhánh
```
<github-username>/<type>/<scope>-<mô-tả-ngắn>
```
Toàn chữ thường, dùng gạch nối, không dấu. `type` và `scope` giống quy ước commit (mục 2).

| Ví dụ | Dùng cho |
| :--- | :--- |
| `namhocfpt/feat/backend-gate-a-gt` | NamhocFPT thêm nạp ground truth ở Cổng A |
| `namhocfpt/fix/pipeline-gate-c-recovered` | NamhocFPT sửa lỗi Cổng C |
| `<username>/feat/frontend-mask-canvas` | thành viên khác làm `MaskCanvas` |
| `<username>/docs/readme-backend` | chỉ sửa tài liệu |

| Nhánh | Quy định |
| :--- | :--- |
| `main` | **Không commit/push trực tiếp.** Chỉ nhận merge qua Pull Request. Luôn chạy được, CI xanh. |
| `<username>/…` | Nhánh cá nhân; chỉ chủ nhánh commit. Người khác muốn sửa phải được chủ nhánh cho phép. |

### 3.2 Quy trình một task (từ tạo nhánh tới merge)

```powershell
# 1) Bắt đầu từ main mới nhất
git switch main
git pull

# 2) Tạo nhánh cá nhân cho task
git switch -c namhocfpt/feat/backend-gate-a-gt

# 3) Code + test + cập nhật spec.md (WORK LOG) + README nếu cần, rồi commit (có thể nhiều commit)
git branch --show-current            # chắc chắn KHÔNG phải main
git status
git diff --cached --name-only        # đối chiếu SEC-03
git add backend
git commit -m "feat(backend/gate-a): load ground truth into gt_objects on upload"

# 4) Trước khi mở PR: cập nhật theo main, xử lý conflict, chạy lại test
git fetch origin
git rebase origin/main               # có conflict: sửa file → git add <file> → git rebase --continue
#   (chạy lại test của folder: pytest -q / npm run build)

# 5) Đẩy nhánh lên GitHub
git push -u origin namhocfpt/feat/backend-gate-a-gt
#   (nhánh đã push trước đó rồi rebase thì đẩy lại bằng: git push --force-with-lease)
```

6) Trên GitHub: **Compare & pull request**, base `main` ← nhánh của bạn. Mô tả PR gồm: làm gì, folder nào, test nào đã chạy, link dòng WORK LOG.

7) Chỉ merge khi đủ **4 điều kiện**: nhánh đã cập nhật theo `main` · CI xanh · `spec.md`/README đã cập nhật · không có file SEC-03. Bấm **Squash and merge**, đặt tiêu đề theo mục 2, rồi **Delete branch**.

8) Dọn local:
```powershell
git switch main
git pull
git branch -d namhocfpt/feat/backend-gate-a-gt
```

### 3.3 Bật bảo vệ `main` trên GitHub (làm một lần, chủ repo)
Vào **Settings → Branches → Add branch protection rule** (hoặc **Rules → Rulesets**), pattern `main`, bật các mục:
- **Require a pull request before merging**
- **Require status checks to pass** → chọn các job CI `backend`, `pipeline`, `frontend`
- **Require branches to be up to date before merging**
- **Block force pushes** và không cho xoá nhánh `main`

Với repo private trên gói GitHub Free, có thể không bật được bảo vệ nhánh; khi đó R0-7 vẫn bắt buộc và mỗi người tự tuân thủ.

### 3.4 Agent làm việc với nhánh
- Việc đầu tiên trước khi sửa file: `git branch --show-current`.
- Đang ở `main` hoặc nhánh của người khác thì **dừng**, đề xuất tên nhánh và chờ người yêu cầu đồng ý rồi mới tạo.
- Agent không tự push, tự mở PR hay tự merge khi chưa được yêu cầu; ghi tên nhánh vào cột "Ghi chú cho phiên sau" của WORK LOG.

## 4. Dựng repo raw lần đầu (chuỗi 7 commit)

Chỉ làm khi repo **chưa push lần nào** (lệnh `git branch -r` trả về rỗng). Các lệnh dưới đây dựng lại lịch sử thành 7 commit, mỗi commit một phần của repo. File trên đĩa giữ nguyên, chỉ thay commit.

| # | Commit | Nội dung |
| :--- | :--- | :--- |
| 1 | `chore(repo): add root config, env template, docker compose and CI` | `.gitignore`, `.env.example`, `docker-compose.yml`, `Makefile`, `.github/` |
| 2 | `docs(repo): add constitution, agent guide and repo README` | `CONSTITUTION.md`, `AGENTS.md`, `CLAUDE.md`, `README.md` |
| 3 | `docs(docs): add architecture, QC gates, data model, API, ADR 0001, git workflow` | `docs/` |
| 4 | `feat(shared): add shared constants (classes, lanes, review codes, QC thresholds)` | `shared/` |
| 5 | `feat(backend): scaffold FastAPI (batches, gate A, queue, gate D, COCO export)` | `backend/` |
| 6 | `feat(pipeline): scaffold GPU pipeline (YOLO-World, gate B, SAM2, gate C, shards)` | `pipeline/` |
| 7 | `feat(frontend): scaffold React + Vite app (4 role pages, SAM2 ONNX decoder)` | `frontend/` |

Windows PowerShell, chạy **từ thư mục gốc repo**:
```powershell
git config user.email "187205486+NamhocFPT@users.noreply.github.com"   # BẮT BUỘC: email noreply (xem mục 6)
git branch -r                       # phải rỗng (chưa push)
git branch backup-scaffold          # giữ bản cũ phòng khi cần quay lại
git update-ref -d HEAD              # bỏ commit cũ; file trên đĩa KHÔNG đổi
git read-tree --empty               # làm trống index (chỉ index, không đụng file) để .gitignore mới có hiệu lực

git add .gitignore .env.example docker-compose.yml Makefile .github
git commit -m "chore(repo): add root config, env template, docker compose and CI"

git add CONSTITUTION.md AGENTS.md CLAUDE.md README.md
git commit -m "docs(repo): add constitution, agent guide and repo README"

git add docs
git commit -m "docs(docs): add architecture, QC gates, data model, API, ADR 0001, git workflow"

git add shared
git commit -m "feat(shared): add shared constants (classes, lanes, review codes, QC thresholds)"

git add backend
git commit -m "feat(backend): scaffold FastAPI (batches, gate A, queue, gate D, COCO export)"

git add pipeline
git commit -m "feat(pipeline): scaffold GPU pipeline (YOLO-World, gate B, SAM2, gate C, shards)"

git add frontend
git commit -m "feat(frontend): scaffold React + Vite app (4 role pages, SAM2 ONNX decoder)"
```

> Đã chạy thử toàn bộ chuỗi này trên bản sao repo ngày 2026-12-03: ra 7 commit (5 · 4 · 9 · 3 · 29 · 17 · 19 file, tổng 86), `git status` rỗng, không có file nào thuộc SEC-03, file trên đĩa không đổi.

Kiểm tra trước khi push:
```powershell
git status --short                  # phải rỗng: không còn file nào chưa commit
git log --oneline                   # đúng 7 commit
git ls-files | Select-String '\.env$|\.env\.local|tsbuildinfo|\.pem$|\.key$|kaggle|credentials|\.pt$|\.onnx$|\.npy$'   # phải rỗng
```
Đẩy lên GitHub, rồi xoá branch dự phòng:
```powershell
git push -u origin main
git branch -D backup-scaffold
```
macOS/Linux: dùng đúng các lệnh `git` ở trên, riêng lệnh kiểm tra thay bằng `git ls-files | grep -E '…'`.

## 5. Quy trình hằng ngày

Làm theo **mục 3.2**. Tóm tắt: `git switch main` → `git pull` → `git switch -c <username>/<type>/<scope>-<mô-tả>` → code, test, ghi log → commit → `git rebase origin/main` → push nhánh → Pull Request → đủ 4 điều kiện → Squash and merge → xoá nhánh.

## 6. Lỗi thường gặp khi push

### Lỡ commit lên `main` ở máy local (chưa push)
```powershell
git switch -c <username>/<type>/<scope>-<mô-tả>   # đưa các commit sang nhánh mới
git switch main
git reset --hard origin/main                      # trả main local về giống GitHub
git switch <username>/<type>/<scope>-<mô-tả>      # làm tiếp trên nhánh
```
`reset --hard` chỉ an toàn khi đã tạo nhánh ở dòng đầu; agent phải xin phép trước khi chạy (DATA-03).

### `rejected ... (non-fast-forward)` khi push nhánh sau khi rebase
Dùng `git push --force-with-lease`, **chỉ** trên nhánh cá nhân của mình, không bao giờ trên `main`.

### GH007: `Your push would publish a private email address`
Commit đang mang email thật, thường lấy từ `git config --global`, trong khi GitHub bật chế độ bảo vệ email riêng tư. **Không tắt chế độ bảo vệ.** Thay vào đó, đặt email noreply cho repo rồi ghi lại tác giả các commit **chưa push**:

```powershell
git config user.email "<id>+<username>@users.noreply.github.com"   # lấy ở github.com/settings/emails
git rebase --root --exec "git commit --amend --no-edit --reset-author"   # khi chưa có commit nào trên GitHub
# hoặc chỉ các commit chưa push:  git rebase origin/main --exec "git commit --amend --no-edit --reset-author"
git log --format="%h %ae %s"        # mọi dòng phải là ...@users.noreply.github.com
git push -u origin main
```
Mỗi thành viên nên đặt email noreply ngay từ đầu, cho repo này hoặc cho cả máy (`git config --global user.email ...`).

