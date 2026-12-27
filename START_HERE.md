# Mạch Dân • Bộ tài liệu Antigravity v0.2

IS-NOVA • 27/12/2026 • Track 1, Hành chính công

Giải nén vào thư mục trống rồi mở chính thư mục chứa AGENTS.md trong Antigravity. Nếu đã có repo, so sánh thay đổi trước khi chép vào gốc. Giữ lại hướng dẫn và code riêng của nhóm. Gói này chứa đặc tả và prompt, chưa chứa backend, model, API key, skill bên thứ ba hoặc hai PDF vòng 1.

## Chạy theo thứ tự

| Người chạy | Prompt cần dán vào phiên mới | Khi nào xong |
|---|---|---|
| Tech 2, một lần | [01-foundation.md](prompts/01-foundation.md) | Có môi trường, provider mô phỏng, import path và lệnh test thật |
| Long | [02-tech1.md](prompts/02-tech1.md) | Lần đầu AI-1. Sau đó AI-2 đến AI-5, mỗi lần một mốc |
| Tech 2 | [03-tech2.md](prompts/03-tech2.md) | Sau nền chạy BE-1 đến BE-5, mỗi lần một mốc |
| Người review chéo | [04-review.md](prompts/04-review.md) | Trước mỗi lần merge |
| Chủ adapter | [05-vnpt.md](prompts/05-vnpt.md) | Chỉ rõ một API được cấp, kiểm tra từng khả năng |

Có thể mở phiên mới và gửi nguyên câu sau, đổi tên file và milestone tương ứng.

> Read AGENTS.md and TECH_ASSIGNMENTS.md. Execute prompts/02-tech1.md for AI-2 only. Inspect the current repository first, implement the scoped tasks, run relevant checks and report actual results in Vietnamese.

Nếu Antigravity không tự đọc AGENTS.md, yêu cầu đọc trực tiếp ngay đầu phiên. Không chạy đồng thời prompt 01 và 03 trên cùng nhánh. Khi chưa có VNPT, giữ simulated hoặc disabled. Tệp .env thật phải nằm ngoài Git.

## Bản đồ tài liệu

- [Quy tắc agent](AGENTS.md) và [phân công](TECH_ASSIGNMENTS.md). Ước lượng phần cốt lõi 40,5 giờ Tech 1 và 46,5 giờ Tech 2, chưa tính ML, live, FE và thời gian đợi.
- [PRD](docs/PRD.md) xác định FR01–14 và các giả định demo. [Kiến trúc](docs/ARCHITECTURE.md) xác định stack, adapter, cache, môi trường.
- [Database](docs/DATABASE.md) mô tả ràng buộc. [OpenAPI](docs/openapi.yaml) là hợp đồng nội bộ, không phải tài liệu VNPT. Cần sinh lại client v0.1.
- [AI](docs/AI_SPEC.md), [UI](docs/UI_SPEC.md) và [kiểm thử](docs/TEST_PLAN.md) gồm CSV 22 phiếu, 15 sự kiện, T01–T34 và demo 180 giây.

### Skills tùy chọn

Nếu chưa cài, có thể bắt đầu bằng AGENTS.md. Muốn dùng thêm, tải chọn lọc từ [Agentic Awesome Skills](https://github.com/sickn33/agentic-awesome-skills) bằng PowerShell tại gốc dự án. Ví dụ dưới đây dùng thư mục nguồn mới ngoài dự án.

~~~powershell
$Source = Join-Path $HOME "agentic-awesome-skills"
if (Test-Path $Source) { throw "Inspect the existing checkout before updating it." }
git clone --depth 1 --filter=blob:none --sparse https://github.com/sickn33/agentic-awesome-skills.git $Source
git -C $Source sparse-checkout set skills/clean-code skills/fastapi-pro skills/python-testing-patterns
git -C $Source rev-parse HEAD
Get-ChildItem (Join-Path $Source "skills") -Recurse -File
~~~

Đọc SKILL.md, rà script và điều kiện giấy phép, ghi commit nguồn. Chỉ sau khi rà soát mới copy các thư mục được chọn và giữ thông tin giấy phép áp dụng. Không ghi đè skill cũ.

~~~powershell
$Destination = Join-Path (Get-Location) ".agents/skills"
New-Item -Path $Destination -ItemType Directory -Force | Out-Null
foreach ($Name in @("clean-code","fastapi-pro","python-testing-patterns")) {
    $Item = Join-Path $Source "skills/$Name"
    $Target = Join-Path $Destination $Name
    if ((Test-Path "$Item/SKILL.md") -and -not (Test-Path $Target)) {
        Copy-Item -Path $Item -Destination $Target -Recurse
    }
}
Get-ChildItem $Destination -Filter SKILL.md -Recurse
~~~

Mở lại workspace và yêu cầu agent liệt kê skill nhận diện được. Nếu đã clone từ trước, kiểm tra git status và remote trước khi dùng git pull --ff-only ở kho nguồn. Review lại trước khi cập nhật bản trong dự án.
