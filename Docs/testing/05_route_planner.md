# 05. Test chức năng Lập lộ trình nhiều điểm (`route_planner.py`)

## 1. Các thành phần chính
- `build_cost_matrix(graph, delivery_points, keep_paths)`: Dựng ma trận chi phí giữa kho và các điểm giao bằng Dijkstra.
- `tsp_dynamic_programming(cost_matrix, start_index, return_to_start)`: Giải chính xác bài toán TSP bằng quy hoạch động (Held-Karp).
- `tsp_nearest_neighbor(cost_matrix, start_index, return_to_start)`: Giải gần đúng bằng tham lam láng giềng gần nhất.
- `plan_multi_stop_route(graph, warehouse, customer_stops, return_to_warehouse=True, exact_limit=12, method=None)`: Tự động chọn thuật toán dựa trên số điểm dừng.
- `RoutePlan`: Chứa `stop_order`, `total_cost`, `method`, `points`, `cost_matrix`.

## 2. Yêu cầu dữ liệu đầu vào
- `graph`: Đồ thị bản đồ.
- `warehouse`: Đỉnh kho xuất phát.
- `customer_stops`: Danh sách các đỉnh `destination` của các đơn hàng đã được chọn cho chuyến.

## 3. Ảnh hưởng của độ lớn dữ liệu ($M$ điểm dừng trong 1 chuyến)
- **Dựng ma trận khoảng cách**: Chạy Dijkstra $M+1$ lần $\Rightarrow O((M+1)(|V|+|E|)\log|V|)$.
- **Giải TSP**:
  - Khi $M \le 12$ (`exact_limit=12`): Dùng **Quy hoạch động** $O(M^2 \cdot 2^M)$ — cho kết quả tối ưu tuyệt đối.
  - Khi $M > 12$: Tự động chuyển sang **Láng giềng gần nhất** $O(M^2)$ để tránh bùng nổ thời gian/bộ nhớ của $2^M$.
- Lưu ý: Trong `main.py`, tham số `--batch` quyết định số đơn tối đa mỗi chuyến (mặc định `10`, nằm trong ngưỡng giải chính xác). Nếu tăng `--batch` lên $> 12$, hệ thống sẽ tự chuyển sang tham lam.

## 4. Ví dụ test
```bash
python -c "
from graph import generate_grid_map
from route_planner import plan_multi_stop_route

g = generate_grid_map(10, 10, seed=42)
plan_small = plan_multi_stop_route(g, 0, [5, 12, 23, 34, 45])
print('5 điểm:', plan_small.method, '| chi phí:', round(plan_small.total_cost, 2))

plan_large = plan_multi_stop_route(g, 0, list(range(1, 16)))
print('15 điểm:', plan_large.method, '| chi phí:', round(plan_large.total_cost, 2))
"
```
