# Vietnam Credit RWA & Capital Planning

Bài lab **Basel / Capital Governance** dùng danh mục ngân hàng giả định để đi từ từng khoản vay đến RWA, tỷ lệ vốn và quyết định tăng trưởng. Kịch bản đặt câu hỏi **với mục tiêu CAR nội bộ 11,50%, phương án tăng dư nợ 15% nào còn đạt khi giá nhà giảm 20%?**

**[Mở website V2](https://susayold.github.io/basel-iii/) · [English](https://susayold.github.io/basel-iii/?lang=en) · [Tóm tắt quyết định](docs/reports/Executive-Summary.pdf) · [Hướng dẫn chạy và kiểm chứng](docs/v2.md)**


## Power BI · Vốn và tài sản có rủi ro

Hai trang đầu so sánh công bố hợp nhất theo TT41 của bốn ngân hàng tại 31/12/2025. Ba trang sau mô phỏng kế hoạch vốn trên một danh mục giả định độc lập.

[![Vốn và tài sản có rủi ro · Ngân hàng](powerbi-preview/01-Basel.png)](powerbi-preview/01-Basel.png)

[01 Ngân hàng](powerbi-preview/01-Basel.png) · [02 Cơ cấu RWA](powerbi-preview/02-Basel.png) · [03 Cơ sở](powerbi-preview/03-Basel.png) · [04 Bất lợi](powerbi-preview/04-Basel.png)  
[05 Nghiêm trọng](powerbi-preview/05-Basel.png)

## Trình diễn trong 3 phút

1. [Kế hoạch vốn](https://susayold.github.io/basel-iii/#plan) — so sánh bổ sung vốn với giảm tăng trưởng. Mở [stress test](https://susayold.github.io/basel-iii/#stress) để tìm mức phát sinh nợ xấu đầu tiên làm mất ngưỡng vốn trong lưới.
2. [Cầu nối RWA](https://susayold.github.io/basel-iii/#bridge) — chọn khoản có biến động lớn rồi [thử đổi đầu vào](https://susayold.github.io/basel-iii/#loans) và đối chiếu kết quả với Excel.
3. [Công bố ngân hàng](https://susayold.github.io/basel-iii/#banks) — kiểm tra ngoại lệ VIB riêng lẻ năm 2021. [Tải bằng chứng](https://susayold.github.io/basel-iii/#proof) hoặc chạy lại bằng [CSV mẫu](examples/).

Danh mục dự phóng là giả lập và tách biệt với công bố ngân hàng. Chỉ áp dụng một phần quy tắc TT14 theo [bảng phạm vi](docs/rules.csv). CSV riêng chạy cục bộ bằng Python.

## Phân tích mở rộng và dữ liệu ngân hàng

Website *Basel Việt Nam* trình bày CAR thực tế và cơ cấu RWA theo nguồn, kế hoạch vốn cho một danh mục giả lập, phương pháp và ba bài thực hành.

- Phần [nghiên cứu mở rộng](https://susayold.github.io/basel-iii/research.html) dùng Techcombank hợp nhất 2024–2025. Vốn tự có tăng 19,7%, RWA tăng 26,1% và CAR công bố giảm 79 điểm cơ bản. [Xem báo cáo Techcombank, trang 5–6](https://techcombank.com/content/dam/techcombank/public-site/documents/car-disclosure-report-2h2025-final.pdf#page=5)
- Kế hoạch vốn ba năm mô phỏng nợ xấu, dự phòng, lợi nhuận, CET1, Tier 1 và CAR trên danh mục giả lập. Với tăng trưởng 15%/năm trong kịch bản bất lợi, CAR giảm dưới 11,5% từ năm hai. Bổ sung khoảng **8,70 tỷ đồng** trước năm một hoặc giới hạn tăng trưởng ở **11%/năm** giữ được ba ngưỡng vốn. [Cách tính và bài phỏng vấn](docs/ke-hoach-von-ba-nam.md) · [Checklist triển khai](docs/ke-hoach-nang-cap-rwa-car.md)

- Chuỗi **2021–2025** có đủ 5 kỳ cuối năm theo TT41 cho **VPBank, Techcombank, VIB và VietinBank**, ở cả cấp hợp nhất và riêng lẻ. CSV cũng có các quan sát giữa năm và công bố mới năm 2026. Mỗi dòng có URL gốc, trang PDF, SHA-256, phạm vi và khung báo cáo. [Dữ liệu CSV](data/bank-disclosures.csv)
- Website phân rã thay đổi CAR giữa từng cặp năm liền kề và trực tiếp từ 2021 đến 2025. Giữ RWA đầu kỳ khi đổi vốn, rồi giữ vốn cuối kỳ khi đổi RWA. Bảng, biểu đồ, câu trả lời phỏng vấn và `out/site/car-attribution.csv` dùng cùng kết quả. Bảng dữ liệu gốc trong phần phân tích dẫn thẳng đến PDF của cả năm kỳ. `out/site/annual-bank-disclosures.csv` có 40 dòng cuối năm, gồm cả hợp nhất và riêng lẻ. Bảng ghi CAR công bố riêng với cầu nối tái tính từ các số liệu chưa làm tròn tỷ lệ.
- Hai điểm cần đối chiếu ở VIB riêng lẻ. Cuối 2021, CAR công bố là 11,70%, tái tính 11,72%, tổng RWA công bố thấp hơn tổng cấu phần 488 tỷ VND. Giữa 2026 theo TT14, CAR tái tính khớp, tổng RWA công bố cao hơn tổng cấu phần 267,8715 tỷ VND. Pipeline giữ nguyên số và hiển thị ngoại lệ.
- VPBank hợp nhất cuối 2023 dùng công bố đúng kỳ với CAR 17,07%. Cột so sánh trong báo cáo Q4/2024 đưa mức 17,17%. VietinBank dùng báo cáo CAR đúng kỳ cho cả 5 năm. CAR hợp nhất 2022 và 2025 theo báo cáo đúng kỳ là 8,98% và 9,89%, còn các bản cáo bạch cập nhật ghi 8,99% và 9,91%. Tổng RWA VietinBank được lấy từ bảng công bố khi có sẵn và tính từ cấu phần cho các kỳ còn lại.
- PDF có lớp văn bản được phân tích theo bảng. PDF scan được đọc theo trang và cố định bằng SHA-256. Script yêu cầu đối chiếu lại khi bản scan thay đổi. Nguồn trùng kỳ, phạm vi và khung được kiểm tra giá trị trước khi hợp nhất.

Chạy `python scripts/build_site.py` rồi mở `out/site/index.html`. Bản dựng dùng dữ liệu đã lưu trong repo và chạy offline. Để tải lại các PDF chính thức và so sánh với snapshot, cài `pypdf==6.11.0` rồi chạy `python scripts/collect_disclosures.py --output bank-disclosures-rebuild.csv`. Có thể thêm `--pdf-dir <thư-mục>` để dùng bản PDF đã tải, đặt theo mã nguồn trong script.

Bộ nhập kiểm tra ngày theo thứ tự cột của bảng, không dựa vào ngày xuất hiện trong phần thuyết minh. Khi báo PDF chưa đủ byte hoặc thiếu dấu kết thúc, tải lại bản công bố đầy đủ; không cập nhật SHA-256 để bỏ qua lỗi. Nếu PDF scan đầy đủ nhưng SHA-256 đã khác, đối chiếu lại trang nguồn trước khi cập nhật bản chép số.

## Chạy trong một phút

Cần Python 3.11 trở lên. Mở terminal tại thư mục repo.

```text
python -m basel
python -m unittest discover -s tests -v
```

Mở `out/capital-lab.html` bằng trình duyệt để đổi tốc độ tăng trưởng hoặc mức giảm giá nhà. Báo cáo chạy offline và dùng kết quả do engine Python tính sẵn. Có thể tải cả bộ đầu ra `basel-capital-lab` từ [lượt kiểm tra GitHub Actions](https://github.com/susayold/basel-iii/actions/workflows/check.yml).

| Muốn xem | Mở tệp trong `out/` |
|---|---|
| Sổ danh mục mô phỏng ở hai kỳ | `snapshot-before.csv`, `snapshot-after.csv` |
| Công thức và điều khoản ở từng khoản | `loan-rwa-before.csv`, `loan-rwa-after.csv` |
| RWA thay đổi ở đâu | `movement-by-facility.csv`, `summary.json` |
| So sánh ba cơ cấu giải ngân và năm kịch bản giá nhà | `scenario-grid.csv`, `capital-lab.html` |
| Đối chiếu ba năm ở ba kịch bản và 31 mức tăng trưởng | `capital-plan.csv`, `capital-plan.json` |
| Tính lại CAR từ số công bố VPBank | `vpbank-car-check.csv` |

Dùng dữ liệu của bạn bằng `python -m basel --before before.csv --after after.csv --capital data/capital.json --out out`. Hai CSV dùng đúng header từ bản demo, với các giá trị tiền là số nguyên VND. Đọc [quy ước dữ liệu và phạm vi](docs/methodology.md) trước khi thay đầu vào.

## Học theo ba bài

1. Tính CCF, số dư tính rủi ro và RWA của một khoản doanh nghiệp.
2. Đổi định giá tài sản và tìm ngưỡng LTV làm hệ số rủi ro thay đổi.
3. Dùng cầu nối RWA, ba tỷ lệ vốn và kịch bản để bảo vệ một quyết định.

[Bài thực hành và đáp án](docs/learn.md) · [Phương pháp, điều khoản và nguồn](docs/methodology.md)

Mô hình bao phủ một phần phương pháp tiêu chuẩn tại Thông tư 14/2025/TT-NHNN. Đầu vào vốn, rủi ro thị trường, hoạt động và đối tác là giả định ngoại sinh. Dữ liệu công bố tổng hợp phục vụ đối chiếu CAR theo từng khung báo cáo.

## Kiểm tra ngược kế hoạch vốn nội bộ

[Thử trên website](https://susayold.github.io/labs/capital/) · [Mã Python](reverse_plan.py)

Chạy `python reverse_plan.py` từ thư mục gốc để ghi lại `reverse.json`. Chương trình gọi trực tiếp engine kế hoạch vốn ba năm của repo. Chín mức tăng trưởng 0, 5, 10, 11, 12, 15, 20, 25 và 30% kết hợp với ba mức tăng bao phủ nợ xấu (0, 5, 10 điểm phần trăm), ba mức giảm biên lợi nhuận trước dự phòng (0, 50, 100 bp) và 17 mức tăng tỷ lệ phát sinh nợ xấu (0–400 bp, bước 25). Cú sốc cộng vào từng năm của kịch bản bất lợi. Bao phủ dự phòng không đồng nghĩa với LGD.

Ở mức tăng trưởng 11%, không đổi bao phủ và biên, mức gốc đạt. Thêm 25 bp làm CAR năm hai xuống 11,4268% và năm ba còn 11,3508%. Nếu giữ tăng trưởng, cần bù 1.857.402.889 đồng từ đầu kỳ. Với cùng cú sốc, tăng trưởng 10% vẫn đạt. Mức 25 bp là điểm vi phạm đầu tiên đã thử trên lưới. Khi tăng trưởng 15%, mức gốc đã thiếu 8.696.415.933 đồng.

Phân biệt năm đầu vi phạm với năm thiếu nhiều vốn nhất. Đối chiếu số tiền bằng cách thử lại khi bớt một đồng. Tổ chức giả định cần trình ủy ban vốn cả phương án giảm tăng trưởng và huy động vốn, kiểm tra khả năng thực hiện trước kỳ vi phạm. Mô phỏng dùng ngưỡng và giả định của lab, không phải hồ sơ ICAAP đầy đủ. [Tham khảo BCBS về lập kế hoạch vốn](https://www.bis.org/committees/bcbs/basel-consolidated-guidelines/module/cad/10).
