# Vietnam Credit RWA & Capital Planning

Bài lab **Basel / Capital Governance** dùng danh mục ngân hàng giả định để đi từ từng khoản vay đến RWA, tỷ lệ vốn và quyết định tăng trưởng. Kịch bản đặt câu hỏi **với mục tiêu CAR nội bộ 11,50%, phương án tăng dư nợ 15% nào còn đạt khi giá nhà giảm 20%?**

## Website và dữ liệu ngân hàng

Website *Basel Việt Nam* trình bày CAR thực tế và cơ cấu RWA theo nguồn, kế hoạch vốn cho một danh mục giả lập, phương pháp và ba bài thực hành.

- Dữ liệu gồm **22 quan sát** từ **6 PDF chính thức** của Techcombank, VietinBank, VIB và VPBank. Có **10 quan sát tái tính được CAR**. Mỗi dòng ghi phạm vi, khung báo cáo, trang PDF và SHA-256. [Dữ liệu CSV](data/bank-disclosures.csv)
- CAR riêng lẻ VIB ngày 30/06/2026 khớp số công bố. Tổng RWA công bố cao hơn tổng các cấu phần đã quy đổi 267,8715 tỷ VND. Pipeline giữ hai số gốc và đánh dấu chênh lệch. Hai quan sát VietinBank cùng ngày dùng tổng RWA tính từ cấu phần vì bảng công bố trình bày RWA tín dụng và vốn yêu cầu cho hoạt động, thị trường.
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
