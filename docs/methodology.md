# Phương pháp và phạm vi

[Hướng dẫn V2](v2.md) · [Phạm vi quy tắc](rules.csv). Khi nhập CSV, sáu cột bổ sung bắt buộc có trong tiêu đề là as_of, currency, book_scope, credit_status, financial_status và reason. Chỉ nhận khoản đang hoạt động (performing). Doanh nghiệp xác nhận không có BCTC phải ghi rõ lý do.

**Kỳ mô phỏng** là 30/06/2026 và 30/09/2026 của một ngân hàng giả định. Ngày được chọn để giải thích chuyển kỳ. Giả định ngân hàng đã ở năm thứ tư của lộ trình bộ đệm chỉ dùng cho bài tập. Số dư và vốn đều bằng VND. Đầu vào số dư dùng số nguyên VND, phép tính dùng Decimal và số làm tròn trên dashboard chỉ dùng để hiển thị.

## Quy tắc và điều khoản

| Quy tắc | Cách triển khai | Nguồn |
|---|---|---|
| Giá trị khoản phải đòi | `E = gốc + lãi/phí phải thu đã hạch toán vào thu nhập + ngoại bảng × CCF`. Trong phạm vi lab, không có giảm thiểu Điều 25–29 nên `E* = E`. `RWA = max(0, E* − dự phòng cụ thể) × CRW`. | Điều 8(2)–(3) |
| CCF | 10% cho hai trường hợp thuộc khoản 1, 20% cho L/C chứng từ có bảo đảm hàng hóa với thời hạn gốc đến 1 năm, 50% cho cùng loại L/C trên 1 năm hoặc bảo lãnh thực hiện hợp đồng đã phân loại, 100% cho cam kết cho vay không hủy ngang. | Điều 10(1)–(4) |
| Bán lẻ đủ điều kiện | Giả định CSV chứa toàn bộ tập bán lẻ đã sàng lọc theo loại đối tượng của ngân hàng. Kiểm lại theo khách hàng với gốc nội bảng cộng cam kết ngoại bảng trước CCF. Trần đồng thời là 8 tỷ và 0,2% tổng tập. Hồ sơ vượt ngưỡng làm lần chạy dừng để phân loại lại. Hệ số 75% khi qua gate. | Điều 21 |
| SME và doanh nghiệp khác | SME đã được xác định phù hợp trước khi vào lab dùng 85%. Doanh nghiệp thông thường dùng ma trận doanh thu × tổng vay/tổng tài sản. Vốn chủ không dương hoặc xác nhận cả bộ số liệu tài chính không được cung cấp dùng 200%. Hồ sơ thành lập mới theo Điều 19(2)(c) cần xử lý riêng. | Điều 19 |
| Nhà ở thông thường của cá nhân | Một tài sản duy nhất và không chia sẻ với khoản nào khác tại bất kỳ ngân hàng nào. Giả định các điều kiện pháp lý, định giá và phạm vi tài sản tại Điều 16(3)(a) đã được xác minh ngoài hệ thống. LTV lấy gốc và cam kết danh nghĩa chia giá định giá, còn độ phủ tối thiểu 100% dùng số dư khoản phải đòi theo Điều 8(3) trước dự phòng. Hệ số theo dải LTV và nguồn trả. Trong trường hợp nhà có đủ giấy tờ nhưng giá trị giảm dưới số dư khoản phải đòi, áp 100% cho khoản phải đòi cá nhân thuộc Điều 16(2)(b)(ii). | Điều 9(3)(a), 16(2)–(5), 17(2), 17(5)(a) |
| Tỷ lệ vốn | Mẫu số bằng RWA khoản vay đã tính cộng RWA tín dụng khác, RWA đối tác và `12,5 × (K_OR + K_MR)`. Ba tử số được khai báo sau điều chỉnh tương ứng với CET1, Tier 1 và vốn tự có. Mức tối thiểu cơ bản là 4,5%, 6%, 8%. | Điều 5(1), (3)–(4) và Điều 8(1) |
| Ngưỡng kế hoạch | Cộng CCB theo năm áp dụng đã chọn, từ 0,625% đến 2,5%. So riêng CAR với mục tiêu nội bộ và chọn ngưỡng cao hơn để lập kế hoạch. Ngưỡng có CCB phản ánh điều kiện phân phối lợi nhuận quy định tại khoản 5. | Điều 5(5) |

[Nguồn chính thức của Thông tư 14/2025/TT-NHNN](https://datafiles.chinhphu.vn/cpp/files/vbpq/2025/7/14-nhnn.pdf) · [Bản tra cứu điều khoản và ma trận](https://dulieuphapluat.vn/van-ban/tai-chinh-ngan-hang-van-ban/thong-tu-142025tt-nhnn-quy-dinh-ty-le-an-toan-von-doi-voi-ngan-hang-thuong-mai-chi-nhanh-ngan-hang-nuoc-ngoai-do-thong-doc-ngan-hang-nha-nuoc-viet-nam-ban-hanh-1207190.html)

## Hợp đồng dữ liệu

- `facility_id` cố định qua hai kỳ. `obligor_id` cố định cho cùng khách hàng. Dùng mã nhân tạo trong bài tập.
- `principal`, `accrued`, `undrawn`, `specific_provision` là số nguyên VND. `undrawn` chứa số dư ngoại bảng danh nghĩa đối với loại cam kết đã chọn. Một dòng có tối đa một loại CCF. Phân loại cam kết và tình trạng đang trả nợ được xác minh trước khi vào mô hình.
- `segment` nhận `sme`, `corporate`, `retail` hoặc `residential`. Phân nhóm được nhập rõ. Với doanh nghiệp khác, `revenue`, `assets`, `borrowings`, `equity` là số liệu BCTC đủ điều kiện của cùng kỳ. Để trống cả bốn ô chỉ khi đã xác nhận trường hợp không cung cấp BCTC, theo Điều 19(2)(b)(i), và đã loại nhóm thành lập mới. Một số liệu bị lỗi hay còn chờ nhập cần giữ ở ngoài lần chạy.
- Với `residential`, nhập `appraisal` theo định giá và `repayment_source` là `outside_property` hoặc `from_property`. Điều kiện dùng một tài sản riêng là giả định phạm vi của toàn bộ hồ sơ. Khoản có tài sản dùng chung tại ngân hàng khác, nhà ở xã hội, bất động sản thương mại hay hồ sơ thiếu chứng nhận pháp lý cần phương pháp khác.
- Các mã `commitment` hợp lệ nằm trong `basel/engine.py`. `irrevocable_loan` chỉ dùng cho các cam kết tương đương khoản cho vay thuộc khoản 4(a). Cần xác minh điều kiện L/C trước khi dùng các mã L/C, và nhập số dư ngoại bảng theo quy định. Vốn và các cấu phần RWA ngoại sinh được khai báo theo kỳ trong `data/capital.json`.

## Phân tích biến động và kịch bản

Cầu nối dùng các khoản vào và ra riêng. Khoản còn tồn tại tách thành thay đổi giá trị ròng tại hệ số cũ, rồi thay đổi hệ số trên giá trị ròng mới. Theo thứ tự này, phần tương tác thuộc bước thay đổi hệ số và toàn bộ cầu nối cộng đúng chênh RWA. Biến động CAR được tách bằng cách thay vốn trước, rồi thay mẫu số.

Tăng trưởng được tính trên dư nợ gốc cuối kỳ. Ba cơ cấu phân bổ phần giải ngân mới giữa SME, bán lẻ và nhà ở. Khoản mới là các khoản tài trợ giả định đã giải ngân, có mã khách hàng riêng. LTV ban đầu của nhóm vay mua nhà mới xấp xỉ 70%. Cú sốc định giá áp dụng cho cả khoản đang tồn tại và khoản mới. Mỗi ô chạy lại bộ tính và kiểm tra cả ba ngưỡng. Mức tăng tối đa là số nguyên phần trăm lớn nhất vượt qua các ngưỡng trong lưới 0–30%.

Mô phỏng một kỳ giữ các tử số vốn, dự phòng hiện tại, chi phí và cấu phần RWA ngoại sinh cố định để thử cú sốc định giá và cơ cấu cho vay. Mô hình ba năm dùng cùng danh mục cuối kỳ và bổ sung dòng nợ xấu, dự phòng, lợi nhuận giữ lại, phát hành vốn và giới hạn tăng trưởng. [Phương pháp và kết quả ba năm](ke-hoach-von-ba-nam.md)

## Đối chiếu báo cáo công bố

Dữ liệu tham chiếu gồm bốn cặp vốn tự có và tổng RWA ở Bảng 3 công bố VPBank quý III/2026, đơn vị tỷ VND. Chia vốn tự có cho tổng RWA và làm tròn đến hai chữ số để đối chiếu CAR công bố. Đây là phép đối chiếu số học trên dữ liệu tổng hợp công bố theo cơ sở Thông tư 41 của báo cáo. Danh mục mô phỏng của lab dùng phần quy tắc TT14 ở trên. [Báo cáo VPBank, Bảng 3](https://www.vpbank.com.vn/-/media/vpbank-latest/5nha-dau-tu/cong-bo-thong-tin-ty-le-an-toan-von/2026/CBTT-ty-le-an-toan-von-Q3-2026.pdf#page=6)

Phạm vi tiếp theo gồm nợ xấu, phần còn lại của phương pháp tiêu chuẩn, tài sản bảo đảm và bảo lãnh theo Điều 25–29, tính vốn theo Phụ lục I, CCyB, IRB, rủi ro đối tác theo Phụ lục II, chuẩn hóa ngoại tệ và báo cáo giám sát.
