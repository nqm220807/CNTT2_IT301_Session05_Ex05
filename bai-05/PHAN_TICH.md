# Phân tích và thiết kế: lịch sử ví ZaloPay

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| **1. Xem số dư và khoản chi lớn nhất** | Không cần nhập thêm (dùng danh sách `txs` hiện tại) | `Số dư: <tiền> (tính bằng <đệ quy/vòng lặp>, <n> giao dịch)`.<br>Nếu `len(txs) <= 500`, in thêm `Khoản chi lớn nhất: <mã> <tiền>`. | **Bẫy 1 (lịch sử dài > 500, ví dụ 20.006 hoặc 100.000 giao dịch)**: tự chuyển sang `vòng lặp`, không gọi `largest_spend`, không gặp `RecursionError`.<br>**Bẫy 3 (không có khoản chi)**: `largest_spend` trả `None`, in `Khoản chi lớn nhất: chưa có khoản chi`; nếu nhiều khoản chi bằng nhau, lấy khoản đứng trước. |
| **2. Nạp hoặc chi** | `kind_text` (`str`: `NAP`/`CHI`, không phân biệt hoa thường, cho phép khoảng trắng hai đầu), `amount_text` (`str` biểu diễn số nguyên dương) | Thêm `[mã, loại, số tiền]` vào cuối `txs` (mã `ZP` + 3 chữ số thứ tự), in `Đã ghi <mã>. Số dư: <tiền>`. | **Bẫy 4**:<br>- Loại khác `NAP`/`CHI` → `Lỗi: Loại phải là NAP hoặc CHI`<br>- Số tiền `<= 0`, số thực, chữ hoặc rỗng → `Lỗi: Số tiền phải là số nguyên dương`<br>- Chi vượt số dư → `Lỗi: Số dư không đủ: còn <tiền>` (chi đúng bằng số dư thì hợp lệ; khi lỗi, `txs` giữ nguyên). |
| **3. Nạp lịch sử dài (giả lập)** | Không cần nhập thêm | Tạo lịch sử mẫu kèm 20.000 giao dịch giả lập (`make_txs() + make_big_txs(20000)`), in `Đã nạp lịch sử 20006 giao dịch.` | **Bẫy 1**: sau khi nạp, các thao tác tính số dư (chức năng 1, 2) tự động chạy bằng vòng lặp, nhanh và an toàn. |
| **4. Đo đệ quy và vòng lặp** | Không cần nhập thêm (đo trên `SIZES = (200, 400, 800)` và thử `5000`) | In bảng `n \| đệ quy (ms) \| vòng lặp (ms)` với 3 dòng đo thời gian trung bình 1 lần chạy bằng `timeit`, và dòng `Đệ quy với 5000 giao dịch: gặp RecursionError`. | **Bẫy 2**: `net_rec` chỉ đệ quy theo chỉ số `i` (không cắt list), `net_loop` dùng vòng lặp; `recursion_fails(5000)` bắt `RecursionError` an toàn thay vì làm dừng chương trình. |
| **5. Thoát** | `choice = "5"` (`str`) | `Đã đăng xuất ví. Tạm biệt!` và thoát vòng lặp | — |
| **Menu chính sai** | `choice` ngoài `"1"`..`"5"` (`str`) | — | **Bẫy 5**: `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.` (quay lại menu chính, không dừng chương trình). |

## 2. Luồng chương trình

```text
Khởi tạo:
    txs ← make_txs()    // 6 giao dịch mẫu, số dư 411.000đ

Lặp vô hạn (while True):
    1. Gọi show_menu() để in menu chính 1..5.
    2. Đọc choice ← input("Chọn chức năng (1-5): ").strip()
       (Nếu gặp EOF thì thoát vòng lặp).
    3. Trong khối try:
        - Nếu choice == "1":
            Gọi summary(txs):
                (current_balance, method) ← balance(txs)
                In "Số dư: <money(current_balance)> (tính bằng <method>, <len(txs)> giao dịch)"
                Nếu method == "đệ quy":
                    biggest_tx ← largest_spend(txs)
                    Nếu biggest_tx is None:
                        In "Khoản chi lớn nhất: chưa có khoản chi"
                    Ngược lại:
                        In "Khoản chi lớn nhất: <biggest_tx[0]> <money(biggest_tx[2])>"

        - Nếu choice == "2":
            Đọc kind_text, amount_text
            new_tx ← add_tx(txs, kind_text, amount_text)
            (current_balance, _) ← balance(txs)
            In "Đã ghi <new_tx[0]>. Số dư: <money(current_balance)>"

        - Nếu choice == "3":
            txs ← make_txs() + make_big_txs(20000)
            In "Đã nạp lịch sử <len(txs)> giao dịch."

        - Nếu choice == "4":
            Gọi benchmark_menu():
                In tiêu đề "n | đệ quy (ms) | vòng lặp (ms)"
                Với mỗi (size, rec_ms, loop_ms) trong benchmark((200, 400, 800)):
                    In "<size> | <rec_ms:.3f> | <loop_ms:.3f>"
                Kiểm tra recursion_fails(5000) và in kết quả

        - Nếu choice == "5":
            In "Đã đăng xuất ví. Tạm biệt!"
            Thoát vòng lặp (break)

        - Ngược lại:
            In "Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5."

    4. Khối except ValueError as error:
        In "Lỗi: <error>" và tiếp tục vòng lặp.
```

## 3. Call stack của net_rec

Hình call stack với 3 giao dịch:

Giả sử `txs = [["ZP001", "NAP", 500000], ["ZP002", "CHI", 45000], ["ZP003", "CHI", 120000]]`:

```text
Chiều gọi xuống (đẩy khung vào stack)           Chiều trả về (rút khung khỏi stack)
---------------------------------------         ---------------------------------------
[Đỉnh stack]
┌────────────────────────────────────┐
│ net_rec(txs, i=3)  [i >= 3: cơ sở] │ ──────►  trả về 0
├────────────────────────────────────┤
│ net_rec(txs, i=2)  delta = -120000 │ ──────►  trả về -120000 + 0 = -120000
├────────────────────────────────────┤
│ net_rec(txs, i=1)  delta = -45000  │ ──────►  trả về -45000 + (-120000) = -165000
├────────────────────────────────────┤
│ net_rec(txs, i=0)  delta = +500000 │ ──────►  trả về 500000 + (-165000) = 335000
└────────────────────────────────────┘
[Đáy stack]
```

Số khung cùng lúc với n giao dịch, bộ nhớ phụ:

- Khi đạt tới trường hợp cơ sở (`i == n`), trên call stack tồn tại đồng thời **$n + 1$ khung** (`i = 0, 1, 2, ..., n`).
- Do `net_rec` truyền tham chiếu tới cùng list `txs` và chỉ tăng chỉ số `i` (không cắt list), mỗi khung chỉ lưu biến cục bộ hằng số $O(1)$. Vì vậy **bộ nhớ phụ là $O(n)$** (chi phí call stack tuyến tính theo số giao dịch).

`sys.getrecursionlimit()` trên máy của bạn: **`1000`**

- **Vì sao 5.000 giao dịch gây `RecursionError`:** Để tính `net_rec` cho 5.000 giao dịch, Python phải mở đồng thời **5.001 khung lời gọi** (cộng thêm một số khung gọi sẵn của chương trình chính). Con số này vượt xa giới hạn mặc định `1000` của trình thông dịch Python, nên khi chạm ngưỡng Python chủ động ngắt và ném ngoại lệ `RecursionError: maximum recursion depth exceeded`.

## 4. Đệ quy và vòng lặp

Phiên bản Python, máy đo: **Python 3.14.7, Windows 11 (AMD64)**

| n | Đệ quy (ms) | Vòng lặp (ms) |
|---|---|---|
| 200 | 0.022 | 0.008 |
| 400 | 0.065 | 0.032 |
| 800 | 0.126 | 0.030 |

*(Với `n = 5000`: `Đệ quy với 5000 giao dịch: gặp RecursionError`.)*

| Tiêu chí | Đệ quy | Vòng lặp |
|---|---|---|
| Thời gian | $O(n)$, nhưng chậm hơn vòng lặp khoảng 2–4 lần do chi phí tạo/hủy khung gọi hàm (function call overhead) ở mỗi phần tử. | $O(n)$, nhanh hơn đáng kể vì không có chi phí gọi hàm lặp lại. |
| Bộ nhớ phụ | $O(n)$ cho $n + 1$ khung nằm đồng thời trên call stack. | $O(1)$ (chỉ cần một biến tích lũy `total_balance` và biến chạy `tx`). |
| An toàn với lịch sử dài | Không an toàn: vượt ngưỡng `sys.getrecursionlimit()` (~1000) sẽ gây `RecursionError`. | An toàn tuyệt đối: xử lý mượt 20.000 đến 100.000+ giao dịch mà không lo tràn ngăn xếp. |

Vì sao không tăng giới hạn đệ quy:

1. **Nguy cơ tràn C stack và sập tiến trình (crash):** `sys.getrecursionlimit()` là chốt bảo vệ để Python báo lỗi `RecursionError` có kiểm soát trước khi ngăn xếp cấp hệ điều hành (C stack, mặc định trên Windows thường chỉ ~1 MB) bị tràn. Nếu gọi `sys.setrecursionlimit(100000)`, chương trình có thể bị **stack overflow / segmentation fault** và chết đột ngột, không thể dùng `try...except` để xử lý.
2. **Không có giới hạn trên cố định cho dữ liệu thực tế:** Lịch sử ví của cửa hàng có thể tăng từ 20.000 lên 100.000 hoặc hàng triệu giao dịch theo thời gian; việc nâng ngưỡng chỉ trì hoãn lỗi chứ không giải quyết triệt để.
3. **Kém hiệu quả về cả thời gian lẫn bộ nhớ:** Dù có tăng giới hạn, đệ quy tuyến tính vẫn chậm hơn vòng lặp vài lần và ngốn $O(n)$ bộ nhớ ngăn xếp trong khi vòng lặp chỉ tốn $O(1)$. Vì thế, giữ đệ quy trong vùng an toàn (`<= RECURSION_SAFE`) và chuyển sang vòng lặp cho lịch sử dài mới là giải pháp đúng đắn.
