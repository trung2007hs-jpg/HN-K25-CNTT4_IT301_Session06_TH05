"""Chương trình menu dòng lệnh sao kê MB Bank. Chạy: python main.py"""
import sys
from sao_ke import make_txs, money, add_tx, latest_first, capacity_steps, benchmark

SIZES = (20000, 40000, 80000)


def show_menu():
    """Có sẵn. In menu chính."""
    print()
    print("===== MB BANK - SAO KÊ TÀI KHOẢN =====")
    print("1. Xem sao kê gần nhất")
    print("2. Ghi giao dịch")
    print("3. Quan sát dung lượng list")
    print("4. Đo bản cũ và bản mới")
    print("5. Thoát")


def _read_integer(prompt, error_message):
    """Đọc một số nguyên từ terminal và chuẩn hóa lỗi nhập."""
    raw_value = input(prompt).strip()
    try:
        return int(raw_value)
    except ValueError as error:
        raise ValueError(error_message) from error


def main():
    """Vòng lặp menu: đọc lựa chọn 1-5; lỗi dữ liệu in "Lỗi: <thông báo>"."""
    txs = make_txs()
    show_menu()

    while True:
        choice = input("Chọn chức năng (1-5): ").strip()
        match choice:
            case "1":
                try:
                    count = _read_integer("Số giao dịch: ", "Số giao dịch phải là số nguyên không âm")
                    for transaction in latest_first(txs, count):
                        code, content, amount = transaction
                        print(f"{code} | {content} | {money(amount)}")
                except ValueError as error:
                    print(f"Lỗi: {error}")
            case "2":
                content = input("Nội dung: ")
                amount_text = input("Số tiền (âm là tiền ra): ")
                try:
                    transaction = add_tx(txs, content, amount_text)
                    print(f"Đã ghi {transaction[0]}: {money(transaction[2])}.")
                except ValueError as error:
                    print(f"Lỗi: {error}")
            case "3":
                try:
                    count = _read_integer(
                        "Số phần tử: ",
                        "Số phần tử phải là số nguyên từ 1 đến 100",
                    )
                    for item_count, size_bytes in capacity_steps(count):
                        if item_count == 0:
                            print("số phần tử | getsizeof (byte)")
                        print(f"{item_count} | {size_bytes}")
                except ValueError as error:
                    print(f"Lỗi: {error}")
            case "4":
                print("n | insert(0) (ms) | đọc từ cuối (ms)")
                for size, slow_ms, fast_ms in benchmark(SIZES):
                    print(f"{size} | {slow_ms:.2f} | {fast_ms:.2f}")
            case "5":
                print("Cảm ơn quý khách đã sử dụng MB Bank!")
                break
            case _:
                print("Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.")
        show_menu()


if __name__ == "__main__":
    main()