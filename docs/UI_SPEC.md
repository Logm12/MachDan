# Đặc tả giao diện tác nghiệp

Bản 0.2 • FE • Bốn màn hình, dùng cùng dữ liệu và quyền trên API. Bắt đầu bằng getSession và getCatalog. Tên thao tác dưới đây là operationId trong openapi.yaml. Đây là thiết kế để dựng giao diện, chưa phải ảnh chụp phần mềm.

## 01 · Hộp việc /inbox

Cán bộ mở trang để biết phiếu nào cần xử lý trước. Đầu trang đặt tên địa bàn, vai trò và trạng thái vnSocial. Thanh thao tác gồm Nhập CSV, tìm mã phiếu, xã, trạng thái và Quá hạn. Giữ bộ lọc trên URL, không lưu nội dung phản ánh vào URL.

| Vị trí | Nội dung và hành vi |
|---|---|
| Nhập CSV | Đọc UTF-8, hàng đầu là tên trường Input. Tọa độ dùng hai cột lat, lon rồi ghép thành point. Chặn thiếu một nửa tọa độ. Phân tích bằng thư viện CSV hỗ trợ dấu phẩy trong dấu ngoặc kép. |
| Xem trước | Hiện số dòng và lỗi theo số dòng gốc. Chỉ gửi dòng hợp lệ qua importTickets, lô tối đa 100. Ghép index từ 0 của từng lô về dòng gốc. Tách mới, trùng, xung đột và lỗi. |
| Danh sách | listTickets trả mã, kênh, xã, loại, giờ nhận, hạn, ưu tiên và mã việc. Xếp tín hiệu đã xác nhận lên trước, tiếp đến hạn gần nhất, rồi id. Không ẩn việc quá hạn. Bấm vào phiếu mở chi tiết. |
| Phân trang | Dùng next_cursor. Khi đổi bộ lọc bỏ cursor cũ. Khi quay lại giữ vị trí nếu phiếu vẫn thuộc danh sách. |

Ví dụ thông báo khi cùng mã khác nội dung “P01 đã có trên kênh APP. Bản nhập có nội dung khác. Mở phiếu để đối chiếu.” Không tự ghi đè. Nếu API gián đoạn khi nhập, thử lại cùng khóa và cùng lô.

## 02 · Chi tiết /tickets/:id

Bên trái là lời báo gốc, kênh và thời gian. Bên phải là ô xác minh, phía dưới là các phiếu cùng việc và dòng thời gian. Trên màn hình hẹp xếp theo thứ tự đó. Nội dung gốc chỉ đọc.

| Người dùng muốn | Dữ liệu và thao tác | Khi chưa đủ điều kiện |
|---|---|---|
| Xác minh | getTicket và getAnalysis. Hiển thị địa danh được tìm thấy, lý do, địa bàn, loại việc. addSupplement ghi riêng câu trả lời. verifyTicket xác nhận lựa chọn. | Gợi ý cũ thì tải lại. Cho nhập tay khi AI lỗi. Phiếu loại qua excludeTicket cần lý do. |
| Ghép | Tối đa ba thẻ kèm mã, lý do và điểm nếu có. linkTicket gửi cả hai version. createIncident cho việc mới. splitTicket yêu cầu lý do. | Không có gợi ý thì hiển thị nút tạo mới. Sau ghép mở mã đích trả về, tải lại hạn riêng. |
| Theo dõi | getIncident và getAudit. Xem người thực hiện, thời gian, thay đổi, lý do. matchTrend dùng signal_id của tín hiệu còn mới. Hiện gợi ý trình khi tín hiệu khớp dù chưa quá hạn. | Hiện “Chưa cập nhật tín hiệu công khai” nếu stale. Không dùng màu làm dấu hiệu duy nhất. |
| Trả lời | UNIT dùng submitResult với nội dung và ID chứng cứ mẫu. OFFICER đọc lại rồi publishResult. Mỗi phiếu có tình trạng gửi, mốc chờ và phản hồi. | retryDelivery chỉ ở lần gửi FAILED đã đối soát. Không gửi lại hàng loạt. |
| Xác minh lỗi | Báo còn lỗi mở hộp thoại verifyFault, chọn còn lỗi hoặc đã khắc phục và ghi lý do. | Lỗi mới dùng phiếu mới, createIncident gắn related_id. Không tính không phản hồi thành đã hài lòng. |

Phản hồi recordFeedback thuộc CHANNEL và được mô phỏng bên ngoài màn cán bộ. Không đưa nút tự chấm thay người dân vào giao diện.

## 03 · Giao việc /incidents/:id/routing

Hiện loại việc, tuyến và đoạn, xã, chủ trì hiện tại, các hạn, sau đó mới đến getRoutes. Mỗi lựa chọn hiện đơn vị, văn bản, điều khoản, ngày hiệu lực, trạng thái DEMO hoặc VERIFIED. Không chọn sẵn dòng đầu. Khi không có căn cứ, hiện “Chưa xác định được đơn vị phụ trách đoạn này”.

- OFFICER chọn một đơn vị hoặc tìm đơn vị khác có căn cứ trong getCatalog. proposeAssignment phải có lý do. Hiển thị “Giao nội xã” hoặc “Trình lãnh đạo” theo phạm vi và quyền mà máy chủ xác minh. Chưa duyệt thì không hiển thị “Đã giao”.
- LEADER xem người đề xuất qua getAudit, đối chiếu căn cứ và quyết định bằng decideAssignment. Không cho duyệt đề xuất của chính mình. UNIT dùng returnIncident kèm lý do. Nếu hai đơn vị khác nhau trả lại, hiện cả hai lý do cho lãnh đạo rà soát.
- requestSupport ghi nơi hỗ trợ, giữ chủ trì. proposeEscalation hiển thị lý do và cấp trên. decideEscalation duyệt hoặc từ chối. requestReassignment đưa việc đã leo thang về chờ giao. Tải lại sau mỗi quyết định.

## 04 · Độ phủ /coverage

IOC chọn kỳ và xem getCoverage. Bản đồ dùng tâm xã và bảng tương đương cho bàn phím. Tooltip hiện xã, dân số, số phiếu hợp lệ, kỳ vọng, tỷ lệ và thời gian. CHECK hiển thị “Cần kiểm tra kênh tiếp nhận”, OK là “Chưa có cảnh báo”, NO_DATA là “Chưa đủ dữ liệu”. Hiện riêng số phiếu bị loại khỏi phép tính. Ghi rõ đơn vị phiếu, baseline_scope và cảnh báo nhóm tương đồng khi có. Không xếp hạng xã. Không đặt ghim địa chỉ người gửi. Khi thiếu tọa độ, vẫn có hàng trong bảng.

## Hành vi chung và điều kiện review

| Tình huống | Hiển thị |
|---|---|
| Đang tải, kết quả rỗng | Có trạng thái chờ, phân biệt “Không có phiếu phù hợp” và lỗi mạng. |
| 401, 403, 404 | Hết phiên thì xóa dữ liệu riêng và đăng nhập lại. Thiếu quyền ẩn chi tiết. Không tiết lộ sự tồn tại của hồ sơ ngoài phạm vi. |
| 409 | Giữ bản nháp trong bộ nhớ để đối chiếu, tải bản mới, buộc người dùng xem lại trước khi gửi bằng khóa mới. |
| 422, 503 | Gắn lỗi vào trường khi biết. Hiện request_id để tra cứu. Lỗi mạng chưa rõ kết quả thì retry cùng khóa. |

Giữ một khóa cho mỗi ý định, khóa nút khi đang gửi. allowed_actions điều khiển thao tác trên sự kiện. Quyền máy chủ là quyết định cuối. Hiển thị giờ Việt Nam, ngày/tháng/năm. Hỗ trợ Tab, Enter, Esc, focus sau đóng hộp thoại, label cho input và thông báo đọc được bằng trình đọc màn hình. Kiểm tra ở 1366×768 và 390×844. Không render HTML do người dùng cung cấp. Tách nhãn mô phỏng khỏi nhãn trạng thái xử lý.

FE dùng mock theo schema và ví dụ OpenAPI, chạy lại T01, T05, T07, T09–T14 với API thật của nhóm trước bàn giao. Kiểm tra cả trường optional bị thiếu và danh sách rỗng.

## Dữ liệu và quyền hiển thị v0.2

| Màn hình | Cách hiển thị và hành động |
|---|---|
| Hộp việc | Ticket.status là trạng thái phiếu. incident_state là trạng thái sự kiện, dùng cùng bộ lọc state. Hiện hạn đang tính và cho đối chiếu hạn gốc. Dùng ngay Page.items, không gọi getIncident từng dòng. Tách nhãn nguồn, chế độ và tình trạng từ Session.social. |
| Xác minh | Đọc scope_flag, evidence, input_version. Hiện lý do nếu không có điểm. Chỉ hiện duyệt một chạm khi gate.eligible, đủ quyền và đúng phiên bản. verifyTicket vẫn phải là thao tác của cán bộ. Không hiển thị confidence định tuyến chưa hiệu chỉnh. |
| Ghép | Candidate.action điều khiển LINK, VERIFY_RECURRENCE và CREATE_RELATED. Với CLOSED dùng verifyFault trên hồ sơ cũ, với lỗi khác dùng createIncident có related_id. Không mở raw_text của xã khác từ thẻ ứng viên. |
| Giao | Hiện điều kiện áp dụng, căn cứ và recommended_action. Nếu REQUEST_SUPPORT, giao cho chủ trì trước, sau đó đề nghị hỗ trợ đúng đích. Không thay chủ trì khi gửi. Hiện trạng thái biên nhận mô phỏng hoặc cần đối soát. |
| Trình | Đọc Incident.escalation. Hiện nguyên nhân, nguồn, timeline đã lọc, căn cứ, cấp nhận, hạn theo dõi và trạng thái. OFFICER trình, LEADER khác người trình mới duyệt. UNIT đích dùng acknowledgeHandoff nếu cần xác nhận thủ công. Không đánh dấu đã nhận khi thiếu biên nhận. |
| Kết quả | OFFICER có thể returnResult khi chưa duyệt. Hiện round_no, từng Delivery và thời gian chờ. UNKNOWN cần đối soát, không có nút gửi lại. UNRESOLVED chặn đóng. REVIEWED_RESOLVED có lý do và không tính hài lòng. |
| Lịch sử | Event.trace có input_ref, model, model_version, confidence hoặc lý do thiếu. Ghép với actor_ref và occurred_at của quyết định. Hiện đúng phiên bản dù đã đổi mô hình. |

Mọi đề xuất dùng suggestion_id đi kèm lệnh nếu đã tham khảo gợi ý. Khi chọn khác phải nêu lý do. Sau thay đổi, tải lại allowed_actions và version. Không cấp thêm quyền cho IOC. Với màn hình mô phỏng, duy trì nhãn “Dữ liệu hư cấu” và “Tích hợp mô phỏng” riêng.
