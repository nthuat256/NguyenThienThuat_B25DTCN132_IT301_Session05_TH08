"""Chương trình menu dòng lệnh gợi ý combo GrabFood. Chạy: python main.py"""
from combo import make_menu, money, parse_budget, count_combos_v1, count_combos_v2, best_combo, benchmark

SIZES = (16, 18, 20)


def show_menu():
    """Có sẵn. In menu chính."""
    print()
    print("===== GRABFOOD - CƠM TẤM PHÚC LỘC THỌ =====")
    print("1. Xem thực đơn")
    print("2. Gợi ý combo sát ngân sách")
    print("3. Đếm số combo trong ngân sách")
    print("4. Đo so sánh hai giải pháp")
    print("5. Thoát")


def show_items(menu):
    """In các món theo thứ tự trong thực đơn."""
    for item in menu:
        print(f"{item[0]} | {item[1]} | {money(item[2])}")


def show_best_combo(menu):
    """Nhập ngân sách và in combo phù hợp nhất."""
    budget = parse_budget(input("Ngân sách (đồng): "))
    result = best_combo(menu, budget)
    if not result:
        print("Không có món nào vừa ngân sách.")
        return

    total = sum(item[2] for item in result)
    names = ", ".join(item[1] for item in result)
    print(f"Combo {money(total)} ({len(result)} món): {names}")


def count_menu(menu):
    """Chọn giải pháp đếm và nhập ngân sách."""
    print("1. Giải pháp 1  2. Giải pháp 2")
    choice = input("Chọn giải pháp: ").strip()
    if choice not in ("1", "2"):
        print("Lựa chọn không hợp lệ.")
        return

    budget = parse_budget(input("Ngân sách (đồng): "))
    prices = [item[2] for item in menu]
    if choice == "1":
        result = count_combos_v1(prices, budget)
    else:
        result = count_combos_v2(prices, budget)
    print(f"Có {result} combo trong {money(budget)}.")


def show_benchmark():
    """Đo hai giải pháp với 16, 18 và 20 món."""
    print("số món | giải pháp 1 (ms) | giải pháp 2 (ms)")
    for size, time_v1, time_v2 in benchmark(SIZES, 150000, 1):
        print(f"{size} | {time_v1:.2f} | {time_v2:.2f}")


def main():
    """Vòng lặp menu: lỗi dữ liệu được báo và chương trình tiếp tục chạy."""
    menu = make_menu()
    while True:
        show_menu()
        try:
            choice = input("Chọn chức năng (1-5): ").strip()

            if choice == "1":
                show_items(menu)
            elif choice == "2":
                show_best_combo(menu)
            elif choice == "3":
                count_menu(menu)
            elif choice == "4":
                show_benchmark()
            elif choice == "5":
                print("Chúc ngon miệng!")
                break
            else:
                print("Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.")
        except ValueError as error:
            print(f"Lỗi: {error}")
        except EOFError:
            print("Chúc ngon miệng!")
            break


if __name__ == "__main__":
    main()
