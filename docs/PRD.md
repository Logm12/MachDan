# Mạch Dân • Đặc tả MVP vòng 2

Bản 0.2 • 27/12/2026 • IS-NOVA • 2 backend, 1 frontend

Khi hai xã cùng báo một đoạn QL80 bị hỏng, cán bộ cần thấy các phiếu liên quan, biết ai quản lý đoạn đường và theo dõi được hạn của từng người gửi. Nếu chỉ có một việc cần sửa, đơn vị xử lý nhận một sự kiện. Mỗi người vẫn nhận câu trả lời qua kênh của mình.

## Đọc bộ tài liệu như thế nào?

| Cần quyết định | Tài liệu có thẩm quyền trong bộ này |
|---|---|
| Làm gì, ai được làm, khi nào xong | PRD.md, các mã FR và NFR dưới đây |
| Chia việc, viết và review code, dọn cache | [ARCHITECTURE.md](ARCHITECTURE.md) |
| Quan hệ, khóa, lịch sử, seed | [DATABASE.md](DATABASE.md) |
| Tên trường, kiểu, đường dẫn và lỗi trên mạng | [openapi.yaml](openapi.yaml) |
| Cách tạo và kiểm chứng gợi ý | [AI_SPEC.md](AI_SPEC.md) |
| Màn hình, thao tác và trạng thái lỗi | [UI_SPEC.md](UI_SPEC.md) |
| Dữ liệu mẫu, tình huống biên và bằng chứng bàn giao | [TEST_PLAN.md](TEST_PLAN.md) |

Nguồn phạm vi là IS-NOVA_MACHDAN_VNPT-HACKATHON-VN.pdf trang 19, 33–44 và bản EN cùng tên, mục 7–9, nhất là bảng 45–49 và phụ lục B.2 bảng 57 (VN tr. 48–49, EN tr. 53–54). M1–M7 theo bảng 47. Chín tầng 0–8 mô tả quá trình xử lý, không phải chín dịch vụ. Các mã, giao thức, stack, phân công và quy ước chi tiết dưới đây là đề xuất triển khai. Chưa có bằng chứng hệ thống đã chạy hay đã được cấp API.

## Phạm vi và thứ tự bàn giao

1. Dựng một luồng chạy được từ nhập file đến giao việc QL80. Trả lại sai đơn vị và xin hỗ trợ phải có kết quả khác nhau.
2. Hoàn thiện cả bảy mô-đun, gồm cả giờ giả lập, vnSocial qua adapter, nhật ký và bản đồ. File nhập và thao tác thủ công phải tiếp tục chạy nếu dịch vụ bên ngoài hỏng.
3. Khi luồng trên qua kiểm thử, ưu tiên SmartBot hoặc SmartVoice và điểm hài lòng. Nháp sinh tự động, SmartReader và tra cứu mở rộng để sau. Chưa làm eKYC, camera, tích hợp một cửa thật hay nhiều tỉnh.

Hai lĩnh vực gồm môi trường (thu gom rác) và hạ tầng (đường, chiếu sáng, thoát nước). Các tên cơ quan và điều khoản mẫu chỉ dùng trong demo. Khi chưa duyệt dữ liệu thẩm quyền, tắt gửi thật.

## Yêu cầu chức năng và điều kiện chấp nhận

| Mã | Người dùng cần gì | Điều kiện để nghiệm thu | Kiểm thử |
|---|---|---|---|
| FR01 · M1 | Cán bộ nhập file có cả dòng lỗi | Đọc CSV UTF-8, báo kết quả theo dòng. Trùng kênh và mã nguồn không tạo phiếu hay đổi giờ nhận. Cùng khóa khác nội dung phải báo xung đột. | T01 |
| FR02 · M1 | Xem tín hiệu công khai khi xử lý hồ sơ | Có adapter trending và sentiment, tách nguồn dữ liệu, chế độ tích hợp và tình trạng dịch vụ. Khi lỗi vẫn nhận phiếu. Tín hiệu không tự tạo phiếu hay đổi thẩm quyền. | T02 |
| FR03 · M2 | Kiểm tra phiếu nghi rác hoặc ngoài phạm vi | Cán bộ ghi lý do loại. Giữ bản gốc và lịch sử, không tạo việc cho phiếu bị loại. | T03 |
| FR04 · M2 | Xác nhận xã, lĩnh vực và loại việc | Tra tên cũ theo ngày nhận. Nếu chỉ suy ra từ mốc, yêu cầu người xác minh. Lưu câu trả lời bổ sung riêng. Chưa rõ xã hoặc loại việc thì chặn giao. Kiểm tra bí danh và mốc có phiên bản. | T03, T04 |
| FR05 · M3 | Biết phiếu nào cùng sự cố | Trả tối đa ba hồ sơ khác nhau có lý do và hành động phù hợp. Cán bộ chọn ghép, tách nhầm hoặc tạo mới. Cùng tuyến khác đoạn không ghép tự động. Không mất hạn, mã hay kênh của phiếu. | T05, T06 |
| FR06 · M4 | Tìm đúng nơi nhận | 20–30 quy tắc có phiên bản. Tối đa ba nơi nhận kèm căn cứ và tình trạng xác minh. Thiếu căn cứ thì tra lại hoặc chọn đơn vị khác kèm lý do và căn cứ đã duyệt. | T07 |
| FR07 · M4 | Giao, trả lại hoặc nhờ hỗ trợ | Giao nội xã theo quyền. Ngoài xã cần lãnh đạo duyệt. Trả lại phải có lý do. Với hợp đồng thu gom đã dừng, gợi ý xin hỗ trợ và giữ nguyên chủ trì. Không tự duyệt bằng điểm mô hình. | T07, T08 |
| FR08 · M5 | Biết phiếu sắp trễ và hồ sơ cần trình | Nhắc trước hai ngày, hiển thị từng hạn. Quá hạn, vượt thẩm quyền hoặc trending mới đã khớp đều tạo gợi ý trình kèm hồ sơ. Trending còn nâng ưu tiên. Chỉ lãnh đạo duyệt mới chuyển cấp. | T09, T15–18 |
| FR09 · M6 | Tìm việc và xem ai đã quyết định | Hộp việc theo phạm vi, lọc được trạng thái và hạn. Mỗi thay đổi có nhật ký nghiệp vụ. Quyết định dựa trên AI truy được sáu thông tin FR14. Gửi lại cùng lệnh không tạo quyết định thứ hai. | T10 |
| FR10 · M6 | Trả lời và theo dõi từng người | Đơn vị nộp kết quả, cán bộ duyệt rồi gửi riêng. Gửi lỗi chỉ thử lại phiếu đó. Đủ 48 giờ im lặng ghi nhận không phản hồi. | T11 |
| FR11 · M6 | Xử lý sự cố cũ tái diễn | Báo chưa xong chặn đóng ngay. Phiếu tái diễn nhận trong 30 ngày sau đóng cần xác minh trước mở lại. Lỗi mới hoặc quá cửa sổ tạo sự kiện liên quan. | T12 |
| FR12 · M7 | IOC tìm nơi có thể thiếu phản ánh | Hiện dân số, kỳ đo, số thực, kỳ vọng và tỷ lệ. Chỉ gắn cờ khi dưới 20%. Thiếu mẫu số có trạng thái riêng. | T13, T26 |
| FR13 · M2/M4 | Biết khi nào được duyệt một chạm | Kiểm tra α theo tác vụ và phiên bản. Thiếu bằng chứng thì ẩn nút và chặn ở máy chủ. Không bỏ qua quyền. | T19–20 |
| FR14 · M6 | Giải trình từng đề xuất | Truy được đầu vào có phiên bản, mô hình hoặc luật, phiên bản, độ tin cậy hoặc lý do thiếu, người quyết định, thời điểm. | T21 |

## Quyền thao tác

| Vai trò | Phạm vi và thao tác |
|---|---|
| OFFICER | Nhập, xác minh, liên kết, đề xuất, giao nội xã, xin hỗ trợ, trình leo thang, duyệt trả lời, xác minh mở lại trong phạm vi phụ trách. |
| LEADER | Duyệt hoặc từ chối giao ngoài xã và leo thang trong phạm vi được giao. Không duyệt đề xuất của chính mình. |
| UNIT | Xem việc đã giao cho đơn vị mình, trả lại có căn cứ hoặc nộp kết quả. Không sửa địa bàn, hạn, người nhận. |
| IOC | Chỉ xem dữ liệu tổng hợp của phạm vi được cấp. Không xem nội dung gốc. |
| CHANNEL | Tài khoản dịch vụ nhận phản hồi theo đúng kênh và phiếu. Demo dùng bộ giả lập, người dân không cần tài khoản nội bộ. |

Cán bộ tiếp nhận có phạm vi hàng đợi nguồn riêng cho phiếu chưa rõ xã. Với việc liên xã, cấp quyền phối hợp theo sự kiện. Chỉ trả dữ liệu tối thiểu của xã kia. Máy chủ kiểm tra phạm vi cho cả đọc và ghi. UNIT phối hợp hoặc cấp nhận trình chỉ xem hồ sơ tối thiểu theo grant và xác nhận tiếp nhận, không nộp thay chủ trì. Worker dùng danh tính hệ thống riêng, không cấp vai trò đó cho giao diện.

## Sáu trạng thái và quy ước triển khai

| Từ | Điều kiện | Sang |
|---|---|---|
| Chưa có | Tạo hồ sơ tạm khi nhập phiếu mới | NEW |
| NEW | Xác minh xong, chọn tạo riêng | PENDING |
| NEW | Chọn ghép vào việc đủ điều kiện | Phiếu chuyển sang việc đích. Ẩn hồ sơ tạm rỗng, giữ dấu vết. |
| PENDING | Đã đủ quyền giao và đơn vị nhận thành công trong bộ mô phỏng | ASSIGNED |
| ASSIGNED hoặc ESCALATED | Đơn vị trả lại hoặc cấp trên yêu cầu giao lại | PENDING |
| ASSIGNED | Lãnh đạo duyệt leo thang | ESCALATED |
| ASSIGNED hoặc ESCALATED | Đơn vị nộp kết quả | WAITING |
| WAITING | Kết quả chưa phát hành bị trả để bổ sung | ASSIGNED hoặc ESCALATED theo trạng thái trước khi nộp |
| WAITING | Tất cả phiếu đã gửi thành công và đã xác nhận hoặc hết thời gian chờ, không còn khiếu báo chưa xét | CLOSED |
| WAITING hoặc CLOSED | Xác minh lỗi còn tồn tại, với CLOSED phải trong 30 ngày | ASSIGNED nếu chủ trì cũ còn hợp lệ và được phép tiếp tục, nếu không thì PENDING |

Giao bị từ chối giữ PENDING. Từ chối leo thang giữ ASSIGNED. Trạng thái chờ lãnh đạo là thuộc tính đề xuất. Khi WAITING, đồng hồ 48 giờ tính riêng từ lúc từng phản hồi gửi thành công. Nếu người gửi báo còn lỗi, dừng đóng cho đến khi cán bộ xác minh. Hết 48 giờ chỉ đóng hành chính. Điểm hài lòng là dữ liệu tùy chọn, tuyệt đối không suy ra từ im lặng.

Mặc định demo dùng 7 ngày lịch từ lúc nhận phiếu, nhắc trước 48 giờ. Chờ giao 1 ngày làm việc, theo dõi sau leo thang 3 ngày làm việc là mốc nội bộ riêng. Dùng lịch thứ Hai–thứ Sáu, cùng giờ địa phương, bổ sung lịch nghỉ trước thí điểm. Chuyển nơi nhận giữ hạn gốc. Khi mở lại, giữ lịch sử vòng trước và tạo vòng trả lời mới cho phiếu bị ảnh hưởng. Các mốc này cần đối chiếu quy chế địa phương.

## Yêu cầu phi chức năng

| Mã | Đích và cách kiểm tra |
|---|---|
| NFR01 | Từ khi máy chủ nhận bản ghi hợp lệ đến khi tài khoản đúng quyền đọc được trong hộp việc tối đa 300 giây. Báo cả P95, max và số vượt. |
| NFR02 | Mô phỏng 100 xã, khoảng 400 phiếu/ngày, thử riêng 5.000 bản ghi/ngày. Mục tiêu sẵn sàng 99,5% giờ hành chính chỉ có thể kết luận sau kỳ theo dõi. |
| NFR03 | TLS khi triển khai, mã hóa lưu trữ và bản sao lưu, hạ tầng trong nước, nhật ký truy cập. Dữ liệu demo hư cấu. Không đưa nội dung Huế hay thông tin nhận dạng vào repo, prompt, log hoặc cache. |
| NFR04 | Tắt VNPT vẫn nhập, phân loại thủ công và giao được. Ghi lỗi có mã truy vết. Không lặp lệnh khi mạng chập chờn. |
| NFR05 | Khôi phục thử trên DB cách ly, kiểm số phiếu và liên kết. Kiểm thử dọn cache, không xóa dữ liệu nguồn, phiên bản căn cứ hay nhật ký. |

## Điểm cần chốt khi review

- Bảng 41 cho cận trên 11% ở α = 10%. Tắt tự duyệt, kể cả khi màn hình báo tin cậy cao. Xem AI_SPEC.
- Báo cáo dùng cả “phiếu” và “sự kiện” cho độ phủ. Bản này đếm phiếu hợp lệ duy nhất theo xã để đo khả năng tiếp cận, ghi rõ đơn vị trên giao diện.
- Bản mô phỏng chỉ xác nhận giao nhận nội bộ. Nếu kết nối thật cần thêm biên nhận từ đơn vị, kiểm chứng API, văn bản, quyền dữ liệu và lịch làm việc. Không suy từ lịch dự kiến rằng nhóm đã có quyền truy cập.

## Handoff triển khai theo lát cắt

| Lát cắt | API theo thứ tự điển hình | Đầu ra để người tiếp theo dùng |
|---|---|---|
| A · FR01, FR03–04, FR09 | getSession, getCatalog, importTickets, listTickets, getTicket, getAnalysis, addSupplement, verifyTicket hoặc excludeTicket | P01 có xã đã xác minh, version mới và hồ sơ tạm NEW. |
| B · FR05–07 | createIncident, linkTicket, splitTicket, getIncident, getRoutes, proposeAssignment, decideAssignment | S01 có năm phiếu, đơn vị SX và căn cứ. Tách là nhánh sửa sai. |
| C · FR02, FR07–09 | matchTrend, requestSupport, returnIncident, proposeEscalation, decideEscalation, requestReassignment, acknowledgeHandoff, getAudit | Mỗi nhánh chạy trên snapshot riêng, giữ đúng chủ trì và lịch sử. |
| D · FR10–12 | submitResult, returnResult nếu cần sửa, publishResult, retryDelivery, recordFeedback, verifyFault, getCoverage | Kết quả từng phiếu và báo cáo độ phủ theo kỳ. |

Sau verifyTicket, phiếu ở VERIFIED nhưng sự kiện tạm vẫn NEW cho đến khi chọn tạo riêng hoặc ghép. Khi excludeTicket, kết thúc liên kết và ẩn hồ sơ tạm rỗng. Không cho loại trực tiếp phiếu đang thuộc một sự kiện đã giao. Khi đang WAITING và cán bộ xác nhận lỗi cũ đã hết, đánh dấu phản hồi đã xử lý nhưng không ghi nhận người gửi hài lòng. Nếu lỗi vẫn tồn tại, mở vòng mới. Khi CLOSED nhận phiếu mới đúng lỗi cũ trong 30 ngày, xác minh trên sự kiện cũ bằng verifyFault với ticket_id mới đã xác minh, thực hiện liên kết trong cùng giao dịch. Không dùng linkTicket trực tiếp vào CLOSED.

Trước khi nối dữ liệu thật, cần xác nhận với đơn vị thí điểm. Ai được phép xem sự kiện liên xã, ai xác nhận phiên bản danh mục và biên nhận nào chứng minh đơn vị đã nhận việc? Trong demo dùng grants rõ ràng, danh mục DEMO và biên nhận mô phỏng. Nếu chưa có quyết định chính thức, không suy diễn quyền rộng hơn.

## Quyết định áp dụng cho v0.2

| Tình huống | Hành vi và giới hạn |
|---|---|
| Liên xã | Demo cấp trước quyền nhận diện theo đoạn tuyến. Xã tạo sự kiện là đầu mối demo, lãnh đạo xã đó duyệt. Xã phối hợp chỉ thấy mã, đoạn, loại, trạng thái và lý do đã lọc. Đọc phiếu gốc cần quyền riêng. |
| Gợi ý và trình | Hệ thống lập RECOMMENDED, cán bộ kiểm tra nguồn, thời gian, căn cứ, đích và trình thành PROPOSED. Lãnh đạo khác người trình duyệt hoặc từ chối. Một đề xuất mở mỗi sự kiện, bổ sung nguyên nhân khi trùng. Từ chối giữ lịch sử, chỉ trình lại bằng ý định mới. |
| Ngoại lệ | Trả sai thẩm quyền đưa về PENDING. Hai nơi khác nhau từ chối hoặc vượt quyền khi chưa giao thì lập hồ sơ rà soát cho lãnh đạo, giữ PENDING. Chỉ ASSIGNED được chuyển ESCALATED. Thiếu đích hợp lệ thì chặn gửi. |
| Sau duyệt | Cấp trên nhận hồ sơ giám sát, chủ trì vẫn nộp kết quả. LEADER có thể yêu cầu giao lại. Biên nhận DEMO ghi đích, giờ, mã và chế độ. Thất bại bàn giao hiển thị chờ đối soát. |
| Theo dõi | Tạo gợi ý ngay lần quét phát hiện quá hạn, đo tỷ lệ trong một ngày làm việc. Giữ hạn từng phiếu. Mốc giám sát cấp trên bắt đầu khi có biên nhận. Không đẩy hạn gốc khi chuyển cấp. |
| Kết quả | Nộp kết quả vào WAITING. Trước phát hành, cán bộ có thể trả kết quả để bổ sung kèm lý do, trở về ASSIGNED hoặc ESCALATED như trước nộp. Gửi câu hỏi đã xong chưa cùng kết quả. Chờ riêng 48 giờ từ SENT. |
| Mở lại | Lỗi còn tồn tại mở vòng mới, tăng ưu tiên, không phát lại cho phiếu không liên quan. Tái sử dụng chủ trì chỉ khi nhiệm vụ cũ, tài sản, căn cứ, quyền duyệt và biên nhận còn giá trị. Trường hợp khác rà lại từ PENDING. Giữ vòng cũ. |
| M7 | Đếm phiếu hợp lệ duy nhất theo kênh và mã nguồn trong kỳ nhận, kể cả kiến nghị xã trong demo. Ghi rõ cách đếm. So nhóm tương đồng là phân tích bổ sung, không thay ngưỡng <20%. |

### Giả định vận hành cần đối chiếu trước thí điểm

Demo dùng hạn mới cho vòng mở lại bằng 7 ngày lịch từ lúc xác minh đối với phiếu cũ. Phiếu mới giữ hạn riêng từ lúc nhận. Đúng 30 ngày tính theo giờ nhận phiếu mới vẫn hợp lệ. Giữ hạn ban đầu để đo lịch sử. Cửa sổ tính theo thời gian trôi qua. Tất cả mốc, phạm vi đầu mối, nhóm so sánh M7 và cơ chế tiếp nhận là cấu hình hoặc dữ liệu mẫu. Không suy ra quy chế địa phương.

Nguồn đối chiếu bổ sung gồm Bảng 11, 15, 33–34, 39–41, Hình 29 và Bảng 57. Khi kết quả test và tuyên bố về α khác nhau, dùng cận trên chưa làm tròn và ghi rõ tập đo. SmartVoice thuộc SHOULD dù có US07. Bản đồ, hồ sơ và kết quả mô phỏng phải có nhãn.
