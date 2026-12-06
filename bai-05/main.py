"""Chương trình menu dòng lệnh lịch sử ví ZaloPay. Chạy: python main.py"""
from vi_dien_tu import make_txs, make_big_txs, money, balance, largest_spend, add_tx, benchmark, recursion_fails

SIZES = (200, 400, 800)


def show_menu():
    """Có sẵn. In menu chính."""
    print()
    print("===== ZALOPAY - LỊCH SỬ VÍ =====")
    print("1. Xem số dư và khoản chi lớn nhất")
    print("2. Nạp hoặc chi")
    print("3. Nạp lịch sử dài (giả lập)")
    print("4. Đo đệ quy và vòng lặp")
    print("5. Thoát")


def summary(txs):
    """Chức năng 1: in "Số dư: <tiền> (tính bằng <cách>, <n> giao dịch)" và khoản chi lớn nhất."""
    current_balance, method = balance(txs)
    print(f"Số dư: {money(current_balance)} (tính bằng {method}, {len(txs)} giao dịch)")
    # Chỉ gọi largest_spend (đệ quy) khi lịch sử nằm trong ngưỡng an toàn
    if method == "đệ quy":
        biggest_tx = largest_spend(txs)
        if biggest_tx is None:
            print("Khoản chi lớn nhất: chưa có khoản chi")
        else:
            print(f"Khoản chi lớn nhất: {biggest_tx[0]} {money(biggest_tx[2])}")


def benchmark_menu():
    """Chức năng 4: bảng thời gian với n = 200, 400, 800 và kết quả thử đệ quy với 5.000 giao dịch."""
    print("n | đệ quy (ms) | vòng lặp (ms)")
    for size, rec_ms, loop_ms in benchmark(SIZES):
        print(f"{size} | {rec_ms:.3f} | {loop_ms:.3f}")
    status = "gặp RecursionError" if recursion_fails(5000) else "chạy được"
    print(f"Đệ quy với 5000 giao dịch: {status}")


def main():
    """Vòng lặp menu: đọc lựa chọn 1-5; lựa chọn sai in thông báo và hỏi lại."""
    txs = make_txs()
    while True:
        show_menu()
        try:
            choice = input("Chọn chức năng (1-5): ").strip()
        except EOFError:
            break

        try:
            if choice == "1":
                summary(txs)
            elif choice == "2":
                kind_text = input("Loại (NAP/CHI): ")
                amount_text = input("Số tiền (đồng): ")
                new_tx = add_tx(txs, kind_text, amount_text)
                current_balance, _ = balance(txs)
                print(f"Đã ghi {new_tx[0]}. Số dư: {money(current_balance)}")
            elif choice == "3":
                # Nạp lịch sử mẫu kèm 20.000 giao dịch giả lập (tổng 20.006 giao dịch)
                txs = make_txs() + make_big_txs(20000)
                print(f"Đã nạp lịch sử {len(txs)} giao dịch.")
            elif choice == "4":
                benchmark_menu()
            elif choice == "5":
                print("Đã đăng xuất ví. Tạm biệt!")
                break
            else:
                print("Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.")
        except ValueError as error:
            print(f"Lỗi: {error}")


if __name__ == "__main__":
    main()
