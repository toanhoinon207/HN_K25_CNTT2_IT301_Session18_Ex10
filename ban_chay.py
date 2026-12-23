"""Báo cáo mẫu máy bán chạy của FPT Shop: viết lại hàm cũ chậm, giữ nguyên kết quả."""
import random
import timeit


def make_sales():
    """Có sẵn. Dữ liệu mẫu: các dòng bán (mã mẫu máy, số lượng dạng chữ) theo thứ tự hóa đơn."""
    return [("IP15-128", "2"), ("SS-A55", "1"), ("ip15-128", "1"), ("RN13", "x"), ("SS-A55", "2"),
            ("", "1"), ("OPPO-A3", "3"), ("RN13", "0"), ("RN13", "1")]


def slow_report(sales):
    """Có sẵn. Bản cũ (đúng nhưng chậm): dòng báo cáo theo số máy giảm dần, cùng số theo mã; rồi các dòng bỏ qua."""
    units, skipped = [], []
    for k, (model, qty) in enumerate(sales, 1):
        m, q = model.strip().upper(), qty.strip()
        if not m:
            skipped.append("Bỏ qua dòng %d: mã máy trống" % k)
        elif not q.isdigit() or int(q) == 0:
            skipped.append("Bỏ qua dòng %d: số lượng '%s' không hợp lệ" % (k, qty))
        else:
            units.extend([m] * int(q))  # mỗi máy bán ra là một phần tử
    rows = []
    for m in units:
        if all(r[0] != m for r in rows):
            rows.append([m, units.count(m)])  # đếm lại cả list cho mỗi mẫu máy
    for i in range(len(rows) - 1):  # Bubble sort không có cờ
        for j in range(len(rows) - 1 - i):
            a, b = rows[j], rows[j + 1]
            if (-a[1], a[0]) > (-b[1], b[0]):
                rows[j], rows[j + 1] = b, a
    return ["%d. %s: %d máy" % (k, m, c) for k, (m, c) in enumerate(rows, 1)] + skipped


def sales_report(sales):
    """Bản mới: cùng kết quả với slow_report trên mọi đầu vào, nhanh hơn nhiều."""
    totals = {}
    skipped = []

    for k, (model, qty) in enumerate(sales, 1):
        m = model.strip().upper()
        q = qty.strip()

        if not m:
            skipped.append("Bỏ qua dòng %d: mã máy trống" % k)

        elif not q.isdigit() or int(q) == 0:
            skipped.append("Bỏ qua dòng %d: số lượng '%s' không hợp lệ" % (k, qty))

        else:
            if m in totals:
                totals[m] += int(q)
            else:
                totals[m] = int(q)

    rows = []
    for model in totals:
        rows.append([model, totals[model]])

    for i in range(1, len(rows)):
        current = rows[i]
        j = i - 1

        while j >= 0:
            if rows[j][1] < current[1]:
                rows[j + 1] = rows[j]
                j -= 1

            elif rows[j][1] == current[1] and rows[j][0] > current[0]:
                rows[j + 1] = rows[j]
                j -= 1

            else:
                break

        rows[j + 1] = current

    result = []

    for i in range(len(rows)):
        model = rows[i][0]
        quantity = rows[i][1]
        result.append("%d. %s: %d máy" % (i + 1, model, quantity))

    result.extend(skipped)

    return result

def add_sale(sales, model, qty):
    """Có sẵn. Thêm một dòng bán (chưa kiểm tra, báo cáo sẽ kiểm tra); trả số dòng."""
    sales.append((model, qty))
    return len(sales)


def benchmark(sizes=(500, 1000, 2000)):
    """Mỗi n một dòng (n, ms bản cũ, ms bản mới): n dòng bán ngẫu nhiên của 50 mẫu máy (hạt giống 10)."""
    rows = []
    rng = random.Random(10)

    for size in sizes:
        data = []

        for i in range(size):
            model_number = rng.randint(0, 49)
            quantity = rng.randint(1, 5)

            model = "M%03d" % model_number
            qty = str(quantity)

            data.append((model, qty))

        old_time = timeit.timeit(lambda: slow_report(data), number=1) * 1000

        new_time = timeit.timeit(lambda: sales_report(data), number=1) * 1000

        rows.append((size, old_time, new_time))

    return rows