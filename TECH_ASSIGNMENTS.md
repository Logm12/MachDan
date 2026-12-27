# Phân công hai Tech • Mạch Dân v0.2

Long phụ trách Tech 1. Tech 2 phụ trách nền backend, tích hợp và vận hành. Cả hai viết API, kiểm thử và review chéo. Người viết chức năng chịu trách nhiệm test chức năng đó. Thời lượng dưới đây là ước lượng giờ tập trung, chưa tính đợi quyền, gán nhãn, FE hoặc thời gian huấn luyện.

## Cách phối hợp

1. Tech 2 chạy prompt 01 trên nhánh nền. Long chuẩn bị T1-02 và T1-03 từ tài liệu ngay. Hai người thống nhất DTO, version, quyền, lỗi và ví dụ trước khi sửa file chung. FE dùng openapi.yaml v0.2.0 để tạo mock, sinh lại client khi đổi contract.
2. Sau khi nền được review và merge, tách nhánh riêng từ cùng commit. Tech 1 dùng prompt 02, Tech 2 dùng prompt 03. Mỗi lần chỉ chạy một milestone. Các port dùng test double cho tới khi ghép thật.
3. Mỗi PR ghi task ID, kết quả test và ảnh hưởng API. Người còn lại chạy prompt 04. Tech 2 điều phối merge openapi.yaml, migration, pyproject.toml và uv.lock. Không để hai nhánh tự tạo hai migration head hoặc hai enum khác nhau.
4. Prompt 05 chỉ dành cho lúc đã được cấp tài liệu và quyền VNPT. Mất mạng vẫn phải chạy được hai kịch bản. Chỉ tuyên bố live cho từng khả năng có bằng chứng.

## Tech 1 • Long

| ID | Mốc | Ưu tiên | Giờ | Phụ thuộc | Đầu ra nghiệm thu |
|---|---|---|---:|---|---|
| T1-01 | AI-1 | P0 | 1.5 | T2-04 | DTO dùng chung, input_version, bằng chứng, lý do thiếu điểm |
| T1-02 | AI-1 | P0 | 2.5 | PRD | Danh mục có hiệu lực, mốc, tuyến và hai đoạn QL80 |
| T1-03 | AI-1 | P0 | 1.5 | TEST_PLAN | CSV gốc và nhãn độc lập 22 phiếu, 15 việc, không PII |
| T1-04 | AI-1 | P0 | 2 | T1-01 | Chuẩn hóa, cờ spam và ngoài phạm vi, giữ bản gốc, T03 |
| T1-05 | AI-1 | P0 | 3 | T1-02 | Bí danh theo ngày, mơ hồ chuyển người, T04/T28 |
| T1-06 | AI-1 | P0 | 2.5 | T1-02 | Tra địa danh, mốc và tài sản, lý do thiếu GPS |
| T1-07 | AI-1 | P0 | 2.5 | T1-04 | Năm loại việc, rule baseline có nhãn rõ, không bịa confidence |
| T1-08 | AI-2 | P0 | 3.5 | T1-05–07 | Top-3 sau lọc, có hành động, T05/T06/T27 |
| T1-09 | AI-3 | P0 | 3 | T1-02 | 20 dòng DEMO kèm ca riêng còn thiếu, T31 |
| T1-10 | AI-3 | P0 | 3 | T1-09 | R01/R02, R07/R08, UNKNOWN, kiểm tài sản và căn cứ, T07/T22 |
| T1-11 | AI-4 | P0 | 2 | T2-04 | Mở rộng bộ mô phỏng trending của nền, T02/T16 |
| T1-12 | AI-4 | P0 | 1.5 | T2-04 | Sentiment thiếu điểm không tính vào chỉ số, T02 |
| T1-13 | AI-4 | P0 | 2 | T1-10–11 | Gợi ý theo từng nguyên nhân, T15–17 |
| T1-14 | AI-4 | P0 | 2 | T1-07 | Cận Clopper–Pearson, kiểm phiên bản, T19/T20 |
| T1-15 | AI-5 | P0 | 2 | T1-02 | Coverage theo phạm vi, T13/T26 |
| T1-16 | AI-5 | P0 | 3 | T1-08–15, T2-06 | Hoàn thiện getAnalysis, getRoutes, getCoverage. Giao ví dụ và nối từng route sớm khi sẵn sàng |
| T1-17 | AI-5 | P0 | 3 | T1-16 | Báo cáo đo được, thiếu dữ liệu và regression test tách biệt |
| T1-18 | LIVE | P0 khi có quyền | 2–4 | T1-11–12, K1–4 | Mapping thật, contract test, smoke test có bằng chứng |
| T1-19 | ML | P1 | 4–8+ | Dữ liệu hợp lệ | So PhoBERT và baseline cùng tập, nêu phần chưa đo |

## Tech 2

| ID | Mốc | Ưu tiên | Giờ | Phụ thuộc | Đầu ra nghiệm thu |
|---|---|---|---:|---|---|
| T2-01 | Nền | P0 | 1.5 | Không | FastAPI, uv.lock, kiểm tra sống và sẵn sàng |
| T2-02 | Nền | P0 | 1.5 | T2-01 | Compose, PostGIS, kết nối DB và cấu hình Alembic |
| T2-03 | Nền | P0 | 1.5 | T2-01 | Settings, request ID, lỗi nhất quán, không lộ secret |
| T2-04 | Nền | P0 | 2 | T2-03 | Clock, ba provider, DI, mô phỏng tối thiểu và contract tests |
| T2-05 | BE-1 | P0 | 4 | T2-02 | Schema đầu tiên, migration DB trắng. Các bảng còn lại theo milestone sử dụng |
| T2-06 | BE-1 | P0 | 3 | T2-05 | Xác thực, quyền nguồn/xã/tuyến/đơn vị, T10/T23 |
| T2-07 | BE-1 | P0 | 2.5 | T2-05–06 | Import từng dòng, chống lặp và xung đột, T01 |
| T2-08 | BE-1 | P0 | 2.5 | T2-07 | Inbox, detail, supplement, verify, exclude, T03/T10 |
| T2-09 | BE-2 | P0 | 3 | T2-08 | Tạo, ghép, tách, archive, khóa đồng thời, T05 |
| T2-10 | BE-2 | P0 | 3 | T2-09 | Giao đúng quyền, kiểm căn cứ lại, biên nhận, T07 |
| T2-11 | BE-2 | P0 | 2 | T2-10 | Hỗ trợ giữ chủ trì, trả sai và bất đồng, T08/T30 |
| T2-12 | BE-3 | P0 | 3 | T2-09 | Worker, lease, fake clock, hạn và nhắc riêng, T09 |
| T2-13 | BE-3 | P0 | 3 | T2-10–12 | Duyệt, chuyển, xác nhận và theo dõi cấp trên, T15–18 |
| T2-14 | BE-1→5 | P0 | 2 | T2-08 | Ghi audit từ lần ghi đầu, hoàn tất truy vết AI tại BE-5, T21 |
| T2-15 | BE-4 | P0 | 2.5 | T2-10 | Nộp, trả sửa, duyệt, gửi riêng và đối soát, T11/T29 |
| T2-16 | BE-4 | P0 | 3 | T2-15 | Vòng mới, thời hạn riêng, khóa cạnh tranh, T12/T24/T25/T33 |
| T2-17 | BE-5 | P0 | 1.5 | T1-03, T2-05 | Ba snapshot cách ly và kiểm chứng T34 |
| T2-18 | BE-5 | P0 | 3 | T2-07–17 | CI và integration test tổng hợp, T10/T23/T32 |
| T2-19 | LIVE | P1 | 3–5 | K5, quyền | Một kênh phụ có fallback, ghi trạng thái K6 |
| T2-20 | BE-5 | P0 | 2 | T2-18 | Chạy tái lập, backup và restore cách ly, T14 |

## Mốc dự kiến theo proposal

| Ngày | Kết quả cần ghép | Khi phụ thuộc chưa sẵn sàng |
|---|---|---|
| 27/12 | Nền + hợp đồng dùng chung + dữ liệu mẫu | Long chuẩn bị fixture, FE làm theo schema |
| 28/12 | Nhập → ghép → giao QL80 | Dùng test double có nhãn cho phần đang thiếu |
| 29/12 | Kiểm K1–K6 nếu được cấp, Xuân Du và quyền | Giữ simulated, ghi BLOCKED cho live |
| 30/12 | Leo thang, phản hồi và M7 | Chạy riêng hai nguyên nhân quá hạn và trending |
| 31/12 | Đóng phạm vi, báo cáo đo và tích hợp | Ưu tiên lỗi P0, dời phần SHOULD nếu cần |
| 01–02/01 | Diễn tập, video và tài liệu | Nêu rõ hạn chế, không nhận PASS khi chưa chạy |

Đây là mốc mục tiêu. Chỉ coi luồng đã tích hợp khi chạy qua API thật của nhóm với DB và quyền phù hợp. Bàn giao từng phần bằng DTO mẫu trước khi phụ thuộc sẵn sàng. Chưa tính ngày công FE.
