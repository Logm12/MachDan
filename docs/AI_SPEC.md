# Gợi ý xử lý và kiểm chứng AI

Bản 0.2 • BE1 • FR02–FR08, FR12–14 • Nguồn đối chiếu mục 7.2–7.6 và bảng 44. Mọi ngưỡng thời gian thử nghiệm dưới đây là cấu hình demo nếu chưa có quy chế đã duyệt.

## Hợp đồng của bộ phân tích

Đầu vào là ảnh chụp một phiên bản phiếu, nội dung bổ sung được phép dùng, danh mục theo thời điểm và Clock. Đầu ra công khai theo Analysis và Routes trong openapi.yaml. Lưu input_version, phiên bản mô hình, phiên bản danh mục và lý do. Khi chưa chạy xong, trả review=true, candidates=[], suggested_communes=[], model_version=none và lý do. Không gán nhãn giả hoặc điểm 0 thay cho dữ liệu thiếu.

| Công đoạn | Làm trước | Khi thiếu thông tin |
|---|---|---|
| Phạm vi | Chuẩn hóa Unicode NFC, khoảng trắng, giữ dấu và nguyên văn nguồn. Dùng luật phát hiện quảng cáo, nội dung cần chuyển quy trình khác. | Đưa cán bộ xem. Chỉ excludeTicket mới loại. |
| Địa bàn | Tên hiện hành, bí danh cũ và ngữ cảnh huyện, đối chiếu GPS với ranh giới có hiệu lực lúc nhận. Tiếp theo tra đường, kiệt, thôn, chợ. | Nếu nhiều xã, GPS mâu thuẫn hoặc chỉ có mốc, hiển thị lý do và hỏi thêm. SmartBot là tùy chọn. Không tự chọn xã đông phiếu nhất. |
| Loại việc | WASTE_STOP và WASTE_TIME thuộc môi trường. ROAD, LIGHT, DRAIN thuộc hạ tầng. Dùng luật demo có nhãn rõ khi chưa có mô hình. Khi đủ dữ liệu hợp lệ, thử TF-IDF + logistic regression, sau đó PhoBERT trên cùng tập chia. | Thiếu độ tin cậy để trống confidence. Cán bộ phải xác nhận. Không gọi luật từ khóa là mô hình đã huấn luyện. |
| Hồ sơ liên quan | Chỉ truy vấn trong phạm vi được phép. Lọc cứng trước, xếp hạng sau. | Không có ứng viên thì cho tạo mới. Không thêm hồ sơ chỉ để đủ ba. |
| Đơn vị | Dùng issue, tài sản, địa bàn, thời điểm giao và quy tắc còn hiệu lực. | Nếu hai quy tắc cùng ưu tiên mâu thuẫn, trả review=true và không cho duyệt cho đến khi chọn được căn cứ hợp lệ. |

Ví dụ P01 ghi “QL80 gần chợ”. Nếu còn hai chợ cùng tên, hỏi “Anh/chị đang ở gần chợ nào, đi về hướng nào trên QL80?”. Lưu câu trả lời qua addSupplement. Chạy lại phân tích ở version mới. Nếu đã xác minh bằng tay, không ghi đè lựa chọn đó.

## Tìm hồ sơ, tách khỏi chống trùng đồng bộ

Trùng channel và source_id là gửi lại cùng phiếu. Hai mã khác nhau có thể mô tả cùng một sự cố. Chỉ trường hợp sau mới đi qua bước tìm hồ sơ.

1. Bỏ chính hồ sơ tạm, việc đã archive, khác loại, khác phạm vi quyền. Tìm trong PENDING, ASSIGNED, ESCALATED. Với WAITING hoặc CLOSED chỉ báo khả năng tái diễn cho cán bộ xác minh, không ghép thẳng.
2. Với điểm, dùng ST_Distance trên geography theo mét và so sánh nghiêm ngặt < 300. Với đèn đã biết số cột, yêu cầu cùng mã tài sản. Với tuyến, cùng route_code và cùng đoạn [start_m,end_m) của danh mục, kể cả khác xã. Thiếu đoạn thì yêu cầu xác minh, không dùng tương đồng văn bản để vượt điều kiện.
3. Cấu hình thử từ thiết kế ban đầu cho ngập 24 giờ, rác 7 ngày, đèn 30 ngày. So trị tuyệt đối giữa giờ nhận và mốc phiếu đầu tiên của việc, lấy cả biên thời gian. Hư hỏng tuyến xét khi còn mở. Không nối dài cửa sổ theo từng phiếu mới.
4. Xếp theo cosine TF-IDF trên nội dung đã chuẩn hóa, mỗi sự kiện lấy điểm cao nhất trong các phiếu đủ điều kiện. Đồng điểm thì ưu tiên chênh lệch thời gian nhỏ hơn rồi mã sự kiện tăng dần. Không đủ từ vựng thì bỏ điểm, giải thích theo tài sản và thời gian. Trả tối đa ba sự kiện khác nhau. Nhúng câu chỉ được so sánh với cùng danh sách lọc.
5. linkTicket kiểm lại quyền, điều kiện và phiên bản. Chỉ ghép khi cán bộ chọn. splitTicket tạo hồ sơ riêng có lý do. Không dùng danh sách gợi ý làm danh sách quyền.

## Ma trận giao việc

Xác định loại đơn vị trước, sau đó tìm đơn vị cụ thể đang quản lý tài sản. Ưu tiên tài sản cụ thể, đoạn tuyến, rồi quy tắc địa bàn khi được phép. Chỉ xếp hạng trong các quy tắc đủ điều kiện. Quy tắc hết hiệu lực, chưa duyệt hoặc phạm vi chưa rõ không được dùng để giao. Thiếu gợi ý có thể tra “Đơn vị khác” trong catalog, vẫn phải chọn quy tắc hợp lệ và giải thích. Kiểm lại ngay lúc duyệt. LLM không viết căn cứ.

Kế hoạch seed dưới đây tạo 20 điều kiện khác nhau, chưa phải 20 căn cứ đã được kiểm chứng. Dùng mã DEMO-Rxx và điều khoản mẫu riêng cho từng dòng. Cấm xuất thành quyết định thật. Tên đơn vị chỉ là vai trò trong ca thử.

| Cặp dòng | Điều kiện A → nơi nhận | Điều kiện B → nơi nhận |
|---|---|---|
| R01–02 | QL80 đoạn bàn giao tỉnh → SX | QL80 đoạn chưa bàn giao → đầu mối đường bộ |
| R03–04 | Đường xã A → xã A | Đường thôn B đã giao → đơn vị B |
| R05–06 | Phố C thuộc phường → phường C | Phố D giao tỉnh → đơn vị tỉnh |
| R07–08 | Rác dừng hợp đồng Xuân Du → xã Xuân Du | Rác gián đoạn còn hợp đồng A → đầu mối A |
| R09–10 | Xe sai giờ tuyến B → nhà vận chuyển B | Tuyến C → nhà vận chuyển C |
| R11–12 | Cống khu A → vận hành A | Cống khu B → vận hành B |
| R13–14 | Đèn C17 đã giao → vận hành C | Đèn C19 chưa giao → chủ quản C |
| R15–16 | Đèn đường tỉnh D → vận hành tỉnh | Đèn đường xã E → đầu mối E |
| R17–18 | Kênh K1 đoạn đầu → đơn vị thủy lợi A | K1 đoạn sau → đơn vị thủy lợi B |
| R19–20 | Cầu X đã bàn giao → quản lý X | Cầu Y chưa bàn giao → chủ quản Y |

Hai đơn vị cùng từ chối là tình huống ngoại lệ, trình lãnh đạo kèm hai lý do. Không tính tình huống này thành một quy tắc giao thứ 21. Sau khi kiểm chứng văn bản, thay dữ liệu DEMO bằng phiên bản mới và lưu người duyệt.

## vnSocial và kênh phụ

Adapter nội bộ nhận tín hiệu tối thiểu id, keyword, observed_at, provider, is_trending, stale, matched. Nếu quyền cho phép mới có post_id, source, content, published_at, keywords, metrics, sentiment và author_hash. Các trường này là lược đồ nội bộ dự kiến, không cam kết API hãng trả về. Không thu thập nhóm kín. Không suy ra danh tính người đăng.

- Lập tối đa 60 từ khóa theo giả định gói, 10 cố định và 50 xoay theo việc mở, loại trùng trước khi gọi. Cấu hình theo hạn mức thực. Khi lỗi, gắn stale và thử lại sau 15 phút. Không tăng ưu tiên vì dữ liệu cũ.
- Đối chiếu cụm từ, loại việc, địa bàn và thời gian mở. Nếu thiếu địa bàn thì chờ cán bộ xác nhận. matchTrend tham chiếu signal_id. Khi xác nhận trending mới đúng phạm vi, nâng ưu tiên và tạo gợi ý trình độc lập với quá hạn. Thử Poisson một phía P(X ≥ k | λ) khi có số đề cập và đường nền các kỳ tương đương. Không chạy nếu thiếu mẫu hoặc chỉ có cờ trending. Với số đếm đã kiểm chứng, cấu hình demo B.2 dùng ≥3 lượt/24 giờ với nền 0,2/ngày, có thể chỉnh 4. Thiếu số đếm thì tắt nhánh này. Cờ trending hợp lệ vẫn hoạt động độc lập.
- Chỉ chấm cảm xúc văn bản được phép đã loại thông tin nhận dạng. Lỗi hoặc tin cậy thấp thì bỏ nhãn. Khi có dữ liệu, tính số mẫu tiêu cực chia số mẫu có nhãn trong hai khoảng bằng nhau quanh lúc trả lời. Báo cả cỡ mẫu. Mẫu số 0 là chưa đủ dữ liệu. Điểm người gửi chấm theo dõi riêng.
- SmartBot lỗi thì cán bộ hỏi và ghi bổ sung. SmartVoice lỗi thì chuyển nghe lại nếu có quyền. Nháp dùng mẫu đã duyệt. Không gửi tự động.

| Kiểm chứng | Cần ghi lại khi có tài khoản |
|---|---|
| K1 | Có nội dung, thời gian và nguồn hay chỉ trending? Nếu thiếu, giữ phương án tối thiểu. |
| K2 | Thử từ khóa theo tỉnh, đo độ mới tối đa một giờ. Nếu không đạt, bám hạn. |
| K3 | Có nhãn và độ tin cậy không? Nếu thiếu, không tính vào chỉ số đã hiệu chỉnh. |
| K4 | Thử giới hạn 60 từ khóa/giờ và trễ tối đa 5 phút theo kế hoạch. Ghi quota thực, thu nhỏ lô khi cần. |
| K5 | Kiểm một lượt hỏi và trả lời SmartBot hoặc chuyển giọng nói có đồng ý. |
| K6 | Nếu có LLM, đối chiếu nháp với mẫu và căn cứ. Nếu không, giữ mẫu cố định. |

## Đánh giá trước khi thay mô hình

Chia theo thời gian, giữ các phiếu cùng một sự kiện trong cùng tập. Fit từ vựng trên train, chọn ngưỡng trên calibration và khóa trước test. Báo số mẫu, phiên bản, tỷ lệ bỏ qua, lỗi theo nhóm thiếu tọa độ hoặc tài sản. Không dùng 22 phiếu demo để chứng minh khả năng tổng quát.

| Phép đo | Mốc báo cáo vòng 1 | Điều cần chứng minh |
|---|---|---|
| Lọc rác | Chưa đo trên miền MVP | Precision ≥0,90 và recall ≥0,80 trên phần nhãn giữ riêng |
| Xác định xã | 154/209 lên 186/209, sai 8, chuyển người 15 | Báo đúng trên toàn bộ và trên nhóm được gợi ý, mục tiêu toàn bộ ≥85%, chuyển người ≤15% |
| Phân loại | 498 phiếu, sáu lĩnh vực, accuracy 84,3%, macro-F1 81,9% | Đo lại trên hai lĩnh vực, macro-F1 ≥0,80 |
| Gom | F1 cặp 46,3%, gợi ý trúng 52/57 | F1 cặp ≥0,80 và hit@3 ≥90% trên nhãn được hai người rà |
| Giao | 354 phiếu, top-1 69,2%, top-3 85,9% | Mục tiêu 80% và 95%, thử riêng mô hình, thêm ma trận, thêm tài sản trên 200 tình huống độc lập |
| Cảnh báo | Chưa đo | Theo dõi tỷ lệ chấp nhận ≥70% và trước trending ≥80% trong thí điểm |

Với n ca vượt ngưỡng và k lỗi, cận trên Clopper–Pearson một phía 95% là Beta.ppf(0.95, k+1, n-k) khi k<n. Nếu k=n>0 lấy 1, nếu n=0 thì chưa đủ dữ liệu. So cận chưa làm tròn với α. Bảng 41 ghi 34 lỗi trên 407 ca, tỷ lệ lỗi 8,4% nhưng cận trên khoảng 11,0%. Do đó 407/498 chỉ là độ phủ. Giữ khóa cho kết quả trên ở α=10%. Không dùng ngưỡng phân loại để quyết định ghép hay giao. Mọi thay đổi quyền tự động hóa cần review mới.

## Quy tắc đầu ra v0.2

- Analysis dùng scope_flag và evidence đã lọc. Tách Analysis.confidence khỏi độ tin cậy của định tuyến. Không dùng điểm tương đồng làm xác suất đúng. Trả id gợi ý bất biến làm suggestion_id. Dùng input_version để loại kết quả cũ.
- Candidate.action là LINK, VERIFY_RECURRENCE hoặc CREATE_RELATED. Đánh giá tái diễn theo ngày đóng trước khi áp dụng cửa sổ gom việc đang mở. Không tiết lộ phiếu ngoài grant. Với địa điểm thiếu hình học thì ghi rõ bằng chứng từ danh mục và yêu cầu cán bộ xác nhận.
- Mỗi Rule trả recommended_action, điều kiện áp dụng và nơi hỗ trợ khi cần. Với STOPPED tại tài sản XD1, R07 trả chủ trì là UBND xã, recommended_action REQUEST_SUPPORT và đầu mối hỗ trợ đã seed. Giao cho xã trước rồi mới đề nghị hỗ trợ. ACTIVE dùng R08 nếu đủ điều kiện. UNKNOWN thì review. Không suy tình trạng hợp đồng chính thức chỉ từ văn bản.
- R01 khớp đoạn đã bàn giao, R02 khớp đoạn chưa bàn giao. Không thêm đơn vị thiếu căn cứ để đủ ba. R17–18 chỉ làm bài thử DRAIN trên đoạn thoát nước mẫu, R19–20 là cầu thuộc tuyến ROAD mẫu. Không mở thêm lĩnh vực.
- Bộ phát hiện nhận trạng thái, thời gian, hạn đang mở, lịch sử trả và tín hiệu đã xác nhận. Trả trigger OVERDUE, OUT_OF_SCOPE, TRENDING, MENTION_THRESHOLD hoặc DISPUTE, đích theo ma trận, nguồn và căn cứ. Trả RECOMMENDED cho hệ thống nghiệp vụ. Không tự duyệt. Cùng sự kiện và vòng chỉ có một hồ sơ mở. Khi đã ESCALATED chỉ bổ sung diễn biến.
- Ngưỡng một chạm áp riêng cho tác vụ đã hiệu chỉnh. Không đủ mẫu, thiếu điểm, sai phiên bản hoặc cận trên vượt α đều khóa. Chính sách demo yêu cầu ít nhất 200 ca vượt ngưỡng. Kiểm tra cả lúc hiển thị và lúc thực hiện. Duyệt một chạm vẫn cần thao tác người có quyền. Tập 300 bài MXH theo Bảng 49 chỉ dùng đánh giá, xóa sau thi. Không dùng nội dung Huế. Nhãn huấn luyện cần quyền riêng, hai người rà và báo kappa nếu có. Với SmartVoice chỉ báo WER khi có mẫu đồng ý, mục tiêu ≤20% trên 30 cuộc gọi.
- M7 tính theo TEST_PLAN T13. Ghi rõ reporting_unit, baseline_scope và excluded_count. Với nhóm tương đồng đã khai báo, báo thêm peer_median và peer_warning nếu xã không có phiếu và trung vị nhóm khác cùng loại, cỡ dân số ≥5. Không gán nhóm tùy ý nếu thiếu dữ liệu.
