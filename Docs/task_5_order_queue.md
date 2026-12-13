# TASK 5: HÀNG ĐỢI XỬ LÝ ĐƠN HÀNG (`order_queue.py`)

## 1. Bài toán và yêu cầu
Hệ thống cần tiếp nhận dòng đơn hàng từ tệp CSV (hoặc bộ sinh dữ liệu), phân loại và rút đơn điều phối sao cho các đơn có mức độ ưu tiên cao (`priority_level`: `3` = Hỏa tốc, `2` = Nhanh) luôn được xử lý trước đơn Tiêu chuẩn (`1`). Trong cùng nhóm ưu tiên, đơn tạo sớm hơn cần được xử lý trước.

---

## 2. So sánh cách làm và lựa chọn cấu trúc dữ liệu
Nhóm kết hợp hai cấu trúc dữ liệu tự cài đặt bên trong bộ điều phối `OrderDispatcher`:
- **`StandardOrderQueue` (Danh sách liên kết đơn có `head` và `tail`)**: Dùng cho đơn Tiêu chuẩn (`priority_level = 1`).
- **`PriorityOrderQueue` (Binary Max-Heap trên mảng)**: Dùng cho đơn Nhanh và Hỏa tốc (`priority_level >= EXPRESS_THRESHOLD = 2`).

| Cấu trúc so sánh | Thêm phần tử | Lấy phần tử kế tiếp | Lý do lựa chọn / không chọn |
| :--- | :--- | :--- | :--- |
| **Danh sách liên kết FIFO (Đã chọn cho đơn thường)** | $O(1)$ | $O(1)$ | Không phải dồn phần tử như `list.pop(0)` ($O(n)$). |
| **Binary Max-Heap (Đã chọn cho đơn ưu tiên)** | $O(\log n)$ | $O(\log n)$ | Nhanh vượt trội so với quét mảng $O(n)$ và cài đặt gọn hơn cây cân bằng. |
| Mảng Python (`list.pop(0)`) | $O(1)$ | $O(n)$ | Quá chậm với hàng chục nghìn đơn do phải dịch mảng mỗi lần lấy đầu. |
| Mảng giữ thứ tự (Sorted Array) | $O(n)$ | $O(1)$ | Tốn $O(n)$ dịch chuyển mỗi lần thêm đơn mới. |

---

## 3. Giải thích thuật toán và độ phức tạp
1. **Quy tắc so sánh 3 bậc (`_compare(order_a, order_b)`)**:
   - Bậc 1: `priority_level` lớn hơn đứng trước.
   - Bậc 2 (nếu cùng mức ưu tiên): `created_time` nhỏ hơn (tạo sớm hơn) đứng trước.
   - Bậc 3 (nếu trùng cả thời gian): `order_id` nhỏ hơn theo thứ tự từ điển đứng trước.
2. **Thao tác Heap**:
   - `push(order)`: Thêm vào cuối mảng `heap` ($O(1)$) rồi gọi `_sift_up` đẩy lên nút cha `(i - 1) // 2` tối đa $\lfloor \log_2 n \rfloor$ bước.
   - `pop()`: Lưu đỉnh gốc, đưa phần tử cuối lên gốc rồi gọi `_sift_down(0)` chọn con tốt hơn giữa `2*i + 1` và `2*i + 2` để đẩy xuống tối đa $\lfloor \log_2 n \rfloor$ bước.

- **Độ phức tạp**: `StandardOrderQueue` đạt $O(1)$ cho mọi thao tác; `PriorityOrderQueue` đạt $O(\log n)$ cho `push`/`pop` và $O(1)$ cho `peek`; `load_orders_csv` đạt $O(L)$ với $L$ là số dòng của tệp CSV.

---

## 4. Giải thích mã nguồn cài đặt
- **Lớp `Order` & `QueueNode`**: `Order` lưu 9 thuộc tính đơn hàng; nếu cột `value` bị bỏ trống, tự gán `10 * priority_level` để phục vụ bài toán Knapsack ở Task 6.
- **Lớp `StandardOrderQueue`**: Khi `dequeue` lấy ra phần tử cuối cùng (`self.head is None`), đồng bộ cập nhật `self.tail = None`.
- **Lớp `OrderDispatcher`**: Bọc cả `express_queue` và `standard_queue`, phân nhánh theo `EXPRESS_THRESHOLD = 2`. Hàm `get_next_order()` luôn rút cạn `express_queue` trước rồi mới rút `standard_queue`.
- **Đọc/Ghi CSV (`load_orders_csv`, `save_orders_csv`)**: `load_orders_csv` tự bỏ qua dòng trống, comment `#` và dòng tiêu đề; dùng `_resolve_vertex` chuyển cột `destination`/`pickup_location` từ số nguyên hoặc tên địa điểm (tra qua `graph.find_vertex_by_name`) thành ID đỉnh, đồng thời bỏ qua dòng lỗi định dạng mà không làm dừng chương trình.

---

## 5. Kết quả thử nghiệm và đánh giá
- **Kiểm thử đúng đắn (`order_queue.run_tests()`)**: Kiểm tra FIFO 100 đơn và kiểm tra `OrderDispatcher` với 5.000 đơn ngẫu nhiên. Kết quả: `order_queue: ĐẠT`.
- **Kết quả benchmark thực tế (`python test.py --quick --no-plot`):**

| $n$ đơn (Priority Queue) | Heap (s) | Duyệt mảng (s) | $n$ đơn (FIFO) | Liên kết (s) | `list.pop(0)` (s) |
| :---: | :---: | :---: | :---: | :---: | :---: |
| 1000 | 0,0023 | 0,0355 | 10000 | 0,0030 | 0,1365 |
| 2000 | 0,0046 | 0,1444 | 50000 | 0,0141 | 1,4205 |
| 5000 | 0,0155 | 0,8625 | -- | -- | -- |
| 20000 | 0,0896 | quá chậm | -- | -- | -- |

Với 50.000 đơn FIFO, danh sách liên kết nhanh hơn `list.pop(0)` khoảng $100$ lần. Khi chạy thử với 3 tệp dữ liệu trong `data/` (`test_orders_10.csv`, `test_orders_100.csv`, `test_orders_1000.csv`), `OrderDispatcher` nạp và rút hết lần lượt trong `6,79 ms`, `0,37 ms` và `2,62 ms`.

---

## Phụ lục: Vị trí trong báo cáo & Cấu trúc thư mục
- **Vị trí trong `BC_Nhom_2.tex`**: Mục **2.6 -- Task 5: Hàng đợi xử lý đơn hàng (`order_queue.py`)** (`2.6.1` – `2.6.5`).
- **Cấu trúc thư mục liên quan**:
```text
project-root/
│
├── order_queue.py           # File mã nguồn chính của nhiệm vụ này
├── graph.py                 # Tham chiếu đỉnh/địa điểm giao hàng
├── data/
│   ├── test_orders_10.csv   # Bộ test 10 đơn hàng
│   ├── test_orders_100.csv  # Bộ test 100 đơn hàng
│   └── test_orders_1000.csv # Bộ test 1000 đơn hàng
├── Docs/
│   ├── task_5_order_queue.md
│   └── testing/
│       └── 05_order_queue.md
└── test.py                  # File chạy test kiểm thử & benchmark
```
