# 01. Test chức năng Quản lý & Hàng đợi đơn hàng (`order_queue.py`)

## 1. Các thành phần chính
- `Order`: Lưu thông tin đơn hàng (`order_id`, `created_time`, `priority_level`, `delivery_deadline`, `weight`, `volume`, `destination`, `pickup_location`, `value`).
- `StandardOrderQueue`: Hàng đợi FIFO (danh sách liên kết) cho đơn tiêu chuẩn.
- `PriorityOrderQueue`: Hàng đợi ưu tiên (Binary Heap) cho đơn nhanh/hỏa tốc.
- `OrderDispatcher`: Bộ điều phối kết hợp cả 2 hàng đợi (`add_order`, `get_next_order`, `peek_next_order`).
- `load_orders_csv(filepath, graph=None)`: Đọc dữ liệu đơn hàng từ file CSV.

## 2. Yêu cầu dữ liệu đầu vào (CSV)
File CSV cần có dòng tiêu đề:
```text
order_id,created_time,priority_level,delivery_deadline,weight,volume,destination,pickup_location,value
```
- `order_id`: Chuỗi định danh duy nhất (vd: `ORD0001`).
- `created_time`, `delivery_deadline`: Số nguyên/thực (giây).
- `priority_level`: Số nguyên (`3` = ưu tiên cao nhất, `2` = trung bình, `1` = tiêu chuẩn).
- `weight`, `volume`, `value`: Số thực dương.
- `destination`, `pickup_location`: ID đỉnh (số nguyên) hoặc tên địa điểm trong `Graph`.

## 3. Ảnh hưởng của độ lớn dữ liệu ($N$ đơn hàng)
- **Đọc CSV (`load_orders_csv`)**: $O(N)$ thời gian và bộ nhớ.
- **Thêm/Lấy đơn (`OrderDispatcher`)**:
  - Đơn tiêu chuẩn (`StandardOrderQueue`): $O(1)$ cho cả `enqueue` và `dequeue`.
  - Đơn ưu tiên (`PriorityOrderQueue`): $O(\log N)$ cho `push` và `pop`.
- **Kết quả chạy thực tế** với bộ dữ liệu trong `testcases/`:
  - `test_orders_10.csv` (10 đơn): `~6.8 ms` (bao gồm chi phí khởi tạo lần đầu).
  - `test_orders_100.csv` (100 đơn): `~0.37 ms`.
  - `test_orders_1000.csv` (1000 đơn): `~2.62 ms`.

## 4. Ví dụ test
Chạy benchmark với 3 file CSV đã tạo:
```bash
python -c "
import time
from order_queue import load_orders_csv, OrderDispatcher

for path in ['testcases/test_orders_10.csv', 'testcases/test_orders_100.csv', 'testcases/test_orders_1000.csv']:
    t0 = time.perf_counter()
    orders = load_orders_csv(path)
    disp = OrderDispatcher()
    for o in orders:
        disp.add_order(o)
    popped = [disp.get_next_order() for _ in range(len(orders))]
    dt = (time.perf_counter() - t0) * 1000
    print(f'{path}: {len(popped)} đơn | đầu tiên={popped[0].order_id}(p={popped[0].priority_level}) | {dt:.2f} ms')
"
```
