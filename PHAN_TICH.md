

# Phân tích và thiết kế: báo cáo bán chạy FPT Shop

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| `make_sales()` | Không có | Danh sách các dòng bán `(model, qty)` | Không có |
| `sales_report(sales)` | `sales`: list các tuple `(model, qty)`, kiểu chuỗi | Danh sách chuỗi báo cáo, xếp số lượng giảm dần, cùng số lượng thì mã máy tăng dần | Mã máy trống: `Bỏ qua dòng k: mã máy trống`; số lượng rỗng, không phải số nguyên dương: `Bỏ qua dòng k: số lượng 'qty' không hợp lệ` |
| `slow_report(sales)` | `sales`: list các tuple `(model, qty)` | Kết quả báo cáo giống `sales_report()` | Các dòng không hợp lệ được bỏ qua và ghi thông báo |
| `add_sale(sales, model, qty)` | `sales`: list; `model`, `qty`: chuỗi | Thêm dòng bán và trả về vị trí dòng vừa thêm | Không kiểm tra dữ liệu tại bước thêm; dữ liệu sai được phát hiện khi xem báo cáo |
| `benchmark(sizes)` | `sizes`: tuple hoặc list các số nguyên | Danh sách `(n, thời gian bản cũ, thời gian bản mới)` | Không có |

**Quy tắc xử lý dữ liệu:**

- Mã máy được loại bỏ khoảng trắng đầu/cuối và chuyển thành chữ in hoa.
- Số lượng được loại bỏ khoảng trắng đầu/cuối trước khi kiểm tra.
- Số lượng phải là số nguyên dương.
- Nếu mã máy trống, ưu tiên thông báo mã máy trống, không kiểm tra số lượng nữa.
- Các dòng lỗi được giữ nguyên thứ tự xuất hiện trong dữ liệu đầu vào.
- Danh sách đầu vào không bị thay đổi khi tạo báo cáo.

## 2. Luồng chương trình

1. Khởi tạo danh sách bán hàng bằng `make_sales()`.
2. Hiển thị menu chính.
3. Người dùng chọn chức năng:
   - **Chức năng 1:** Gọi `sales_report(sales)`, sau đó in báo cáo.
   - **Chức năng 2:** Nhập mã máy và số lượng, gọi `add_sale()` để thêm dòng bán.
   - **Chức năng 3:** Gọi `benchmark((500, 1000, 2000))` để so sánh tốc độ hai phiên bản.
   - **Chức năng 4:** In `Tạm biệt!` và kết thúc chương trình.
4. Nếu lựa chọn không hợp lệ, in thông báo lỗi và quay lại menu.

## 3. Vì sao slow_report chậm

Bản cũ sử dụng danh sách `units` để lưu từng chiếc máy bán ra.

Ví dụ:

```python
("IP15-128", "3")
```

Được mở rộng thành:

```python
["IP15-128", "IP15-128", "IP15-128"]
```

Cách này làm bộ nhớ tăng theo tổng số máy bán ra, không chỉ theo số dòng bán.

**Các nguyên nhân gây chậm:**

1. `units.extend([m] * int(q))`: tạo thêm một phần tử cho từng chiếc máy bán.
2. `all(r[0] != m for r in rows)`: tìm xem mẫu máy đã xuất hiện chưa bằng cách duyệt các mẫu đã tổng hợp.
3. `units.count(m)`: mỗi lần đếm một mẫu máy lại duyệt toàn bộ danh sách `units`.
4. Bubble Sort: sắp xếp các mẫu máy bằng nhiều vòng lặp lồng nhau.

Gọi:

- \(n\): số dòng bán.
- \(U\): tổng số máy bán hợp lệ.
- \(m\): số mẫu máy khác nhau.
- \(s\): số dòng không hợp lệ.

Độ phức tạp thời gian:

| Công việc | Độ phức tạp |
|---|---:|
| Duyệt dữ liệu đầu vào và mở rộng `units` | \(O(n+U)\) |
| Tìm mẫu máy và đếm bằng `all()` và `count()` | \(O(U \times m)\) |
| Bubble Sort | \(O(m^2)\) |
| Tổng thể | \(O(n+U \times m+m^2)\) |

Độ phức tạp bộ nhớ: \(O(U+m+s)\), chủ yếu do danh sách `units` chứa từng chiếc máy.

**Điểm nghẽn chính:** `units.count(m)` phải duyệt lại toàn bộ danh sách cho từng mẫu máy. Khi số lượng máy tăng, công việc đếm lặp lại rất nhiều lần.

## 4. Thiết kế sales_report và vì sao cùng kết quả

### 4.1. Ý tưởng

Bản mới sử dụng `dict` để lưu tổng số lượng của từng mẫu máy thay vì tạo danh sách chứa từng chiếc máy.

Ví dụ:

Dữ liệu đầu vào:

```python
[
    ("IP15-128", "2"),
    ("SS-A55", "1"),
    ("ip15-128", "1")
]
```

Sau khi chuẩn hóa và cộng dồn:

```python
{
    "IP15-128": 3,
    "SS-A55": 1
}
```

Mỗi mẫu máy chỉ có một khóa trong `dict`.

### 4.2. Các bước thực hiện

1. Khởi tạo `totals = {}` để lưu tổng số lượng từng mẫu máy.
2. Khởi tạo `skipped = []` để lưu thông báo các dòng không hợp lệ.
3. Duyệt từng dòng bán:
   - Chuẩn hóa mã máy bằng `strip().upper()`.
   - Chuẩn hóa số lượng bằng `strip()`.
   - Kiểm tra mã máy trống.
   - Kiểm tra số lượng có phải số nguyên dương hay không.
   - Nếu hợp lệ, cộng số lượng vào `totals`.
   - Nếu không hợp lệ, thêm thông báo vào `skipped`.
4. Chuyển dữ liệu trong `totals` thành danh sách `rows`.
5. Dùng Insertion Sort để sắp xếp:
   - Số lượng giảm dần.
   - Nếu số lượng bằng nhau, mã máy tăng dần.
6. Định dạng kết quả thành chuỗi.
7. Nối các thông báo trong `skipped` vào cuối kết quả.

### 4.3. Vì sao kết quả giống slow_report?

Hai phiên bản đều thực hiện cùng quy tắc:

- Chuẩn hóa mã máy giống nhau.
- Kiểm tra số lượng bằng `isdigit()` và `int(q) == 0` giống nhau.
- Cộng tổng số lượng của các mã máy giống nhau.
- Sắp xếp theo số lượng giảm dần.
- Nếu số lượng bằng nhau, sắp xếp mã máy theo thứ tự tăng dần.
- Giữ thứ tự các thông báo lỗi theo dữ liệu đầu vào.

Điểm khác biệt chỉ nằm ở cách lưu và đếm số lượng. Bản cũ mở rộng từng chiếc máy, bản mới cộng dồn trực tiếp.

### 4.4. Độ phức tạp bản mới

| Công việc | Độ phức tạp |
|---|---:|
| Duyệt và kiểm tra n dòng | \(O(n)\) trung bình |
| Cộng dồn bằng dict | \(O(n)\) trung bình |
| Chuyển dict sang list | \(O(m)\) |
| Insertion Sort | \(O(m^2)\) |
| Định dạng kết quả | \(O(m+s)\) |
| Tổng thể | \(O(n+m^2+s)\) |

Bộ nhớ phụ: \(O(m+s)\).

**Lý do chọn Insertion Sort:**

Đề bài giới hạn tối đa 200 mẫu máy khác nhau. Với số lượng phần tử nhỏ như vậy, Insertion Sort dễ triển khai, dễ kiểm tra và đủ nhanh. Thuật toán cũng không cần sử dụng `sort()` hoặc `sorted()`.

### 4.5. So sánh hai giải pháp

| Tiêu chí | slow_report | sales_report |
|---|---|---|
| Cách đếm | Mở rộng từng chiếc rồi dùng `count()` | Cộng dồn bằng `dict` |
| Bộ nhớ | Phụ thuộc tổng số máy bán \(U\) | Phụ thuộc số mẫu máy \(m\) |
| Sắp xếp | Bubble Sort | Insertion Sort |
| Độ phức tạp chính | \(O(U \times m)\) | \(O(n+m^2)\) |
| Kết quả | Báo cáo và thông báo lỗi | Giống bản cũ |

## 5. Bảng số đo trên máy của bạn

| n | bản cũ (ms) | bản mới (ms) |
|---:|---:|---:|
| 500 | 3.841 | 0.149 |
| 1000 | 4.195 | 0.274 |
| 2000 | 21.831 | 1.270 |

**Phiên bản Python, máy đo:**

- Python: Python 3.15.3
- CPU: Intel(R) Core(TM) 5 120U
- RAM: 15.63GB
- Hệ điều hành: Microsoft Windows 11 Home Single Language 10.0.26300

Chọn chức năng `3`.

## 6. Nghiên cứu mở rộng: collections.Counter

### 6.1. Counter là gì?

`collections.Counter` là một lớp kế thừa từ `dict`, dùng để đếm số lần xuất hiện của các phần tử có thể băm được (hashable).

Ví dụ:

```python
from collections import Counter

models = ["IP15-128", "SS-A55", "IP15-128", "RN13"]

counts = Counter(models)

print(counts)
```

Kết quả:

```python
Counter({
    "IP15-128": 2,
    "SS-A55": 1,
    "RN13": 1
})
```

### 6.2. Phương thức most_common()

`most_common()` trả về danh sách các phần tử và số lần xuất hiện, được xếp theo số lần xuất hiện giảm dần.

Ví dụ:

```python
from collections import Counter

counts = Counter(["IP15-128", "SS-A55", "IP15-128", "RN13"])

print(counts.most_common())
```

Kết quả:

```python
[
    ("IP15-128", 2),
    ("SS-A55", 1),
    ("RN13", 1)
]
```

### 6.3. Thứ tự khi số lượng bằng nhau

Theo tài liệu Python, nếu hai phần tử có cùng số lần xuất hiện, `most_common()` giữ thứ tự phần tử được gặp lần đầu.

Điều này có nghĩa là `most_common()` không tự động sắp xếp mã máy theo thứ tự alphabet khi số lượng bằng nhau.

Ví dụ:

```python
from collections import Counter

counts = Counter(["SS-A55", "IP15-128", "SS-A55", "IP15-128"])

print(counts.most_common())
```

Hai mã có cùng số lượng. `SS-A55` xuất hiện trước nên được xếp trước.

Trong khi yêu cầu bài tập cần mã máy tăng dần khi số lượng bằng nhau. Vì vậy, nếu sử dụng `Counter`, cần sắp xếp lại kết quả theo cả hai tiêu chí.

### 6.4. Có thể dùng Counter trong bài này không?

Có thể dùng `Counter` để thay thế phần cộng dồn số lượng:

```python
from collections import Counter

totals = Counter()

totals["IP15-128"] += 2
totals["SS-A55"] += 1
totals["IP15-128"] += 1
```

Tuy nhiên, vẫn phải xử lý riêng:

- Chuẩn hóa mã máy.
- Kiểm tra số lượng hợp lệ.
- Lưu thông báo lỗi.
- Sắp xếp theo hai tiêu chí của đề bài.

### 6.5. Kết luận nghiên cứu

`Counter` giúp viết chương trình đếm ngắn gọn và dễ đọc. Về bản chất, nó là một dạng `dict` chuyên dùng cho việc đếm.

Trong bài tập này, sử dụng `dict` thông thường giúp hiểu rõ cách lưu khóa và cộng dồn số lượng. Dù sử dụng `Counter` hay `dict`, vẫn cần giải quyết yêu cầu sắp xếp mã máy tăng dần khi số lượng bằng nhau.

**Nguồn đã đọc:**

- Python Software Foundation, *collections — Container datatypes*: https://docs.python.org/3/library/collections.html
  - Phần `Counter objects`.
  - Phần `most_common()`.
  - Tài liệu mô tả thứ tự các phần tử có cùng số lượng.