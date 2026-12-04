"""Nghiệp vụ gợi ý combo trong ngân sách cho quán Cơm Tấm Phúc Lộc Thọ trên GrabFood.

Thực đơn là list các món [mã món, tên món, giá (đồng)]. Một combo là một tập các món khác nhau (mỗi món nhiều nhất một phần),
không rỗng, tổng giá không vượt ngân sách. Các hàm liệt kê, đếm combo viết bằng ĐỆ QUY.
"""
import timeit
from functools import lru_cache

SAMPLE_MENU = [
    ["CT01", "Cơm tấm sườn", 55000], ["CT02", "Cơm tấm sườn bì chả", 69000], ["CT03", "Canh khổ qua", 25000],
    ["CT04", "Trà đá", 5000], ["CT05", "Chả trứng thêm", 15000], ["CT06", "Nước sâm", 18000], ["CT07", "Sườn thêm", 30000],
]


def make_menu():
    """Có sẵn. Trả về bản sao thực đơn mẫu."""
    return [m[:] for m in SAMPLE_MENU]


def make_big_prices(n):
    """Có sẵn. Giá n món giả lập (đồng)."""
    return [5000 + (k * 7919) % 60 * 1000 for k in range(n)]


def money(amount):
    """Có sẵn. 99000 -> "99.000đ"."""
    return f"{amount:,}".replace(",", ".") + "đ"


def parse_budget(text):
    """Có sẵn. Ngân sách là số nguyên từ 10.000 đến 2.000.000; sai báo ValueError."""
    text = text.strip()
    if not text.isdigit() or not 10000 <= int(text) <= 2000000:
        raise ValueError("Ngân sách phải là số nguyên từ 10.000 đến 2.000.000")
    return int(text)


def count_combos_v1(prices, budget):
    """Đếm bằng cách xét đủ hai lựa chọn lấy/bỏ cho từng món."""
    def count_from(index, total):
        if index == len(prices):
            return 1 if 0 < total <= budget else 0

        # Mỗi món có hai nhánh: không chọn hoặc chọn món hiện tại.
        without_item = count_from(index + 1, total)
        with_item = count_from(index + 1, total + prices[index])
        return without_item + with_item

    return count_from(0, 0)


def count_combos_v2(prices, budget):
    """Đếm bằng đệ quy có ghi nhớ và bỏ nhánh chọn món vượt ngân sách."""
    @lru_cache(maxsize=None)
    def count_from(index, remaining):
        if index == len(prices):
            return 1

        # Nhánh không chọn món hiện tại.
        total = count_from(index + 1, remaining)

        # Giá món dương nên món đắt hơn phần ngân sách còn lại không thể được chọn.
        if prices[index] <= remaining:
            total += count_from(index + 1, remaining - prices[index])

        return total

    # Trừ tập rỗng vì combo bắt buộc phải có ít nhất một món.
    return count_from(0, budget) - 1


def best_combo(menu, budget):
    """Tìm combo tối ưu theo tổng tiền, số món và thứ tự món trong thực đơn."""
    best_items = []
    best_total = 0

    def search(index, chosen, total):
        nonlocal best_items, best_total

        if index == len(menu):
            if total == 0 or total > budget:
                return

            # So sánh theo tổng tiền, số món, sau đó là thứ tự chỉ số món.
            chosen_indices = tuple(chosen)
            best_indices = tuple(best_items)
            if (total > best_total or
                (total == best_total and len(chosen) < len(best_items)) or
                (total == best_total and len(chosen) == len(best_items)
                 and chosen_indices < best_indices)):
                best_total = total
                best_items = chosen[:]
            return

        # Bỏ món hiện tại.
        search(index + 1, chosen, total)

        # Chọn món hiện tại nếu không vượt ngân sách.
        price = menu[index][2]
        if total + price <= budget:
            chosen.append(index)
            search(index + 1, chosen, total + price)
            chosen.pop()

    search(0, [], 0)
    return [menu[index] for index in best_items]


def benchmark(sizes, budget=150000, number=1):
    """Đo thời gian hai giải pháp bằng timeit, trả về thời gian mili giây."""
    rows = []
    for size in sizes:
        prices = make_big_prices(size)
        time_v1 = timeit.timeit(lambda: count_combos_v1(prices, budget), number=number)
        time_v2 = timeit.timeit(lambda: count_combos_v2(prices, budget), number=number)
        rows.append((size, time_v1 * 1000 / number, time_v2 * 1000 / number))
    return rows
