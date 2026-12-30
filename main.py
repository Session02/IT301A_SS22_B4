"""Ahamove Batch Import CLI."""
from nhap_lo import (make_stock, build_index, check_batch, import_batch, find_code, normalize)


def read_line(prompt):
    try:
        return input(prompt).strip()
    except EOFError:
        return None


def show_menu():
    print("===== AHAMOVE - NHẬP LÔ MÃ ĐƠN =====")
    print("1. Xem các mã đã nhập")
    print("2. Kiểm tra lô")
    print("3. Nhập lô")
    print("4. Tra một mã")
    print("5. Thoát")


def view_stock(stock):
    for index, code in enumerate(stock, start=1):
        print(f"{index}. {code}")
    print(f"Có {len(stock)} mã")


def check(text):
    try:
        print(check_batch(text or ""))
    except ValueError as error:
        print(f"Lỗi: {error}")


def do_import(stock, known, positions, text):
    try:
        added, skipped = import_batch(stock, known, positions, text or "")
    except ValueError as error:
        print(f"Lỗi: {error}")
        return
    print(f"Đã nhập {len(added)} mã, bỏ {len(skipped)} mã trùng")
    if skipped:
        print("Mã bị bỏ: " + ", ".join(skipped))


def look_up(positions, text):
    try:
        position = find_code(positions, text or "")
        code = normalize(text or "")
    except ValueError as error:
        print(f"Lỗi: {error}")
        return
    if position is None:
        print(f"Chưa có mã {code}")
    else:
        print(f"Mã {code} ở vị trí {position}")


def main():
    stock = make_stock()
    known, positions = build_index(stock)
    while True:
        show_menu()
        choice = read_line("Chọn chức năng (1-5): ")
        match choice:
            case "1":
                view_stock(stock)
            case "2":
                check(read_line("Các mã (cách nhau bởi dấu phẩy): "))
            case "3":
                do_import(stock, known, positions, read_line("Các mã (cách nhau bởi dấu phẩy): "))
            case "4":
                look_up(positions, read_line("Mã cần tra: "))
            case "5" | None:
                print(f"Hệ thống có {len(stock)} mã. Tạm biệt!")
                break
            case _:
                print("Lỗi: Chức năng phải từ 1 đến 5")
        print()


if __name__ == "__main__":
    main()
