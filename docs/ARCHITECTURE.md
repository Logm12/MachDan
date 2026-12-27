# Kiến trúc, quy ước code và vận hành

Đề xuất 0.2 • Đọc cùng PRD. Nếu repo đã có stack tương đương, giữ stack đó và cập nhật cách chạy. Không viết lại dự án chỉ để khớp tên thư viện.

## Chia việc cho ba người

| Chủ trì | Sở hữu | Bàn giao đầu tiên | Review chéo |
|---|---|---|---|
| Tech 1 (BE1) · Long | catalogs, analysis, matching, routing, social, coverage | Hàm thuần chạy được với QL80 và Xuân Du, mẫu kết quả đúng schema | BE2 kiểm quyền và trường hợp thiếu dữ liệu |
| Tech 2 (BE2) · nghiệp vụ và tích hợp | auth, intake, workflow, audit, scheduler, persistence, migration, triển khai | Nhập → hộp việc → giao, DB tạm và tài khoản test | BE1 kiểm bất biến và đồng hồ |
| FE | ứng dụng web, client sinh từ OpenAPI, mock, E2E | Hộp việc và chi tiết chạy cùng fixture khi API chưa xong | BE2 kiểm lỗi/quyền, BE1 kiểm giải thích |

BE2 điều phối phiên bản OpenAPI và thứ tự migration. Người đổi hành vi cập nhật hợp đồng và test trong cùng PR. FE có thể làm song song từ schema. Hai backend không tự định nghĩa hai enum trạng thái.

## Cách chạy đề xuất

Repo mới dùng Python 3.12, FastAPI, Pydantic v2, SQLAlchemy 2, Psycopg 3, Alembic, HTTPX và uv. Dùng pytest, Ruff, mypy, GitHub Actions. Khóa uv.lock. Scikit-learn và SciPy cho baseline và thống kê. Tách PyTorch, Transformers thành nhóm ML tùy chọn. PostgreSQL + PostGIS lưu nghiệp vụ và truy vấn khoảng cách. React + TypeScript strict, Vite, Leaflet cho bản đồ. Đóng gói Docker Compose. Worker dùng cùng code với API, nhận việc từ bảng jobs. Chưa cần Redis hoặc broker riêng. Bản demo dùng dữ liệu tổng hợp và bản đồ địa phương tĩnh.

~~~mermaid
flowchart TD
  Web["Web cán bộ và IOC"] --> API["FastAPI · quyền và hợp đồng"]
  File["CSV qua trình nhập"] --> API
  API --> Use["Ca sử dụng và quy tắc"]
  Use --> DB["PostgreSQL và PostGIS"]
  Use --> Engine["Gợi ý và danh mục"]
  DB --> Worker["Worker theo lịch"]
  Worker --> Use
  Worker --> Provider["Adapter VNPT hoặc mô phỏng"]
~~~

- web/src chia theo inbox, detail, routing, coverage. API client sinh trong web/src/generated. Mọi request đi qua lớp client chung.
- backend/app gồm api, core, domain, intelligence, application, integrations, infrastructure, workers. Domain không import FastAPI, ORM hay SDK hãng. Route chuyển DTO thành lệnh. Use case kiểm quyền, phiên bản, trạng thái. Repository giữ SQL. Adapter chuẩn hóa lỗi.
- backend/migrations, backend/tests, web/tests, fixtures/demo và docs nằm trong repo. Chỉ commit fixture tự viết. Giữ file tải lên ngoài web root, kiểm quyền khi đọc.
- Khi tiếp nhận, ghi phiếu, việc tạm, audit và job trong một transaction. Commit trước khi gọi dịch vụ chậm. Hộp việc đọc được ngay cả khi kết quả AI chưa có. Kết quả đến muộn mang version cũ phải bỏ.
- Worker lấy job đến hạn bằng khóa hàng SKIP LOCKED, đặt lease rồi commit. Không giữ transaction qua mạng. Retry theo khóa tác vụ. Hết lease thì nhận lại. Nếu gửi timeout chưa rõ phía nhận đã nhận chưa, đối soát bằng mã gửi trước khi thử lại. Kênh không hỗ trợ đối soát thì chuyển người kiểm tra.
- Chế độ simulated, live và disabled tách theo adapter. Mặc định vnSocial simulated, kênh phụ disabled. Live thiếu cấu hình phải báo unavailable. Không âm thầm thay dữ liệu live bằng mẫu. Giao diện luôn ghi nguồn.

## Quy ước review có thể kiểm tra

| Nguyên tắc | Áp dụng | Trả PR khi |
|---|---|---|
| S · một trách nhiệm | assign kiểm quy tắc giao, repository lưu, adapter gửi | Một route vừa SQL vừa gọi mạng vừa duyệt |
| O · mở rộng qua giao diện | Thêm adapter mới ở nơi khởi tạo | Sửa hàng loạt if theo tên hãng trong domain |
| L · thay thế được | Chạy cùng bộ test cho simulated và live stub, kể cả timeout và kết quả rỗng | Mock trả thành công cho dữ liệu mà hợp đồng từ chối |
| I · giao diện nhỏ | Tách TrendProvider, SentimentProvider, DeliveryProvider | Dùng một SDK tổng hợp cho hàm chỉ cần đọc xu hướng |
| D · đảo phụ thuộc | Truyền Clock, UnitOfWork và port cần thiết vào use case | Test phải đổi giờ hệ điều hành hay gọi mạng thật |
| DRY | Một nguồn cho quy tắc hạn, enum, kiểm quyền và kiểu API | FE tự cộng bảy ngày hoặc sửa tay client sinh tự động |
| KISS, YAGNI | Bắt đầu bằng hàm thuần và module. Tách abstraction khi có điểm thay đổi thật | Mỗi bảng có một service rỗng hoặc thêm hạ tầng chưa đo nhu cầu |
| Fail fast và tối thiểu quyền | Kiểm cấu hình, định dạng, quyền và phạm vi trước ghi | Nhận actor, quyền hoặc hạn từ payload người dùng |

Python theo PEP 8, snake_case, Ruff format/check, mypy. TypeScript camelCase, component PascalCase, ESLint, Prettier, tsc --noEmit. Tên miền thống nhất ticket, incident, assignment. Dùng số có đơn vị (radius_m, retry_minutes). Không nuốt exception hay trả chuỗi lỗi SQL. Chú thích giải thích lý do nghiệp vụ. Tránh hàm chung chỉ vì hai đoạn trông giống nhau. Khóa dependency bằng lockfile. Mọi thời gian qua Clock và có múi giờ.

Ví dụ, một người dùng bấm “Duyệt” hai lần. API tra khóa lặp sau khi xác thực và kiểm quyền, trước khi so version. Cùng payload thì trả kết quả đã lưu. Khóa mới với version cũ nhận 409. Không dựa vào việc nút đã bị vô hiệu hóa trên trình duyệt.

## Chính sách cache và dọn dẹp

Mặc định không cache hồ sơ, quyền, nhật ký, phản hồi người dân hay lệnh ghi. HTTP trả Cache-Control: no-store cho dữ liệu riêng. Các TTL dưới đây là đề xuất để thử, trừ lịch thử lại vnSocial.

| Lớp | Khóa, tuổi thọ | Khi nào làm mới, ai chịu trách nhiệm |
|---|---|---|
| FE trong bộ nhớ | user + scope + filter + cursor, tối đa 30 giây | Sau lệnh thành công hủy query liên quan và tải lại. Logout/đổi quyền hủy request cũ, xóa store, không dùng localStorage cho phiếu. |
| Danh mục | province + version + ngày hiệu lực, 10 phút, LRU tối đa 256 mục/process | BE1 xuất bản phiên bản mới sau commit. Đọc version hiện hành từ DB trước khi tra. Lúc duyệt kiểm lại trong transaction. |
| Mô hình | model_version + checksum, một bản đang phục vụ/process | BE1 kiểm checksum, nạp thử rồi đổi tham chiếu. Không xóa artifact đang dùng hoặc bản rollback. |
| Trending | scope + keyword_set_version + time_bucket, 15 phút | Worker lưu lần cập nhật cuối. Khi lỗi giữ bản cũ có nhãn stale, hẹn lại sau 15 phút, không tạo ưu tiên mới từ bản cũ. |
| Tổng hợp M7 | MVP đọc DB. Nếu đo thấy cần, khóa theo scope + kỳ + revision, TTL 60 giây | Tăng revision khi đổi xã, loại phiếu hoặc thay dân số. Không dùng chung cache khác quyền. |

Xóa cache có nghĩa là hệ thống dựng lại được kết quả từ nguồn. Bảng chống lặp, job, dữ liệu quá hạn, log và file gốc không thuộc cache. Mỗi process loại mục hết TTL khi đọc và quét mỗi 5 phút. Khi nhiều request cùng hụt cache, chỉ cho một tác vụ nạp mỗi khóa. Theo dõi hit, miss, eviction, stale, dung lượng và thời gian nạp. Cache lỗi thì đọc nguồn và báo metric.

### Dọn máy phát triển

Chạy từ gốc repo sau khi tắt dev server. Xem trước, kiểm tra file được Git theo dõi, rồi chỉ xóa đúng thư mục sinh tự động. Ví dụ dưới đây dành cho cấu trúc đề xuất. Không chạy trên máy chủ dùng chung.

~~~bash
git status --short
git ls-files -- backend/.pytest_cache backend/.ruff_cache backend/.mypy_cache web/node_modules/.vite web/dist
du -sh backend/.pytest_cache backend/.ruff_cache backend/.mypy_cache web/node_modules/.vite web/dist 2>/dev/null
~~~

Nếu lệnh git ls-files có kết quả, dừng và rà soát. Với thư mục sinh tự động đã được bỏ qua bởi Git, xem trước bằng lệnh thứ nhất. Chỉ chạy lệnh thứ hai khi danh sách đúng.

~~~bash
git clean -ndX -- backend/.pytest_cache/ backend/.ruff_cache/ backend/.mypy_cache/ web/node_modules/.vite/ web/dist/
git clean -fdX -- backend/.pytest_cache/ backend/.ruff_cache/ backend/.mypy_cache/ web/node_modules/.vite/ web/dist/
~~~

Không dùng git clean toàn repo, FLUSHALL, docker compose down -v, xóa .env, volume, uploads, models hoặc cache toàn máy để chữa lỗi build. __pycache__ và *.pyc đặt trong .gitignore. CI chạy trên workspace tạm. Sau dọn, build và chạy lại T01, T10, T14. Nếu sai dữ liệu sau khi xóa, truy nguyên khóa hoặc nguồn thay vì đưa thao tác xóa vào mỗi request.

## Chạy và bàn giao

Đây là giao diện lệnh cần xây, chưa có Makefile. BE2 cung cấp make bootstrap (kiểm công cụ, cài theo lockfile), make up (DB, API, worker, web), make migrate, make seed-demo (idempotent, từ chối ngoài demo), make check (lint, type, schema, test), make e2e, make down (giữ volume). Thứ tự lần đầu là bootstrap, up với DB sẵn sàng trước, migrate, seed-demo, check, e2e. Readiness của API phải chờ migration, không chờ VNPT. /health/live và /health/ready chỉ dùng nội bộ.

Cấu hình mẫu gồm APP_ENV, DATABASE_URL, AUTH_ISSUER, AUTH_AUDIENCE, VNSOCIAL_MODE, SMARTBOT_MODE, SMARTVOICE_MODE, DEMO_CLOCK_ENABLED, LOG_LEVEL. Token ngắn hạn do issuer test cấp, kiểm chữ ký, issuer, audience và hạn. Chỉ lưu token trong bộ nhớ. Không có tài khoản mặc định trên production. Từ chối bật đồng hồ giả ngoài test/demo. Không gửi secret cho AI. Chỉ đưa khóa vào secret store của môi trường.

Theo dõi queue lag, tuổi job lâu nhất, số lần gửi lỗi, p95, max, 403, 409, tỷ lệ dữ liệu thiếu và trạng thái adapter. Cảnh báo khi có bản ghi vượt 300 giây. Khi lỗi bản phát hành, ngừng worker ghi, đối soát job đang chạy, quay lại image trước nếu schema còn tương thích, khôi phục trên DB riêng rồi kiểm T14 trước khi chuyển lưu lượng.

## Quy tắc giao việc cho người và AI

Nhận một FR và test liên quan. Đọc repo, nêu file định sửa, xác định chủ sở hữu. Viết test tái hiện trước khi sửa lỗi. Chỉ sửa phạm vi được giao, giữ thay đổi chưa commit của người khác. Không tự bật API thật, thay căn cứ, chuyển quyền hay xóa dữ liệu. Nếu hợp đồng thiếu, đề xuất thay đổi cụ thể, cập nhật cả schema, mock, client và test trước khi ghép. Kết thúc PR bằng hành vi đã đổi, lệnh đã chạy, kết quả thật, phần chưa thử và cách rollback. Không báo pass cho lệnh chưa chạy.

## Hợp đồng tích hợp VNPT

Tech 2 sở hữu cấu hình, khởi tạo phụ thuộc và Clock. Tech 1 sở hữu hai adapter vnSocial. Application gọi giao diện nội bộ, không import SDK nhà cung cấp. Chỉ tạo adapter kênh phụ khi có nghiệp vụ sử dụng. Không tạo lớp live giả trả dữ liệu mẫu.

| Port | Đầu vào nội bộ | Đầu ra hoặc lỗi |
|---|---|---|
| TrendProvider | Nhóm từ khóa đã loại trùng, phạm vi được phép và thời điểm | Danh sách Signal theo thời điểm, phân biệt danh sách rỗng với lỗi nguồn |
| SentimentProvider | Văn bản đã loại nhận dạng và được phép gửi | Nhãn và confidence nếu có. Thiếu điểm thì bỏ khỏi chỉ số đã hiệu chỉnh |
| DeliveryProvider | Mã gửi bất biến, đích nội bộ, nội dung đã duyệt | Biên nhận, lỗi xác định hoặc UNKNOWN cần đối soát |
| Clock | Môi trường và cấu hình | UTC có múi giờ. Đồng hồ điều khiển qua test harness hoặc CLI demo nội bộ |

Mọi kết quả có ProviderMeta. data_origin là synthetic hoặc authorized. integration_mode là simulated, live hoặc disabled. provider_status là available, degraded hoặc unavailable. Dữ liệu mẫu gửi qua API thật vẫn là synthetic/live. Test double nội bộ chỉ dùng trong kiểm thử. Giữ nguồn của dữ liệu cũ khi đánh dấu stale. Không lấy chế độ hiện tại để ghi lại lịch sử.

### Khi có tài liệu và quyền truy cập

1. Ghi khả năng đã xác minh K1–K6, quota, độ mới, endpoint, auth, timeout và loại dữ liệu được phép. Không đưa credential vào tài liệu hay fixture.
2. Chỉ triển khai các trường được xác nhận. Chuẩn hóa DTO nhà cung cấp ở integrations, chặn gửi dữ liệu có PII. Kiểm tra quyền và giới hạn dữ liệu trước khi gọi mạng.
3. Dùng chung contract test cho simulated và HTTP stub theo tài liệu thật. Phân biệt 401/403, 429, timeout, lỗi 5xx, payload sai, rỗng hợp lệ. Không retry lỗi xác thực. Tôn trọng quota và Retry-After. Với trending lỗi chờ ít nhất 15 phút.
4. Smoke test có chủ đích bằng dữ liệu hư cấu được phép. Ghi bằng chứng đã che thông tin. Bật live theo adapter. Nếu không đạt thì tắt adapter, tiếp tục thủ công. Chuyển sang simulated phải là thao tác tường minh.
5. Nếu khả năng thật không khớp port, đồng bộ hợp đồng, mock, client và test trước khi đổi. Không cam kết chỉ cần điền API key.

Hợp đồng HTTP dùng OpenAPI 3.0.3, phiên bản tài liệu 0.2.0 và giữ prefix /api/v1. Đây là thay đổi chưa tương thích với client v0.1. Sinh lại client sau khi merge. Tech 2 quản lý schema, migration, lockfile. Tech 1 phụ trách getAnalysis, getRoutes và getCoverage qua cùng ứng dụng và cơ chế quyền.
