# Kế hoạch nâng cấp portfolio RWA/CAR

Ngày lập **09/12/2026** · Ước lượng **5–7 ngày vừa học vừa làm** · Trạng thái **đã triển khai và kiểm tra**.

**Hai câu hỏi bản nâng cấp phải trả lời được**

1. Vì sao năm 2025 vốn tự có của Techcombank tăng gần 20% nhưng CAR hợp nhất vẫn giảm?
2. Với danh mục giả lập của dự án, nếu muốn tăng dư nợ 15% mỗi năm, ngân hàng có giữ được mục tiêu CAR 11,5% trong ba năm tới? Nếu thiếu, cần thêm bao nhiêu vốn hoặc phải hạ tăng trưởng xuống mức nào?

Xem [kết quả, công thức và câu trả lời phỏng vấn](ke-hoach-von-ba-nam.md) để ôn lại sau khi triển khai.

## Bảng theo dõi

Đánh dấu khi đã đối chiếu đầu ra với tiêu chí ở từng mục. Ghi đường dẫn tới commit, CSV hoặc ảnh chụp ở cột cuối để lần sau kiểm lại được.

| Xong | Mốc | Đầu ra để review | Bằng chứng khi hoàn tất |
|---|---|---|---|
| [x] | M1 · ½–1 ngày | Case Techcombank ngay đầu trang, bấm mở đúng kỳ và PDF | Case Techcombank trên web, bộ lọc và PDF được kiểm trên desktop và mobile. |
| [x] | M2 · 1 ngày | Bảng một năm tính tay khớp với Python | Ví dụ 20 tỷ dự phòng, 18 tỷ lợi nhuận giữ lại và 10 tỷ thiếu theo CAR đã đối chiếu. |
| [x] | M3 · 1–2 ngày | Ba kịch bản chạy liên tục qua ba năm | 93 tổ hợp. Có test khớp kỳ gốc và số dư chuyển kỳ. |
| [x] | M4 · 1 ngày | Hai phương án vốn và tăng trưởng đã chạy lại để xác nhận | Bất lợi 15%/năm cần 8,70 tỷ. 11% đạt, 12% thiếu. |
| [x] | M5 · 1 ngày | Web, CSV và câu kết luận khớp cùng một kết quả | CSV có 558 dòng. Đối chiếu thành công với phương án A trên web. |
| [x] | M6 · ½–1 ngày | Test, bản dựng web và phần trình bày phỏng vấn hoàn tất | 14 test đạt. Có hướng dẫn phỏng vấn và bảng độ nhạy. |

**Điểm bắt đầu trong repo.** Chuỗi lịch sử gồm 4 ngân hàng × 5 năm cuối kỳ 2021–2025 × 2 phạm vi, tổng cộng 40 quan sát TT41. Lab TT14 dùng danh mục giả lập ở hai kỳ và hiện đã so sánh tăng trưởng, cơ cấu giải ngân, cú sốc giá nhà ở một kỳ. Mục tiêu CAR nội bộ **11,5%** nằm trong cấu hình của lab. Giữ nguyên danh tính và đơn vị của hai bộ dữ liệu khi nối chúng thành câu chuyện trên web. [README](../README.md) · [Phương pháp hiện tại](methodology.md) · [Cấu hình vốn](../data/capital.json)

## M1 · Đưa một kết luận có bằng chứng lên đầu web

- [x] Trong dữ liệu do `annual_attribution()` sinh ra, chọn đúng dòng `Techcombank / consolidated / TT41 / yoy / 2024-12-31 → 2025-12-31`. Màn hình đầu đọc cùng dòng dữ liệu với bảng chi tiết. [Mã phân rã CAR](../scripts/analyze_car.py)
- [x] Hiện câu hỏi về việc vốn tăng nhưng CAR giảm, hai mức CAR **15,40% → 14,61%**, và mức giảm **79 điểm cơ bản**. Biểu đồ hai cột dùng chung trục để so sánh vốn tự có **+19,7%** với tổng RWA **+26,1%**.
- [x] Giải thích phần tăng ở mẫu số. RWA tín dụng tăng **239.104 tỷ đồng** trên tổng RWA tăng **257.841 tỷ đồng**, tương đương **92,7% phần tăng**. Ghi rõ mẫu số là mức tăng tổng RWA trong năm. [Báo cáo Techcombank cuối 2025, trang 5–6](https://techcombank.com/content/dam/techcombank/public-site/documents/car-disclosure-report-2h2025-final.pdf#page=5)
- [x] Nút **Xem cách tính** đồng bộ bộ lọc ngân hàng, phạm vi và kỳ trước khi cuộn đến kết quả. Nút **Mở báo cáo gốc** dùng URL và trang từ dòng dữ liệu. [HTML](../site/index.html) · [Giao diện](../site/app.js) · [Bộ lọc phân tích](../site/analysis.js)
- [x] **Nghiệm thu:** mở trang ở độ rộng 390 px và trên desktop, đọc được kết luận ngay đầu trang. Kiểm tra lại hai nút sau khi chủ động đổi bộ lọc sang ngân hàng khác. Phần chi tiết phân biệt mức giảm 79 điểm cơ bản theo số công bố với khoảng 78,17 điểm cơ bản khi tính lại từ vốn và RWA.

## M2 · Tính tay một năm trước khi viết mô hình ba năm

**Kỳ 0.** Lấy danh mục và vốn ở snapshot `after` của lab, sau đó dùng mốc +12, +24 và +36 tháng. Lưu số tiền tính toán bằng VND, dùng `Decimal` như engine hiện tại. Chỉ đổi sang tỷ đồng và làm tròn ở bước trình bày. [Engine RWA](../basel/engine.py) · [Cách tạo danh mục](../basel/study.py)

| Thứ tự | Đại lượng | Quy ước bản đầu |
|---|---|---|
| 1 | Dư nợ cuối kỳ | Chọn tốc độ tăng trên dư nợ gốc. Biên bản giả định ghi rõ thời điểm giải ngân và cơ cấu SME, bán lẻ, vay mua nhà. |
| 2 | Nợ xấu cuối kỳ | Nợ xấu đầu kỳ + nợ xấu mới − khoản trở lại nhóm đang trả nợ − khoản xóa sổ. Tính nợ xấu mới trên dư nợ đang trả nợ đầu kỳ. Với giả định giải ngân cuối kỳ, khoản mới bắt đầu chịu rủi ro phát sinh nợ xấu từ kỳ kế tiếp. |
| 3 | Số dư và chi phí dự phòng | Theo dõi riêng dự phòng đầu kỳ, cuối kỳ và phần dùng để xóa sổ. Nếu bỏ qua thu hồi sau xóa và biến động khác, chi phí trong kỳ = dự phòng cuối kỳ − dự phòng đầu kỳ + dự phòng sử dụng để xóa sổ. Đối chiếu dự phòng mở sổ với snapshot. |
| 4 | Lợi nhuận và cổ tức | Lợi nhuận trước thuế = lợi nhuận trước dự phòng − chi phí dự phòng. Bản cơ sở có thể giả định thuế bằng thuế suất × phần lãi dương. Cổ tức tính trên lãi sau thuế dương. Lợi nhuận giữ lại = lãi sau thuế − cổ tức. |
| 5 | Vốn và RWA | Với giả định lợi nhuận giữ lại đủ điều kiện vào CET1 và các cấu phần vốn khác giữ nguyên, cập nhật CET1, Tier 1 và vốn tự có bằng cùng mức biến động. Tính RWA của danh mục cuối kỳ rồi cộng các cấu phần ngoại sinh theo engine. |
| 6 | Tỷ lệ và khoảng cách đến ngưỡng | Tính riêng CET1/RWA, Tier 1/RWA và vốn tự có/RWA. Với mỗi tỷ lệ, phần vốn còn dư = vốn tương ứng − ngưỡng × tổng RWA. Số âm biểu thị thiếu vốn. |

**Bài kiểm tra tính tay.** Ví dụ độc lập, đơn vị tỷ đồng. Giả sử dự phòng đầu kỳ 60, cuối kỳ 80, xóa sổ 0, lợi nhuận trước dự phòng 50, thuế suất giả định 20% và cổ tức 6. Chi phí dự phòng bằng **20**, lợi nhuận trước thuế **30**, lãi sau thuế **24**, lợi nhuận giữ lại **18**. Với vốn tự có đầu kỳ 110 và RWA cuối kỳ 1.200, vốn cuối kỳ là **128**, CAR **10,67%**, vốn thiếu riêng theo mục tiêu CAR là **10 tỷ** vì 11,5% × 1.200 − 128 = 10.

- [x] Tạo test cho ví dụ trên, tính bằng số chưa làm tròn. Thêm một biến thể lỗ để kiểm tra cổ tức bằng 0 và vốn giảm đúng bằng lỗ sau thuế.
- [x] Ghi rõ cách xử lý nợ xấu trong RWA. Một cách làm cho bản đầu là tách phần dư nợ chuyển nhóm ra khỏi nhóm đang trả nợ, áp giả định trọng số và dự phòng cho nhóm nợ xấu riêng, ghi rõ cơ sở lựa chọn. Đối chiếu tổng dư nợ trước và sau phân nhóm. Engine hiện đã trừ dự phòng cụ thể ở cấp khoản vay, nên phải kiểm tra mỗi khoản dự phòng chỉ được trừ một lần trong phép tính giá trị khoản phải đòi.
- [x] **Nghiệm thu:** giải thích được vì sao dự phòng cuối kỳ là 80 nhưng chi phí chỉ là 20, và vì sao 10 tỷ trong ví dụ mới là mức thiếu theo riêng CAR.

## M3 · Mở rộng thành ba năm và ba kịch bản

**File đề xuất:** `data/planning-scenarios.json` chứa giả định, `basel/planning.py` chứa phép tính. Gọi mô hình từ [điểm chạy của lab](../basel/__main__.py). Dùng lại `calculate()`, `Capital.ratios()` và `planning_limits()` cho các trường hợp thuộc phạm vi của chúng.

| Giả định cần khai báo | Cách chọn và kiểm tra |
|---|---|
| Tăng trưởng dư nợ và cơ cấu giải ngân | Dùng cùng kế hoạch 15%/năm và cùng cơ cấu ở lượt so sánh đầu tiên. Khi đó thay đổi CAR giữa các kịch bản dễ quy về chất lượng tín dụng và lợi nhuận. |
| Tỷ lệ nợ xấu mới, tỷ lệ phục hồi, tỷ lệ xóa sổ | Ghi mẫu số và thời điểm áp dụng cho từng tỷ lệ. Dòng ra khỏi nhóm nợ xấu phải nhỏ hơn hoặc bằng số dư có thể xử lý. Khai báo nợ xấu đầu kỳ ngay cả khi giả định bằng 0. |
| Mức bao phủ dự phòng và trọng số nợ xấu | Ghi phương pháp xác định số dư dự phòng cuối kỳ cho cả nhóm đang trả nợ và nhóm nợ xấu. Gắn nhãn “giả định mô phỏng” nếu chọn mức để học. |
| Lợi nhuận trước dự phòng, thuế và cổ tức | Có thể mô hình hóa lợi nhuận trước dự phòng bằng biên lợi nhuận × dư nợ bình quân. Công khai công thức và giả định để người xem hiểu tăng trưởng tạo thu nhập thế nào. |
| RWA khác và vốn ngoài CET1 | Kế thừa giá trị kỳ 0 nếu chọn giữ cố định. Ghi rõ trên màn hình giả định để giải thích độ nhạy của kết quả. |

- [x] Tạo ba bộ tham số **cơ sở / bất lợi / nghiêm trọng**. Mỗi giá trị có đơn vị, lý do chọn hoặc nguồn, và năm áp dụng. Khi làm kịch bản xấu hơn, giải thích từng thay đổi bằng một câu.
- [x] Mỗi lượt chạy xuất 3 dòng kết quả năm và lưu riêng kỳ 0 đối chiếu. Mang dư nợ, nợ xấu, dự phòng, vốn cuối năm trước sang đầu năm sau.
- [x] CSV cần đủ các nhóm cột để tính lại kết quả: tên kịch bản và năm, dư nợ và nợ xấu, dự phòng và xóa sổ, thu nhập và cổ tức, CET1/Tier 1/vốn tự có, RWA, ba tỷ lệ, mức dư/thiếu và ngưỡng bị vi phạm.
- [x] **Nghiệm thu:** với cùng đầu vào, hai lần chạy cho cùng kết quả. Dư nợ theo nhóm cộng đúng tổng. Kỳ 0 khớp lab. Nếu một kịch bản làm cạn vốn, hiển thị năm cạn vốn và lý do dừng, tránh xuất tỷ lệ giả cho các năm sau.

## M4 · Từ dự báo sang quyết định

| Phương án | Cách chạy | Con số trả lời phỏng vấn |
|---|---|---|
| **A. Giữ tăng trưởng 15%/năm** | Chạy trước khi bổ sung vốn. Với từng năm và từng ngưỡng, tính số thiếu bằng `max(0, ngưỡng × RWA − vốn tương ứng)`. Giả sử phát hành một lần trước năm đầu, vốn cổ phần đủ điều kiện cộng đồng thời vào cả ba tử số, không có chi phí phát hành hay tác động đến thu nhập và RWA. Khi đó lấy **mức thiếu lớn nhất** qua mọi năm và mọi ngưỡng. Chạy lại với lượng vốn đó. | Bao nhiêu tỷ, bổ sung lúc nào, tỷ lệ nào và năm nào quyết định số vốn cần thêm. |
| **B. Giữ nguyên chính sách vốn** | Không phát hành. Thử các mức tăng trưởng đều hằng năm từ 0% đến 30%, bước 1 điểm phần trăm, với cùng chính sách lợi nhuận và cổ tức. Giữ những mức vượt qua hoặc bằng cả ba ngưỡng trong cả ba năm. | Tốc độ tăng trưởng lớn nhất đạt trên lưới và CAR thấp nhất trong ba năm. |

- [x] Phương án A đáp ứng đồng thời ba ngưỡng sau khi bơm vốn. Nếu vốn cần thêm bằng 0, ghi rõ phương án gốc đã đạt.
- [x] Phương án B chạy hết lưới. Nếu 0% vẫn vi phạm và không có mức nào đạt, báo **không có mức tăng trưởng khả thi trên lưới**. Nếu 30% đạt, ghi **đạt đến 30% trong phạm vi đã thử**.
- [x] Hiện **năm CAR xuống dưới 11,5%** và **năm đầu vi phạm bất kỳ ngưỡng nào** thành hai kết quả riêng. CET1 hoặc Tier 1 có thể chạm ngưỡng sớm hơn CAR.

## M5 · Đưa kết quả lên web

- [x] Mở rộng [script dựng web](../scripts/build_site.py) để tạo kết quả kế hoạch vốn trong payload và xuất `out/site/capital-plan.csv`. Python là nơi tính số. JavaScript đọc dữ liệu, chọn kịch bản và định dạng kết quả.
- [x] Sau case thực tế, thêm mục **Ngân hàng còn tăng trưởng được bao nhiêu?** Ghi rõ danh mục giả lập, đơn vị tỷ đồng và kỳ gốc. Mặc định mở kịch bản bất lợi ở tăng trưởng 15%.
- [x] Vẽ CAR tại kỳ 0, +12, +24, +36 tháng, thêm đường 11,5% và ghi nhãn năm vi phạm. Bên dưới có bảng phương án A/B, số vốn cần thêm, tăng trưởng và tỷ lệ ràng buộc.
- [x] Thêm mục **Xem cách tính** mở được bảng đầu năm → trong năm → cuối năm. Nút tải CSV cho phép tái tạo cùng kết luận. Câu diễn giải dùng giá trị của phương án đang chọn.
- [x] **Nghiệm thu:** chọn kịch bản khác thì biểu đồ, bảng và câu kết luận cập nhật cùng lúc. Kiểm tra kịch bản đạt toàn bộ, kịch bản vi phạm và trường hợp không có phương án B khả thi bằng dữ liệu thử.

## M6 · Kiểm tra trước khi đưa lên CV

Chạy từ thư mục gốc của repo sau khi triển khai.

```powershell
python -m unittest discover -s tests -v
python scripts/build_site.py
Start-Process .\out\site\index.html
```

| Đánh dấu | Phép kiểm cuối | Kết quả kỳ vọng |
|---|---|---|
| [x] | Đối chiếu lịch sử | Đủ 40 quan sát cuối năm và 5 liên kết theo năm khi chọn một ngân hàng, một phạm vi. Case chính mở đúng kỳ. |
| [x] | Khớp sổ mô hình | Kỳ 0 khớp lab, kỳ sau nối được kỳ trước, ví dụ tính tay đạt, các số tiền hiển thị có đơn vị. |
| [x] | Kiểm độ nhạy | Giữ mọi đầu vào khác cố định, tăng chi phí dự phòng làm giảm lợi nhuận giữ lại và vốn trong ví dụ có cổ tức cố định bằng 0. |
| [x] | Kiểm quyết định | Tái chạy hai phương án. Ghi chênh lệch với ngưỡng bằng số chưa làm tròn. |
| [x] | Kiểm giao diện | Mở trên desktop và mobile, tải CSV, đối chiếu thủ công một dòng với web. Kiểm tra các bộ lọc, bảng nguồn và mô phỏng cũ vẫn hoạt động. |
| [x] | Kiểm câu chuyện CV | Người đọc nhận ra kết quả nào đến từ báo cáo ngân hàng, kết quả nào từ danh mục giả lập, và có thể tìm giả định hoặc PDF tương ứng. |

**Bài tập phỏng vấn 60 giây.** Dành 15 giây cho kết quả Techcombank, 20 giây giải thích chuỗi nợ xấu → dự phòng → lợi nhuận giữ lại → vốn, và 25 giây bảo vệ một phương án. Điền sau khi đã chạy mô hình: “Với giả định ___, tỷ lệ ___ chạm ngưỡng ở năm ___. Tôi chọn ___ vì cần ___ tỷ vốn hoặc phải giới hạn tăng trưởng ở ___% mỗi năm. Kết quả nhạy nhất với ___.” Để điền vế cuối, thay đổi từng giả định một, chạy lại và ghi mức thay đổi vốn cần thêm.

## Nhật ký để tiếp tục buổi sau

| Ngày | Mốc vừa làm | Bằng chứng hoặc số đã đối chiếu | Việc đầu tiên buổi sau |
|---|---|---|---|
| 09/12/2026 | Lập kế hoạch | Chốt hai câu hỏi và danh sách nghiệm thu | M1 · Chọn dòng Techcombank hợp nhất 2024–2025 làm nguồn cho màn hình đầu |
| 09/12/2026 | Hoàn tất M1–M6 | Web, 14 test và bảng quyết định đã đối chiếu | Dùng kịch bản bất lợi để tập giải thích mức tăng trưởng 11% và số vốn bổ sung 8,70 tỷ |
