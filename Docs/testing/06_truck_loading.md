# 06. Test chức năng Xếp hàng lên xe (`truck_loading.py`)

## 1. Các thành phần chính
- `CustomStack`: Ngăn xếp (LIFO) tự cài đặt bằng danh sách liên kết (`push`, `pop`, `peek`, `is_empty`, `size`).
- `knapsack_01(orders, max_capacity, scale)`: Quy hoạch động bài toán cái túi 0/1 chọn tập đơn tối ưu giá trị không vượt quá `max_capacity`.
- `knapsack_greedy(orders, max_capacity)`: Phiên bản tham lam theo tỷ lệ `value / weight`.
- `load_truck_for_route(truck_stack, selected_orders, route_vertices)`: Sắp xếp đơn theo thứ tự ngược lộ trình và đẩy vào `CustomStack` để khi `pop()` ở mỗi điểm dừng sẽ lấy đúng đơn cần giao (LIFO).
- `deliver_next_stop(truck_stack)`: Lấy đơn trên cùng ra giao.

## 2. Yêu cầu dữ liệu đầu vào
- `orders`: Danh sách `Order` có `weight > 0` và `value > 0`.
- `max_capacity`: Tải trọng tối đa của xe (kg, số thực dương).
- `route_vertices`: Thứ tự các đỉnh giao hàng từ `route_planner.py`.

## 3. Ảnh hưởng của độ lớn dữ liệu ($B$ đơn trong lô, tải trọng $W$)
- **`knapsack_01`**: Độ phức tạp $O(B \cdot W \cdot \text{scale})$.
  - Nếu `capacity` quá lớn (vd: `10000` kg) hoặc `scale` lớn, bảng DP sẽ tốn nhiều bộ nhớ và chậm hơn.
  - Với `batch=10` và `capacity=100` (mặc định của `main.py`), thuật toán chạy gần như tức thời.
- **`CustomStack` (`push`/`pop`)**: $O(1)$ cho mỗi thao tác.

## 4. Ví dụ test
```bash
python -c "
from order_queue import Order
from truck_loading import knapsack_01, CustomStack, load_truck_for_route, deliver_next_stop

orders = [
    Order('O1', 0, 1, 1000, 30.0, 0.5, 2, 0, 400),
    Order('O2', 0, 2, 1000, 50.0, 0.8, 5, 0, 600),
    Order('O3', 0, 3, 1000, 40.0, 0.6, 3, 0, 550),
]
selected, val, w = knapsack_01(orders, max_capacity=80.0)
print('Đã chọn:', [o.order_id for o in selected], '| giá trị:', val, '| nặng:', w)

stack = CustomStack()
load_truck_for_route(stack, selected, [o.destination for o in selected])
while not stack.is_empty():
    print('Giao:', deliver_next_stop(stack).order_id)
"
```
