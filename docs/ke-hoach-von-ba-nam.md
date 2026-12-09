# Dự phóng vốn ba năm và quyết định tăng trưởng

Mô hình bắt đầu từ danh mục giả lập ngày 30/09/2026. CAR kỳ gốc **12,92%**. Mục tiêu CAR nội bộ **11,5%**, ngưỡng CET1 **7,0%** và Tier 1 **8,5%** theo cấu hình bộ đệm của lab. Theo dõi ba mốc +12, +24 và +36 tháng. [Cấu hình vốn](../data/capital.json)

## Kết quả với tăng trưởng 15%/năm

| Kịch bản | CAR năm 1 | CAR năm 2 | CAR năm 3 | Vốn bổ sung trước năm 1 | Tăng trưởng cao nhất giữ đủ vốn |
|---|---:|---:|---:|---:|---|
| Cơ sở | 13,39% | 13,89% | 14,37% | 0 | Đạt đến 30%/năm trên lưới |
| Bất lợi | 12,48% | 11,12% | 10,86% | 8,70 tỷ đồng | 11%/năm |
| Nghiêm trọng | 9,98% | 5,18% | 1,55% | 126,85 tỷ đồng | Chưa có mức đạt trong 0–30% |

Kịch bản bất lợi vi phạm mục tiêu CAR từ năm 2. Nếu giữ tốc độ tăng trưởng 15%, CAR năm 3 là ràng buộc chặt nhất. Phát hành **8.696.415.933 đồng** trước năm 1 đưa CAR sau bổ sung vốn lên **13,26%, 11,83%, 11,50%**. Nếu giữ chính sách vốn, tăng trưởng **11%** cho CAR thấp nhất **11,64%**. Ngay bước kế tiếp trên lưới, **12%** cho CAR năm 3 **11,44%**. Các phương án được xét đồng thời theo ba tỷ lệ vốn.

## Cách đọc bảng dự phóng

1. **Dư nợ và dòng nợ xấu.** Áp tỷ lệ phát sinh nợ xấu lên dư nợ đang trả đầu kỳ của từng khoản. Phục hồi và xóa sổ tính trên nợ xấu đầu kỳ. Giải ngân cuối kỳ bù khoản xóa sổ và đưa dư nợ gốc tới tốc độ tăng trưởng đã chọn. Dư nợ mới phân bổ 40% SME, 20% bán lẻ và 40% vay mua nhà. Kỳ gốc giả định nợ xấu bằng 0.
2. **Dự phòng.** Danh mục đang trả nợ giữ tỷ lệ dự phòng cụ thể của khoản gốc, giả định danh mục giải ngân mới bắt đầu với dự phòng cụ thể bằng 0. Nợ xấu dùng mức bao phủ giả lập từng năm. Chi phí dự phòng bằng chênh lệch số dư dự phòng cộng khoản xóa sổ trong kỳ. Nếu số dư dự phòng sẵn có thấp hơn khoản xóa sổ, phần thiếu đi vào chi phí theo công thức này.
3. **Lợi nhuận và vốn.** Lợi nhuận trước dự phòng bằng biên lợi nhuận của kịch bản nhân dư nợ gốc bình quân đầu và cuối kỳ. Thuế 20% áp vào lợi nhuận dương. Cổ tức lấy tỷ lệ cấu hình nhân lãi sau thuế dương. Giả định toàn bộ lợi nhuận giữ lại đủ điều kiện vào CET1, nên Tier 1 và vốn tự có thay đổi cùng số tiền. Phần vốn ngoài CET1, khấu trừ vốn và RWA khác giữ ở mức kỳ gốc.
4. **RWA.** Dùng engine TT14 hiện có cho dư nợ đang trả, với lãi, cam kết ngoại bảng và dự phòng riêng co theo phần dư nợ đang trả. Giữ nguyên định giá tài sản của từng khoản. Nợ xấu đi vào nhóm riêng với trọng số giả định **150%** trên gốc trừ dự phòng của nhóm. Mức này là tham số của bài tập. Các giá trị ở ba kịch bản minh họa điều kiện tín dụng, khả năng phục hồi và thu nhập khác nhau. [Tham số và lý do chọn](../data/planning-scenarios.json) · [Phạm vi engine](methodology.md)
5. **Ra quyết định.** Vốn cổ phần phát hành một lần trước năm 1, đi vào cả ba tử số và không tạo thêm thu nhập, chi phí phát hành hay RWA trong bài tập. Lượng vốn lấy từ mức thiếu lớn nhất qua từng năm và từng tỷ lệ, làm tròn lên đến đồng. Phương án tăng trưởng thử toàn bộ lưới **0–30%/năm**, cách nhau 1 điểm phần trăm, rồi chọn mức cao nhất đạt cả ba ngưỡng ở cả ba năm. Quỹ đạo hiển thị kết thúc tại kỳ CET1 cạn nếu có.

**Đối chiếu tay.** Với dự phòng đầu năm 60 tỷ, cuối năm 80 tỷ, xóa sổ bằng 0 và lợi nhuận trước dự phòng 50 tỷ, chi phí dự phòng bằng **20 tỷ**. Sau thuế 6 tỷ và cổ tức 6 tỷ, lợi nhuận giữ lại là **18 tỷ**. Vốn tự có 110 tỷ đầu năm thành **128 tỷ**. Với RWA 1.200 tỷ, CAR bằng **10,67%** và thiếu **10 tỷ** so với mục tiêu CAR 11,5%. [Test tính tay](../tests/test_planning.py)

## Thử độ nhạy ở kịch bản bất lợi

Giữ tăng trưởng ở 15%/năm. Mỗi lượt chỉ đổi một giả định, áp đều cho cả ba năm.

| Thay đổi | Vốn phải bổ sung | Tăng thêm so với 8,70 tỷ |
|---|---:|---:|
| Tăng tỷ lệ phát sinh nợ xấu 1 điểm phần trăm | 23,68 tỷ | 14,99 tỷ |
| Tăng tỷ lệ bao phủ nợ xấu 10 điểm phần trăm | 15,35 tỷ | 6,65 tỷ |
| Giảm biên lợi nhuận trước dự phòng 0,5 điểm phần trăm | 24,56 tỷ | 15,87 tỷ |

Trong ba phép thử với biên độ trên, biên lợi nhuận tạo ra mức tăng nhu cầu vốn lớn nhất. Biên lợi nhuận thấp đi làm giảm lợi nhuận giữ lại qua nhiều kỳ. Bao phủ cao vừa giảm phần dư nợ ròng dùng để tính RWA, vừa tăng chi phí dự phòng và giảm vốn. Cả hai tác động đã được tính khi xác định số vốn thiếu. [Mã tính số](../basel/planning.py)

## Cách kể khi phỏng vấn

> Techcombank công bố vốn tự có hợp nhất tăng 19,7% năm 2025, trong khi RWA tăng 26,1%, nên CAR giảm từ 15,40% xuống 14,61%. Sau khi xác định được động lực từ dữ liệu thật, tôi xây mô hình vốn ba năm trên danh mục giả lập. Nếu tăng dư nợ 15%/năm trong kịch bản bất lợi, CAR xuống dưới mục tiêu ở năm hai. Tôi so sánh giữa bổ sung 8,70 tỷ đồng trước năm một và giữ tăng trưởng ở 11%/năm. Nếu ưu tiên giữ đủ vốn mà chưa huy động được vốn cổ phần, tôi chọn 11% và theo dõi biên lợi nhuận trước dự phòng.

Chạy `python scripts/build_site.py` để dựng web và tải `out/site/capital-plan.csv`. Lọc `scenario=adverse`, `growth_pct=15`, rồi so sánh `variant=unfinanced` và `variant=equity`. Cột `car_buffer_vnd` ghi số vốn còn dư hoặc thiếu theo mục tiêu CAR, dùng số chưa làm tròn.
