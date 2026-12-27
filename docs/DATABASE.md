# Mô hình dữ liệu và quy tắc ghi

Bản 0.2 • PostgreSQL + PostGIS • BE2 quản lý migration, BE1 quản lý phiên bản danh mục. Đây là thiết kế để tạo migration. Tên cột nội bộ có thể đổi nếu giữ hợp đồng và bất biến.

## Vì sao tách phiếu và sự kiện?

P01 và P02 có thể cùng báo một ổ gà. Sửa đường một lần nhưng phải trả lời hai lần. Vì vậy, hạn và kênh trả lời nằm ở phiếu. Đơn vị chủ trì thuộc sự kiện. Lịch sử ghép cho biết vì sao cả hai phiếu cùng đến một đơn vị.

~~~mermaid
erDiagram
  TICKET ||--o{ SUPPLEMENT : receives
  TICKET ||--o{ MEMBERSHIP : links
  INCIDENT ||--o{ MEMBERSHIP : groups
  INCIDENT ||--o{ ASSIGNMENT : routes
  RULE ||--o{ ASSIGNMENT : justifies
  INCIDENT ||--o{ RESULT : produces
  RESULT ||--o{ DELIVERY : generates
  TICKET ||--o{ DELIVERY : receives
  DELIVERY ||--o{ FEEDBACK : receives
  INCIDENT ||--o{ DECISION : records
~~~

## Từ điển dữ liệu

Mặc định id là UUID sinh tại máy chủ, *_id là khóa ngoại cùng kiểu trừ source_id và mã ngoài. API dùng chuỗi để hỗ trợ mã mẫu. Thời gian timestamptz lưu theo UTC, hiển thị Asia/Ho_Chi_Minh. Ngày danh mục tính theo giờ địa phương. Khoảng hiệu lực [from, to), to rỗng nghĩa là chưa hết hạn. Bảng thay đổi có version bigint dương, created_at, updated_at. Trường tùy chọn đánh dấu ?.

| Bảng | Cột nghiệp vụ chính | Ràng buộc |
|---|---|---|
| actors, grants | subject text, role enum, scope_kind, scope_id, valid_from, valid_to? | subject duy nhất. Một người có nhiều quyền theo địa bàn, nguồn, sự kiện hoặc đơn vị. |
| tickets | channel, source_id, raw_text, received_at, ingested_at, due_at, payload_digest, status, commune_id?, issue?, point?, asset_id?, route_code?, chainage_m?, priority | unique(channel,source_id). Bản gốc và hạn bất biến. Trạng thái INBOX, VERIFIED, EXCLUDED. |
| supplements | ticket_id, actor_id, text, created_at | Chỉ thêm. Không nối đè nội dung nguồn. |
| incidents | code, state, owner_scope_id, issue?, asset_version_id?, primary_unit_id?, closed_at?, archived_at?, related_id?, round_no | code duy nhất. Việc tạm rỗng được archive, loại khỏi truy vấn mặc định. Không xóa cứng. |
| memberships | ticket_id, incident_id, start_at, end_at?, reason, actor_id | Tối đa một liên kết đang mở trên một phiếu. end_at phải sau start_at. |
| communes, aliases | code, name, version, valid_from, valid_to?, old_name, district_hint?, target_id | Bí danh có thể ra nhiều xã. Không ép unique theo chuỗi tên. |
| populations | commune_id, period, population bigint, source_version | unique(commune_id,period), dân số dương. Thiếu dữ liệu để trống bản ghi. |
| units, assets | code, name, kind, operator_id?, contract_status?, route_code?, start_m?, end_m?, handover, valid_from, valid_to?, version | Với tuyến, start_m < end_m. Khớp start_m ≤ lý trình < end_m. Một đoạn có thể qua nhiều xã qua asset_communes. |
| rules | issue, scope_id, asset_kind, handover, contract_status?, recommended_action, support_unit_id?, unit_id, escalation_unit_id?, document, clause, valid_from, valid_to?, version, reviewer_id?, verification | Hằng phiên bản. Chỉ DEMO cho môi trường mẫu hoặc VERIFIED đã duyệt. Xung đột không chọn dòng đầu. |
| suggestions | ticket_id, input_version, task, model_version, catalog_version, input_ref, confidence?, calibration_id?, payload jsonb, computed_at | Chỉ kết quả gợi ý và mã lý do. Không sao chép văn bản gốc vào payload. |
| assignments | incident_id, unit_id, rule_id, basis_snapshot jsonb, proposed_by, approved_by?, status, started_at?, ended_at?, reason? | Một ACTIVE và tối đa một PROPOSED cho mỗi sự kiện. Giữ nguyên trích dẫn lúc duyệt. |
| decisions | incident_id, kind, status, actor_id, target_unit_id?, reason, decided_at? | Tách SUPPORT, ESCALATION, RETURN, REOPEN. Một đề nghị leo thang chờ duyệt tại một thời điểm. |
| results | incident_id, round_no, body, evidence_refs[], submitted_by, approved_by?, approved_at? | Một kết quả được duyệt mỗi vòng. Chứng cứ là ID file được phân quyền. |
| deliveries | result_id, ticket_id, channel, status, send_key, sent_at?, response_due_at?, resolution? | unique(result_id,ticket_id), unique(send_key). QUEUED, SENT, FAILED, UNKNOWN. resolution là CONFIRMED, NO_RESPONSE, UNRESOLVED hoặc REVIEWED_RESOLVED. |
| feedback | delivery_id, external_id, outcome, rating?, note?, received_at | unique(delivery_id,external_id). Điểm tùy chọn 1–5 là quy ước demo. |
| social_signals | provider_key, keyword, observed_at, scope_id?, incident_id?, data_origin, integration_mode, provider_status, stale, matched_by? | unique(provider_key,observed_at). Không lưu hồ sơ tài khoản. |
| audit_log | occurred_at, actor_ref, action, target_ref, change jsonb, reason | Sáu trường đề xuất. change giữ before/after tối thiểu, phiên bản căn cứ, request_id. Chỉ append. |
| commands | actor_id, operation, resource, key, digest, response, created_at | unique(actor_id,operation,resource,key). Chỉ lưu biên nhận tối thiểu, không dùng cache làm nguồn. |
| jobs | kind, dedup_key, ref_id, run_at, lease_until?, attempts, status, last_error_code? | unique(kind,dedup_key). Retry cập nhật cùng hàng. |

Quy ước bổ sung cho triển khai: mã nguồn và mã danh mục là text, tọa độ geography(Point,4326), chainage_m integer không âm, điểm đánh giá smallint, cờ boolean. issue và state lấy enum từ openapi.yaml. Tạo CHECK ở DB cho miền hữu hạn. Ánh xạ version phiếu và version sự kiện riêng. Không trả raw_text ngoài phạm vi.

## Chỉ mục cần có

~~~sql
CREATE UNIQUE INDEX one_current_incident ON memberships(ticket_id)
  WHERE end_at IS NULL;
CREATE UNIQUE INDEX one_active_owner ON assignments(incident_id)
  WHERE status = 'ACTIVE';
CREATE UNIQUE INDEX one_pending_assignment ON assignments(incident_id)
  WHERE status = 'PROPOSED';
CREATE INDEX inbox_scope_due ON tickets(commune_id, status, due_at, id);
CREATE INDEX ticket_geo ON tickets USING gist(point);
CREATE INDEX ticket_segment ON tickets(route_code, chainage_m, received_at);
CREATE INDEX due_jobs ON jobs(status, run_at);
CREATE INDEX timeline ON audit_log(target_ref, occurred_at);
~~~

## Ghi đồng thời và khôi phục

1. Chuẩn hóa mã và thời gian trước khi tính digest. Nếu hai request nhập cùng khóa, dựa vào unique và đọc lại sau xung đột. Digest khác trả CONFLICT ở dòng đó. Mỗi dòng là một transaction.
2. Ghi lệnh lên hồ sơ trong transaction. Kiểm quyền, khóa lặp và phiên bản. Khi ghép, khóa các sự kiện theo id tăng dần rồi khóa phiếu, đọc lại liên kết. Đóng liên kết cũ và mở liên kết mới cùng lúc. Tăng version của cả hai sự kiện và phiếu. Khi tách nhầm, tạo PENDING mới, giữ due_at. Chặn tách phiếu đã có kết quả nếu chưa mở vòng xử lý mới.
3. Duyệt giao phải kiểm lại hiệu lực ma trận và người duyệt. Phiên bản thay đổi trả 409, không dùng bản cache lúc gợi ý. Ghi chủ trì, audit và job trước commit. Khi trả lại, đóng assignment cũ và xóa chủ trì hiện hành. Hỗ trợ không thay assignment.
4. Khi chốt phản hồi, khóa delivery và sự kiện, kiểm lại phiếu chưa giải quyết. Tác vụ 48 giờ chỉ áp dụng cho SENT chưa có phản hồi. Ghi NO_RESPONSE đúng một lần. Phiếu phản hồi muộn giữ lịch sử cũ và mở quy trình xác minh.
5. Job nền và mọi lệnh trên sự kiện tăng version khi thay dữ liệu có thể ảnh hưởng quyết định. Ghi request_id xuyên suốt. Không cấp UPDATE/DELETE trên audit_log cho tài khoản ứng dụng.

## Migration, seed và dữ liệu hết hạn

Tạo schema theo thứ tự quyền và danh mục, phiếu và sự kiện, xử lý, job và audit, chỉ mục. Kiểm upgrade trên DB trắng và bản có dữ liệu. Thay đổi phá vỡ tương thích phải tách bước thêm cột, backfill, chuyển đọc rồi mới bỏ cột trong lần phát hành khác. Sao lưu trước khi thay đổi. Thử phục hồi ở DB riêng. Không rollback bằng xóa volume.

Seed demo dùng khóa tự nhiên ổn định, cùng mã ngoài P01–P22 theo TEST_PLAN. Tạo tài khoản theo vai trò, danh mục và quy tắc trước. Ba snapshot cách ly raw, resolved và rehearsal theo TEST_PLAN. Không seed đè quyết định người dùng.

Giả định lưu trữ bảng 46 cần được duyệt trước dùng thật. Nếu phát sinh, xóa bản sao văn bản đầu vào sentiment sau 90 ngày, mã băm tác giả sau 30 ngày, ghi âm sau xác nhận phiếu. Ưu tiên không lưu nếu không cần. Job retention chạy theo danh sách trường cho phép, có dry-run, đếm và log số lượng, tách khỏi dọn cache. Không áp hạn của mã tác giả cho khóa chống trùng phiếu. Không đưa nội dung đã xóa trở lại khi phục hồi backup.

## Ánh xạ bổ sung cho API

- Detail đọc raw_text từ tickets. Ticket.overdue tính theo Clock và hạn vòng hiện hành (vòng đầu dùng due_at) cho phiếu đang chờ xử lý, không lưu cờ cố định. Với vòng hiện hành đã gửi, dừng báo trễ xử lý và dùng response_due_at cho việc chờ xác nhận. Lịch sử chậm trả vẫn đo từ sent_at so với due_at.
- Issue quyết định lĩnh vực qua một bảng ánh xạ trong domain. Input không cho người nhập chỉ định hạn. Catalog.entries dùng mã và tên. Bản demo dùng ID chứng cứ có sẵn trong kho mẫu. Không nhận URL bên ngoài thay cho quyền đọc.
- Incident.allowed_actions tính theo quyền, trạng thái và phạm vi ở thời điểm đọc. Tất cả lệnh dùng version của tài nguyên trên URL. Với verifyFault liên kết phiếu mới, khóa và đọc lại phiếu, chỉ nhận nếu còn VERIFIED trong hồ sơ tạm NEW. Không tin version tình cờ của hồ sơ cũ thay cho kiểm tra này.
- Để kiểm tra người duyệt, ghi actor thật trong audit ở phía máy chủ. Khóa phiên bản khi tạo đề xuất. Lệnh từ chối phải có lý do. Lịch sử đã lọc trả về Event.change dạng văn bản. Khi EXCLUDED hoặc tách, không mất lịch sử liên kết.

## Ràng buộc và lịch sử v0.2

Các nhóm dưới đây bổ sung cho từ điển. Mỗi nhóm mô tả dữ liệu cần lưu, có thể dùng bảng hiện có nếu giữ đủ khóa và lịch sử.

| Nhóm | Dữ liệu và kiểm tra bắt buộc |
|---|---|
| Địa giới | commune_versions có commune_id, center, boundary MultiPolygon 4326 tùy nguồn, hiệu lực và source_version. landmarks có tên chuẩn, alias, loại, point tùy chọn và phiên bản. landmark_communes cho phép nhiều xã. Thiếu boundary thì báo chưa đối chiếu GPS. |
| Tài sản | asset_communes nối đoạn với các xã. Chỉ mục tuyến và khoảng lý trình. contract_status gồm ACTIVE, STOPPED, UNKNOWN, độc lập với handover. Thiếu hoặc chồng đoạn phải xác minh. Dữ liệu xác nhận trên sự kiện dùng cho routing, không tự lấy phiếu đầu nếu các phiếu mâu thuẫn. |
| Vòng xử lý | incident_rounds khóa (incident_id, round_no), opened_at, closed_at?, prior_state và assignment_id?. round_tickets khóa theo vòng và ticket_id, handling_due_at. Chỉ phát hành cho phiếu của vòng. Khi tái diễn khóa cả hai hồ sơ theo id tăng dần, phiếu và membership hiện hành. |
| Hồ sơ trình | decisions bổ sung proposed_by, reviewed_by?, reviewed_at?, trigger_keys, basis_snapshot, target_unit_id, source_refs, proposed_at?, received_at?, followup_due_at?, receipt_ref?. Một ESCALATION chưa kết thúc mỗi sự kiện, khóa chống lặp theo sự kiện, vòng và nguồn. Duyệt và từ chối đều kiểm khác người trình. |
| Bàn giao | handoffs có assignment_id hoặc decision_id duy nhất theo loại, target_unit_id, send_key duy nhất, trạng thái, mode tích hợp, mã nhận và giờ nhận nếu có. Chỉ đích có grant được xác nhận. Không thay primary_unit_id khi hỗ trợ hoặc trình. Đóng grant tạm khi xong. |
| Kết quả | results giữ lần nộp, trạng thái SUBMITTED, RETURNED hoặc APPROVED và lý do trả. Chỉ một kết quả được duyệt mỗi vòng bằng unique có điều kiện. UNKNOWN chặn retry đến lúc đối soát. REVIEWED_RESOLVED không phải điểm hài lòng. |
| Hiệu chỉnh | calibrations bất biến theo task, model_version, dataset_version và score_threshold. Ghi n, k, alpha, upper_bound, evaluated_at và kết luận. Kiểm 0 ≤ k ≤ n. n=0 không có cận và không được duyệt nhanh. |
| Truy vết | audit_log.change giữ suggestion_id và decision_id khi có, kể cả chọn khác. suggestions tham chiếu phiên bản đầu vào bất biến gồm phiếu, supplement và mã danh mục. Với rule lưu mã và phiên bản luật, lý do thiếu điểm. Không sao chép raw_text. access_log ghi actor, scope, action, target, outcome, occurred_at, request_id riêng. |
| Tín hiệu | Lưu id, provider_key, keyword, observed_at, scope, is_trending, mention_count? và metadata nguồn. Khớp qua signal_id và incident_id duy nhất theo cặp, lưu người xác nhận. Giữ từng nguyên nhân ưu tiên để tránh xóa nhầm khi một nguồn hết hiệu lực. |
| Hàng đợi | jobs có giới hạn lần thử và trạng thái cần đối soát khi hết lượt. commands giữ biên nhận tối thiểu qua toàn bộ thời gian có thể retry. Chưa duyệt TTL thì không tự xóa. Import lưu tiến độ theo chỉ số dòng để phục hồi lô gián đoạn. |

Khi kết quả đến đồng thời với phản hồi, mọi đường ghi lấy khóa cùng thứ tự từ sự kiện tới phiếu rồi delivery. Kiểm lại round_no và version trước commit. Phản hồi muộn không sửa kết quả của vòng khác. Khi ghép lại hồ sơ PENDING sau tách, chỉ archive nguồn nếu rỗng và chưa có giao việc hiệu lực. Không tách mất phiếu cuối của hồ sơ đã giao.

M7 bắt đầu từ danh mục xã được phép rồi LEFT JOIN số phiếu để giữ xã có số 0. Lấy dân số đúng kỳ và phiên bản. Không trả số loại ngoài phạm vi được xem. Trong demo baseline là tập xã IOC được cấp của tỉnh mẫu, ghi rõ tập tính trên kết quả.
