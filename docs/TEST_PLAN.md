# Kế hoạch kiểm thử và demo vòng 2

Bản 0.2 • Trạng thái ban đầu của mọi ca sản phẩm là CHƯA CHẠY. Đây là tiêu chí để đội triển khai, không phải biên bản nghiệm thu.

## Dữ liệu tái lập

Dùng DB test trống, Clock giả, vnSocial simulated, quyền OFFICER A, OFFICER B, LEADER A, UNIT SX, UNIT cấp nhận trình, UNIT Xuân Du, UNIT hỗ trợ, UNIT đường bộ thứ hai, IOC và CHANNEL theo từng kênh. Cho A quyền phối hợp trên đoạn QL80 chung với B trong test ghép. Tạo một hồ sơ ngoài phạm vi để thử quyền ở DB riêng. Các mã dưới đây là mã ngoài. Dữ liệu hư cấu do bộ đặc tả đề xuất, không phải bản ghi thực tế hay bộ nhãn huấn luyện.

Dùng nguyên khối CSV sau cho trình nhập. Ô trống là trường không gửi. Mỗi tài sản điểm có tọa độ giả lập riêng trong danh mục, cùng mã cùng điểm. Mốc tách đoạn QL80 là 11000 m, đoạn đầu [10000,11000), đoạn sau [11000,12000). P01–03 và hai kiến nghị P04–05 là năm phiếu của cùng một việc.

~~~csv
channel,source_id,received_at,raw_text,route_code,chainage_m,asset_id
APP,P01,2026-12-20T08:00:00+07:00,Mặt đường gần chợ bị lún,QL80,10120,
APP,P02,2026-12-20T08:10:00+07:00,Đường lún gần chợ xã A,QL80,10121,
CALL,P03,2026-12-20T08:20:00+07:00,Ổ gà ở lối vào chợ xã B,QL80,10122,
COMMUNE_A,P04,2026-12-20T09:00:00+07:00,Xã A kiến nghị sửa mặt đường,QL80,10120,
COMMUNE_B,P05,2026-12-20T10:00:00+07:00,Xã B báo lún cùng đoạn gần chợ,QL80,10125,
APP,P06,2026-12-20T11:00:00+07:00,Xuân Du ngừng thu gom rác do hết hợp đồng,,,XD1
CALL,P07,2026-12-20T12:00:00+07:00,Xuân Du rác tồn ở điểm XD1,,,XD1
APP,P08,2026-12-20T13:00:00+07:00,Cột C17 xã C mất điện,,,C17
CALL,P09,2026-12-20T14:00:00+07:00,Đèn C17 xã C tắt,,,C17
APP,P10,2026-12-20T15:00:00+07:00,Cống A1 xã A bị tắc,,,A1
APP,P11,2026-12-20T16:00:00+07:00,Ngập quanh cống A1 xã A,,,A1
APP,P12,2026-12-20T17:00:00+07:00,Mặt đường đoạn sau bị lún xã B,QL80,11000,
APP,P13,2026-12-20T17:10:00+07:00,Đèn C19 xã C không sáng,,,C19
APP,P14,2026-12-20T17:20:00+07:00,Xe rác tuyến B chạy sai giờ,,,RB
APP,P15,2026-12-20T17:30:00+07:00,Xe rác tuyến C chạy sai giờ,,,RC
APP,P16,2026-12-20T17:40:00+07:00,Cống B1 xã B tắc,,,B1
APP,P17,2026-12-20T17:50:00+07:00,Đường xã A bong mặt,DA,500,
APP,P18,2026-12-20T18:00:00+07:00,Đường thôn B sạt lề,DB,820,
APP,P19,2026-12-20T18:10:00+07:00,Phố C hỏng vỉa hè,PC,90,
APP,P20,2026-12-20T18:20:00+07:00,Phố D sụt mặt đường,PD,100,
APP,P21,2026-12-20T18:30:00+07:00,Đèn đường tỉnh D bị hỏng,,,D1
APP,P22,2026-12-20T18:40:00+07:00,Đèn đường xã E không sáng,,,E1
~~~

Nhãn đối chiếu sau khi người dùng xác minh và ghép. P01 bổ sung xã A. Xuân Du là xã mẫu riêng. Tất cả tuyến ngoài QL80 trong file có một đoạn [0,1000). Seed theo thứ tự dưới đây, mỗi nhóm lấy phiếu đầu tạo việc rồi mới liên kết phiếu sau.

| Sự kiện | Phiếu | Loại | Quy tắc thử |
|---|---|---|---|
| S01 | P01 P02 P03 P04 P05 | ROAD | R01 |
| S02 | P06 P07 | WASTE_STOP | R07 |
| S03 | P08 P09 | LIGHT | R13 |
| S04 | P10 P11 | DRAIN | R11 |
| S05 | P12 | ROAD | R02 |
| S06 | P13 | LIGHT | R14 |
| S07 | P14 | WASTE_TIME | R09 |
| S08 | P15 | WASTE_TIME | R10 |
| S09 | P16 | DRAIN | R12 |
| S10 | P17 | ROAD | R03 |
| S11 | P18 | ROAD | R04 |
| S12 | P19 | ROAD | R05 |
| S13 | P20 | ROAD | R06 |
| S14 | P21 | LIGHT | R15 |
| S15 | P22 | LIGHT | R16 |

## Ca kiểm thử bắt buộc

Mỗi ca khởi tạo lại từ fixture riêng, không phụ thuộc thứ tự. Kiểm cả response, dữ liệu ghi và giao diện nếu có. Khi nêu tên hàm API, dùng operationId trong openapi.yaml.

| ID · người chạy | Thao tác | Kết quả phải quan sát được |
|---|---|---|
| T01 · BE2, FE · FR01 | Nhập file hai lần. Đổi nội dung P01 cùng khóa rồi thử kênh khác. Thêm một dòng lỗi ngày. | Lần đầu 22 mới, lần hai 22 trùng, giờ nhận giữ nguyên. Dòng đổi báo CONFLICT. Kênh khác tạo phiếu riêng. Dòng lỗi báo đúng số dòng. |
| T02 · BE1 · FR02 | Mock trả trending, timeout và sentiment thiếu điểm. Thử lại sau 14 rồi 15 phút. | Có nhãn simulated. Phút 14 chưa gọi lại, phút 15 chạy lại. Không đẩy ưu tiên bằng bản cũ, không tính nhãn thiếu. Vẫn nhập được. |
| T03 · BE1, FE · FR03–04 | Dùng thêm phiếu nghi quảng cáo và P01 thiếu xã. Thử loại không lý do, xác minh khi chưa rõ xã, sau đó bổ sung. | Chặn thao tác thiếu trường. Loại hợp lệ có audit. Bổ sung tách riêng, giữ nguyên lời báo. |
| T04 · BE1 · FR04 | Tên cũ ánh xạ hai xã, GPS xung đột, đổi ngày qua mốc hiệu lực. Cho AI trả kết quả cũ sau sửa tay. | Đúng phiên bản ngày nhận. Nếu mơ hồ luôn yêu cầu xác minh. Kết quả muộn không ghi đè. |
| T05 · BE1, FE · FR05 | Xử lý đủ 22 phiếu, đối chiếu bảng. Thử tách P02 rồi ghép lại. | 15 việc không archive, 22 liên kết hiện hành, S01 có 5 phiếu. Tách tăng lên 16 rồi về 15, hạn P02 giữ nguyên. |
| T06 · BE1 · FR05 | Test hàm với 299,9 m và 300 m, ngập 24 giờ và 24 giờ + 1 giây, mốc 10999/11000, 4 ứng viên cùng điểm. | Nhận 299,9 và đúng 24 giờ. Loại 300 và vượt 24 giờ. Không ghép khác đoạn. Trả ba mã ổn định. |
| T07 · BE1, BE2 · FR06–07 | Chạy từng dòng R01–R20. S01 trình SX, thử tự duyệt, đổi phiên bản trước duyệt. Thử chọn ngoài danh sách. | Có căn cứ đúng. Không duyệt thay người. Bản cũ 409. Chọn khác đòi căn cứ hợp lệ và lý do. Thiếu dữ liệu thì dừng. |
| T08 · BE2 · FR07 | S02 xin hỗ trợ. S01 trả lại hai lần qua hai đơn vị sau giao lại. | S02 giữ chủ trì. S01 về PENDING, giữ hai lý do và hạn, chờ lãnh đạo xem. |
| T09 · BE2, FE · FR08 | Clock 25/12 lúc 08:00 rồi 27/12 lúc 08:05 giờ Việt Nam. Xác nhận trending, trình, thử từ chối rồi trình lại và duyệt. | Nhắc P01 một lần. Lúc 08:05 chỉ P01 trong S01 quá hạn. Trending đổi ưu tiên. Chỉ duyệt mới chuyển ESCALATED. Dùng T15 để cô lập trending. |
| T10 · BE2 · FR09 | Đọc chéo xã, dùng IOC đọc phiếu, hai người ghi cùng version, retry cùng khóa và đổi payload. | Chặn đọc trái quyền. Một ghi thành công, một 409. Retry hợp lệ không nhân audit. Khóa cũ khác payload bị từ chối. Đủ sáu trường. |
| T11 · BE2, FE · FR10 | Nộp kết quả S01, duyệt, giả lập P03 gửi lỗi. Các phiếu khác xác nhận. Gửi lại P03 và tiến 48 giờ. | Chưa đóng khi P03 lỗi. Chỉ gửi lại P03. Hết 48 giờ từ lúc gửi thành công mới đóng, P03 không có điểm. |
| T12 · BE2 · FR11 | Báo lỗi khi đang chờ, sau đóng đúng 30 ngày và 30 ngày + 1 giây. Thử lỗi khác. | Chặn đóng khi đang xác minh. Đúng lỗi và trong hạn mở lại theo điều kiện tái sử dụng chủ trì của PRD. Quá hạn hoặc lỗi khác tạo việc liên quan. Giữ lịch sử cũ. |
| T13 · BE1, FE · FR12 | Chạy bộ độ phủ bên dưới, đổi quyền, thử kỳ rỗng. | Khớp tỷ lệ, đúng 20% không gắn cờ. Không rò dữ liệu giữa phạm vi. |
| T14 · cả nhóm · NFR01–05 | Tắt mạng ngoài, dọn cache, thử tải, khôi phục bản sao cách ly, đăng xuất rồi đăng nhập vai trò khác. | Không mất phiếu, không lộ cache, số liên kết không đổi. Ghi riêng độ trễ, tỷ lệ lỗi, thời gian phục hồi và phần chưa đo. |

### Bộ M7 độc lập

Dùng cùng kỳ [start,end), loại trùng đồng bộ, loại phiếu EXCLUDED, chưa xác minh xã hoặc xã thiếu dân số khỏi cả tử và tập tính kỳ vọng. Báo số phiếu loại. Với các xã có dân số dương, E_i = tổng phiếu hợp lệ × dân số xã i / tổng dân số. Tỷ lệ = số phiếu xã i / E_i. Nếu E_i bằng 0 hoặc thiếu dân số thì NO_DATA. So tỷ lệ trước làm tròn.

Năm xã cùng 1.000 dân có số phiếu 0, 1, 5, 8, 11. Tổng 25, kỳ vọng mỗi xã 5. Tỷ lệ 0%, 20%, 100%, 160%, 220%. Chỉ xã đầu CHECK. Thêm xã thiếu dân số có 2 phiếu thì excluded_count tăng 2, năm kết quả trước không đổi. Đây là bộ thử biên riêng, không cộng vào 22 phiếu.

### Đo hiệu năng và phục hồi

Tạo hai đợt dữ liệu tổng hợp trên 100 xã, 400 rồi 5.000 bản ghi. Ghi cấu hình máy, số worker, thời gian phát tải, mức đồng thời và tỷ lệ lặp. Nếu nén vào 10 phút, ghi rõ là thử tải nén. Poll hộp việc đúng quyền mỗi giây. Tính từ ingested_at, không dùng ngày gửi trong CSV. Phiếu chưa xuất hiện sau 300 giây phải tính lỗi. Báo p50, p95, max, số mất, số trùng. Mục tiêu 99,5% cần theo dõi trong giờ hành chính qua kỳ có lịch rõ ràng. Không kết luận từ một video.

Sao lưu DB seed resolved. Khôi phục sang DB rỗng khác. Đối chiếu 22 phiếu, 15 việc, 22 liên kết hiện hành và căn cứ của lần giao mẫu. Kiểm tra job đã gửi không phát lại. Không tái dùng secret thật.

## Demo 180 giây

- 0–40 giây. Nhập P01–P05, bổ sung vị trí, cho thấy hai xã cùng một đoạn và P12 khác đoạn.
- 40–85 giây. Ghép S01, đối chiếu R01, trình duyệt SX. Mở S02 đã seed, tra R07 và xác nhận đề xuất hỗ trợ vẫn giữ chủ trì.
- 85–125 giây. Tiến giờ, so hai hạn, mở đề xuất gửi VP UBND tỉnh, xác nhận trending mô phỏng rồi duyệt leo thang. Cho thấy ai duyệt trong nhật ký.
- 125–160 giây. Đơn vị trả kết quả, cán bộ duyệt, xem biên nhận riêng. Dùng đồng hồ demo minh họa 48 giờ.
- 160–180 giây. Mở bộ M7 đã ghi nhãn dữ liệu riêng, giải thích ranh giới 20%.

## Điều kiện bàn giao

Mỗi ca ghi commit, môi trường, mode, fixture, người chạy, thời gian, kỳ vọng, thực tế, PASS/FAIL/BLOCKED/NOT RUN và đường dẫn bằng chứng đã ẩn dữ liệu. Chặn demo nếu mất phiếu, sai quyền, giao tự động, sai hạn hoặc gắn nhãn mô phỏng thành thật. T01–T34 phải có trạng thái riêng. Ghi phần theo dõi dài hạn và K1–K6 chưa chạy là chưa kiểm chứng. Không dùng kết quả mock để xác nhận API thật.

## Dữ liệu bổ sung và cách dựng demo

- raw dùng DB test trắng, nhập CSV trong tài liệu. resolved dùng đủ 22 phiếu, 15 sự kiện, 22 liên kết hiện hành và một lần giao mẫu có biên nhận. rehearsal chỉ seed P06, P07 đã ghép S02 và giao cho xã mẫu, P12 thuộc S05. Dành mã S01 cho việc tạo từ P01. File nhập trên sân khấu chỉ chứa P01–P05. Sau ghép có 8 phiếu, 3 sự kiện, tách biệt bộ đo M7. Không reset DB đang sử dụng.
- Danh mục demo quy ước XD1 thuộc Xuân Du, C17/C19 thuộc C, A1 thuộc A, B1 thuộc B, RB/RC thuộc B/C, D1/E1 thuộc D/E. Gán tọa độ giả cố định trong fixture thử điểm. Mỗi mã quy tắc DEMO-Rxx có điều khoản mẫu và ngày hiệu lực bao trùm 20/12/2026. QL80 R01 có đích SX và cấp theo dõi VP UBND tỉnh. R07 có chủ trì UBND xã và nơi hỗ trợ mẫu. Không phát hành văn bản thật.
- T07/T31 thêm ca độc lập cho R08 (WASTE_STOP, xã A, ACTIVE), R17 và R18 (DRAIN, K1 tại 499 và 500 m, hai đoạn [0,500), [500,1000)), R19 và R20 (ROAD, cầu X đã bàn giao và Y chưa bàn giao). Không cộng vào 22 phiếu. T08 cần snapshot ngoại lệ có căn cứ DEMO hợp lệ cho đơn vị thứ hai sau khi trả lần đầu.
- Quyền fixture gồm hàng đợi nhập của bốn kênh và cán bộ được cấp từng phạm vi A–E, Xuân Du. Giới hạn riêng quyền đọc chéo trong T10 và T23. T09 chạy từ S01 đã giao SX. Đồng hồ giả chỉ dùng trong test/demo.

## Ca hồi quy bổ sung • toàn bộ NOT RUN

| ID · Chủ trì | Thao tác | Kỳ vọng |
|---|---|---|
| T15 · T1 | ASSIGNED còn 72h, khớp trending mới | Tăng ưu tiên, có gợi ý trình, chưa chuyển cấp |
| T16 · T1 | Lặp tín hiệu, thử stale và số đếm 2/3 trong 24h khi có quyền | Không nhân hồ sơ, stale không kích hoạt, ngưỡng mẫu 3 chỉ dùng khi có số đếm hợp lệ |
| T17 · T2 | Tắt vnSocial rồi vượt hạn | Vẫn có đề xuất và căn cứ trong một ngày làm việc |
| T18 · T2 | Trình, duyệt, xác nhận nhận hồ sơ | Đúng đích, giữ SX và hạn gốc, hạn giám sát từ giờ nhận |
| T19 · T1 | α=10%, 12/200, 13/200, 34/407, n=0 và k=n>0 | Cận lần lượt khoảng 9,54%, 10,14%, 10,97%, thiếu dữ liệu, 100%. Chỉ ca đầu đủ điều kiện thống kê |
| T20 · T1 | Đổi model hoặc điểm dưới ngưỡng | UI ẩn và server chặn một chạm, không bỏ quyền |
| T21 · T2 | Duyệt khác gợi ý, đổi catalog và model | Truy được sáu thông tin, bản cũ và lý do |
| T22 · T1 | So R07 với R08 và UNKNOWN | Đúng chủ trì, gợi ý hỗ trợ cho R07, UNKNOWN yêu cầu rà |
| T23 · T2 | Thử grant đoạn chung, thu hồi, IOC và UNIT phụ | Chỉ xem phần được cấp, không đọc chéo hoặc nộp thay |
| T24 · T2 | Mở lại khi chủ trì còn hợp lệ rồi thử căn cứ hết hạn | ASSIGNED nếu đủ điều kiện, còn lại PENDING |
| T25 · T2 | Mở lại với một phiếu cũ bị ảnh hưởng | Vòng mới có hạn riêng, giữ lịch sử, không gửi lại phiếu khác |
| T26 · T1 | Hai xã bằng dân số, 100 phiếu/1 việc và 10 phiếu/10 việc | E=55, chỉ xã thứ hai CHECK. Thử thêm xã 0 với nhóm tương đồng trung vị 5 và kiểm peer_warning |
| T27 · T1 | Hai APP một CALL cùng điểm rác, đúng 7 ngày rồi vượt 1 giây | Đúng biên có gợi ý, ngoài biên loại, không tự ghép |
| T28 · T1 | Fixture Yên Phong đổi xã thành phường ngày 20/09/2026 theo US02 | Ngày trước dùng tên cũ, đúng ngày và 15/10 dùng tên mới. Không suy ra hiệu lực pháp lý thực |
| T29 · T2 | Timeout chưa biết đã gửi, đối soát lại | UNKNOWN chặn retry, xác nhận SENT không gửi lần hai |
| T30 · T2 | Hai đơn vị khác nhau từ chối | PENDING, có hồ sơ ngoại lệ và cả hai lý do |
| T31 · T1 | 15 ca chính và 5 ca độc lập | Đủ R01–20, không gợi ý đích thiếu căn cứ |
| T32 · T2 | Dùng chuỗi nhận dạng hư cấu, chặn outbound bằng spy | Không lọt dữ liệu thô vào provider, log, cache |
| T33 · T2 | Phản hồi chưa xong đồng thời với job đóng | Không mất phản hồi, chặn đóng khi đang xác minh, không thay vòng khác |
| T34 · Cả hai | Dựng rehearsal hai lần trong DB riêng, thử mất mạng ngoài | Mỗi lần 5 phiếu mới, S01 có 5, S02 giữ chủ trì, P12 tách, demo M7 có nhãn riêng |

## Đối chiếu B.2 và bàn giao

US01 → T02/T27, US02 → T04/T28, US03 → T05–08/T22/T31, US04 → T09/T17–18, US05 → T15–16, US06 → T11–12/T33, US07 → K5 (SHOULD, thử tạo phiếu từ cuộc gọi khi có), US08 → T21, US09 → T19–20, US10 → T13/T26. Bổ sung kiểm tra trả kết quả cần sửa trước phát hành vào T11. Kiểm thử provider gồm thiếu cấu hình live, lỗi quyền, 429, 5xx, rỗng hợp lệ và payload sai. Không dùng simulated để xác nhận K1–K6.
