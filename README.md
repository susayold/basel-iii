# Vietnam Credit RWA & Capital Planning

Bài lab **Basel / Capital Governance** dùng danh mục ngân hàng giả định để đi từ từng khoản vay đến RWA, tỷ lệ vốn và quyết định tăng trưởng. Kịch bản đặt câu hỏi **với mục tiêu CAR nội bộ 11,50%, phương án tăng dư nợ 15% nào còn đạt khi giá nhà giảm 20%?**

## Website và dữ liệu ngân hàng

Website *Basel Việt Nam* trình bày CAR thực tế và cơ cấu RWA theo nguồn, kế hoạch vốn cho một danh mục giả lập, phương pháp và ba bài thực hành.

- Chuỗi **2021–2025** có đủ 5 kỳ cuối năm theo TT41 cho **VPBank, Techcombank và VIB**, ở cả cấp hợp nhất và riêng lẻ. Các quan sát giữa năm, công bố mới năm 2026 và chuỗi CAR của VietinBank đủ 5 năm có trong CSV. Mỗi dòng có URL gốc, trang PDF, SHA-256, phạm vi và khung báo cáo. [Dữ liệu CSV](data/bank-disclosures.csv)
- Website cho đổi chỉ tiêu CAR, vốn tự có và RWA, xem độ phủ theo năm, đọc cơ cấu RWA và lượng hóa ảnh hưởng của vốn/RWA đến CAR khi có hai kỳ cách nhau 12 tháng và cùng khung báo cáo.
- Hai điểm cần đối chiếu ở VIB riêng lẻ. Cuối 2021, CAR công bố là 11,70%, tái tính 11,72%, tổng RWA công bố thấp hơn tổng cấu phần 488 tỷ VND. Giữa 2026 theo TT14, CAR tái tính khớp, tổng RWA công bố cao hơn tổng cấu phần 267,8715 tỷ VND. Pipeline giữ nguyên số và hiển thị ngoại lệ.
- VPBank hợp nhất cuối 2023 dùng công bố đúng kỳ với CAR 17,07%. Cột so sánh trong báo cáo Q4/2024 đưa mức 17,17%. VietinBank có CAR đủ 5 năm. Các kỳ cuối năm chưa có cấu phần trong nguồn đã thu thập. Dùng cáo bạch cập nhật 03/2025 cho kỳ 2022 và 11/2026 cho kỳ 2024 do có khác biệt với các bản trước. Hai quan sát VietinBank giữa 2026 dùng tổng RWA tính từ cấu phần.
- PDF có lớp văn bản được phân tích theo bảng. PDF scan được đọc theo trang và cố định bằng SHA-256. Script yêu cầu đối chiếu lại khi bản scan thay đổi. Nguồn trùng kỳ, phạm vi và khung được kiểm tra giá trị trước khi hợp nhất.

Chạy `python scripts/build_site.py` rồi mở `out/site/index.html`. Bản dựng dùng dữ liệu đã lưu trong repo và chạy offline. Để tải lại các PDF chính thức và tái tạo CSV, cài `pypdf==6.11.0` rồi chạy `python scripts/collect_disclosures.py`.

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
| Tính lại CAR từ số công bố VPBank | `vpbank-car-check.csv` |

Dùng dữ liệu của bạn bằng `python -m basel --before before.csv --after after.csv --capital data/capital.json --out out`. Hai CSV dùng đúng header từ bản demo, với các giá trị tiền là số nguyên VND. Đọc [quy ước dữ liệu và phạm vi](docs/methodology.md) trước khi thay đầu vào.

## Học theo ba bài

1. Tính CCF, số dư tính rủi ro và RWA của một khoản doanh nghiệp.
2. Đổi định giá tài sản và tìm ngưỡng LTV làm hệ số rủi ro thay đổi.
3. Dùng cầu nối RWA, ba tỷ lệ vốn và kịch bản để bảo vệ một quyết định.

[Bài thực hành và đáp án](docs/learn.md) · [Phương pháp, điều khoản và nguồn](docs/methodology.md)

Mô hình bao phủ một phần phương pháp tiêu chuẩn tại Thông tư 14/2025/TT-NHNN. Đầu vào vốn, rủi ro thị trường, hoạt động và đối tác là giả định ngoại sinh. Dữ liệu công bố tổng hợp phục vụ đối chiếu CAR theo từng khung báo cáo.
