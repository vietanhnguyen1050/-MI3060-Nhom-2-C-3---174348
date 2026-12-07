# 07. Test chức năng Theo dõi trạng thái đơn hàng (`order_tracking.py`)

## 1. Các thành phần chính
- `StatusHistory`: Danh sách liên kết đơn lưu chuỗi sự kiện trạng thái của một đơn hàng (`append_status`, `current_status`, `get_full_history`).
- `CustomHashTable`: Bảng băm tự cài đặt (Separate Chaining + tự động resize khi load factor cao) ánh xạ `order_id` $\rightarrow$ `TrackedOrder`.
- `OrderTrackingSystem`: Giao diện chính gồm `create_order`, `update_order_status`, `track_order`, `current_status`, `print_timeline`, `count_by_status`.
- `STATUS_FLOW`: Chuỗi trạng thái chuẩn (`CREATED`, `QUEUED`, `ASSIGNED`, `LOADED`, `IN_TRANSIT`, `DELIVERED`, `FAILED`).

## 2. Yêu cầu dữ liệu đầu vào
- `order_id`: Chuỗi duy nhất (làm khóa trong `CustomHashTable`).
- `status`: Phải nằm trong `STATUS_FLOW`.
- `timestamp`: Số nguyên/thực tăng dần theo tiến trình sự kiện.

## 3. Ảnh hưởng của độ lớn dữ liệu ($N$ đơn hàng)
- **Tra cứu & Cập nhật (`track_order`, `update_order_status`)**: $O(1)$ trung bình nhờ `CustomHashTable`.
- **Mở rộng bảng băm (`_resize`)**: $O(N)$ khi số phần tử vượt ngưỡng load factor, nhưng chi phí trung bình (amortized) vẫn là $O(1)$.
- **Lịch sử mỗi đơn (`StatusHistory`)**: Mỗi đơn thường chỉ có 5–6 trạng thái nên `append_status` và `get_full_history` rất nhẹ ($O(1)$).
- Với `1000` đơn hàng (`test_orders_1000.csv`), bảng băm xử lý hoàn toàn mượt mà trong vài mili-giây.

## 4. Ví dụ test
```bash
python -c "
from order_tracking import OrderTrackingSystem

sys_track = OrderTrackingSystem()
sys_track.create_order('ORD001', 'KH A', None, 0)
sys_track.update_order_status('ORD001', 'QUEUED', 'Vào hàng đợi', 'order_queue', 10)
sys_track.update_order_status('ORD001', 'DELIVERED', 'Đã giao thành công', 'shipper_1', 120)
sys_track.print_timeline('ORD001')
print('Thống kê:', sys_track.count_by_status())
"
```
