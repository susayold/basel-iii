# Bài thực hành RWA và CAR

Mỗi bài làm tay trước, rồi mở đầu ra để kiểm tra. Các đơn vị dưới đây là tỷ VND, trừ khi ghi khác.

## 1. Từ hợp đồng đến RWA

Một SME trong phạm vi Điều 19(1) có gốc 10, lãi đã hạch toán 0,1, bảo lãnh thực hiện hợp đồng ngoại bảng 2 và dự phòng cụ thể 0,5. Tính E và RWA. Sau đó đổi cam kết thành khoản cho vay không hủy ngang. Mức RWA thay đổi bao nhiêu?

<details><summary>Đáp án</summary>

Bảo lãnh thực hiện hợp đồng có CCF 50%. E là 11,1, phần ròng là 10,6 và RWA là **9,01**. Nếu CCF tăng lên 100%, E là 12,1, phần ròng là 11,6 và RWA là **9,86**, tăng **0,85**.

</details>

## 2. Khi nào giá nhà giảm làm CAR xấu đi?

Khoản vay mua nhà có gốc 2,4, định giá 3,2 và nguồn trả từ bên ngoài tài sản. Tính LTV và RWA trước/sau khi giá nhà giảm 20%. Giữ nguyên dư nợ và không có dự phòng trong bài này.

<details><summary>Đáp án</summary>

Ban đầu LTV là 75%, hệ số 40%, RWA **0,96**. Giá còn 2,56 thì LTV là 93,75%, hệ số lên 60% và RWA **1,44**, tăng **0,48**. Ở cấp danh mục, tổng RWA tăng làm mẫu số CAR lớn hơn khi vốn giữ nguyên.

</details>

## 3. Trình quyết định tăng trưởng

Chạy `python -m basel`. Trong dashboard, đặt tăng trưởng 15% và thử giá nhà giảm 0% rồi 20%. Kiểm cả CET1, Tier 1 và CAR. Mở `out/summary.json` để trả lời thêm vì sao CAR cuối kỳ có thể tăng dù RWA cũng tăng.

<details><summary>Đáp án và kiến nghị mẫu</summary>

Ở 0%, cả ba phương án đạt. Khi giá nhà giảm 20%, CAR lần lượt là **11,32%** (ưu tiên SME), **11,44%** (cân bằng) và **11,57%** (ưu tiên vay mua nhà). Chỉ phương án ưu tiên vay mua nhà đạt mục tiêu nội bộ 11,50% cùng hai ngưỡng vốn còn lại. Dư địa vốn theo CAR khoảng **0,78 tỷ**, hay **6,77 điểm cơ bản**. Mức tăng tối đa trên lưới lần lượt là 12%, 14% và 16%.

Trong bài tập, kiến nghị tăng **15%** với cơ cấu **20% SME, 15% bán lẻ và 65% vay mua nhà**, có rà soát biên vốn khi định giá thay đổi. Mức 16% trên lưới chỉ còn khoảng **0,32 điểm cơ bản** so với mục tiêu. Trước khi ra quyết định thực tế cần cân nhắc lợi nhuận, tập trung và nguồn vốn, nằm ngoài mô hình này.

Giữa hai kỳ, vốn làm CAR tăng khoảng **81,24 bp**, còn RWA làm giảm **58,89 bp** theo thứ tự cầu nối đã chọn. Ròng CAR tăng **22,35 bp**.

</details>
