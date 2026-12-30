# Phân tích: Ahamove Batch Import CLI

> Lưu ý: đề không kèm bản gốc `nhap_lo.py`/`kiem_tra.py`, nên tên hàm (ngoài `make_stock`, `normalize`), cách tách lô, thông báo ngoài đề (`Chức năng phải từ 1 đến 5`) và test là do mình tự đặt; có thể khác bản của thầy.

## 1. Input / Output

| Chức năng | Input | Output thường | Bẫy |
|---|---|---|---|
| 1. Xem mã đã nhập | không | `1. AH000101` ... rồi `Có 5 mã` | |
| 2. Kiểm tra lô | các mã cách nhau dấu phẩy | `Lô 3 mã: mã thứ 3 lặp lại mã thứ 1 (AH000201)` hoặc `Lô 2 mã: không có mã lặp` | `ah000201` và `AH000201` là một mã (bẫy 1); lô `201,202,203,202,201`: mã thứ 4 lặp mã thứ 2 (bẫy 2); **không** nhập vào hệ thống |
| 3. Nhập lô | như trên | `Đã nhập 2 mã, bỏ 3 mã trùng` và `Mã bị bỏ: ...` | mã lặp trong lô chỉ thêm một lần, mã đã có thì bỏ, mã bị bỏ theo thứ tự gặp (bẫy 3); lô rỗng hoặc có mã sai: báo lỗi, không nhập mã nào (bẫy 4) |
| 4. Tra một mã | một mã | `Mã AH000201 ở vị trí 6` hoặc `Chưa có mã AH999999` | mã sai dạng: `Lỗi: Mã đơn không hợp lệ: abc` |
| 5. Thoát | không | `Hệ thống có <n> mã. Tạm biệt!` | EOF cũng thoát |

Lỗi: `Lỗi: Mã đơn không hợp lệ: <chuỗi đã nhập>` và `Lỗi: Lô không có mã nào`. Lô chỉ toàn khoảng trắng hoặc dấu phẩy là "không có mã nào"; còn một đoạn rỗng giữa hai dấu phẩy khi lô có mã khác (như `AH000201,,AH000202`) bị tính là mã sai. `normalize` bỏ **mọi** khoảng trắng rồi viết hoa. Mã bị bỏ khi nhập: mỗi lần xuất hiện bị bỏ được liệt kê một lần (nên `a + b` bằng số mã của lô).

Luồng: `lặp: in menu → đọc lựa chọn → match: "1" xem | "2" kiểm tra lô | "3" nhập lô | "4" tra mã | "5" thoát | khác: báo lỗi`. Lỗi nghiệp vụ là `ValueError`, `main.py` bắt và in sau `Lỗi:`.

## 2. Các bước của `first_duplicate` và lưu đồ

- **B1** `seen = {}` (mã -> vị trí lần gặp đầu tiên).
- **B2** Duyệt các mã theo thứ tự, vị trí `p` từ 1.
- **B3** Mã đã có trong `seen` thì **dừng và trả** `(p, seen[mã], mã)` (lần lặp đầu tiên).
- **B4** Chưa có thì ghi `seen[mã] = p`, sang mã kế (tra **trước**, ghi **sau**, nên không tự trùng với chính nó).
- **B5** Hết lô: trả `None`.

Lưu đồ: `Bắt đầu → seen = {} → còn mã? —không→ trả None; —có→ mã đã trong seen? —có→ trả (p, seen[mã], mã); —không→ seen[mã] = p → quay lại`.

### Chạy tay lô `201, 202, 203, 202, 201` (mỗi mã là `AH000...`)

| p | Mã | Trong `seen`? | Việc làm | `seen` sau bước |
|---|---|---|---|---|
| 1 | 201 | chưa | ghi 201 → 1 | {201:1} |
| 2 | 202 | chưa | ghi 202 → 2 | {201:1, 202:2} |
| 3 | 203 | chưa | ghi 203 → 3 | {201:1, 202:2, 203:3} |
| 4 | 202 | **có** (vị trí 2) | **trả (4, 2, AH000202)** | dừng |

Kết quả: mã thứ 4 lặp lại mã thứ 2. Mã thứ 5 (201) không được xét vì đã dừng ở lần lặp đầu tiên.

## 3. Vì sao giữ song song `stock`, `known`, `positions`

| Cấu trúc | Trả lời câu hỏi | Cập nhật khi |
|---|---|---|
| `stock` (list) | "Thứ tự nhập là gì?" (chức năng 1, hiển thị theo thứ tự) | mỗi mã mới nhập: `append` |
| `known` (tập) | "Mã này đã có chưa?" trong O(1) (lọc trùng khi nhập lô) | mỗi mã mới nhập: `add` |
| `positions` (từ điển) | "Mã này ở vị trí mấy?" trong O(1) (chức năng 4) | mỗi mã mới nhập: `positions[mã] = len(stock)` |

Mỗi cấu trúc mạnh một việc: list giữ thứ tự nhưng tra chậm O(n); tập và từ điển tra nhanh nhưng không giữ vị trí hiển thị theo ý (tập không có thứ tự). Cả ba phải cập nhật **cùng lúc, trong cùng một chỗ** (`import_batch`), nếu quên một cái thì chúng lệch nhau (ví dụ có trong `stock` nhưng không có trong `known` thì mã bị nhập hai lần). Lưu ý trung thực: `positions` cũng đã trả lời được câu "đã có chưa" (`mã in positions`), nên `known` về mặt kỹ thuật thừa; mình giữ cả ba theo đề, đổi lại bộ nhớ nhiều hơn một chút.

## 4. Số phép so và Big-O

- **Bản cũ**, lô 200.000 mã không lặp: mã thứ `p` được so với `p - 1` mã đứng trước, tổng `0 + 1 + ... + 199.999 = n(n-1)/2` = **19.999.900.000** (khoảng 2 × 10¹⁰) phép so. Cộng thêm so với list của hệ thống.
- **Bản mới**: mỗi mã tra một lần trong từ điển/tập (O(1) trung bình), tổng 200.000 lần tra + ghi. Đo thực tế kiểm tra lô + nhập lô 200.000 mã dưới 2 giây (xem `kiem_tra.py`; bạn chạy lại trên máy mình).

| Việc | Cách cũ | Cách mới |
|---|---|---|
| Kiểm tra lô (n mã) | O(n²) | **O(n)** |
| Nhập lô (n mã, hệ thống có s mã) | O(n² + n·s) (so với các mã trước và với cả hệ thống) | **O(n)** |
| Tra một mã | O(s) (duyệt list) | **O(1)** trung bình (từ điển) |

(Cách mới tốn thêm O(n) bộ nhớ cho từ điển/tập.)

## 5. Kiểm tra

`python kiem_tra.py` đạt cả 4 mục: chuẩn hóa + kiểm tra lô + bẫy 1-2; nhập lô, tra mã + bẫy 3-4 (lô sai không đổi dữ liệu); 200.000 mã + quét `ast` bảo đảm `find_code` không duyệt list; chạy `main.py` với dữ liệu sai.
