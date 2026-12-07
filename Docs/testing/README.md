# Hướng dẫn Test các chức năng chính của hệ thống

Thư mục này cung cấp hướng dẫn test cho từng module chức năng trong dự án, giúp hiểu rõ:
1. **Dữ liệu đầu vào yêu cầu** (định dạng, kiểu dữ liệu, ràng buộc).
2. **Ảnh hưởng của độ lớn dữ liệu** đến thời gian chạy và bộ nhớ.
3. **Ví dụ chạy test** (unit test có sẵn và kịch bản test với dữ liệu tự tạo).

## Danh sách tài liệu theo chức năng

| STT | Chức năng | Module | Tài liệu |
| :--- | :--- | :--- | :--- |
| 1 | Quản lý & Hàng đợi đơn hàng | `order_queue.py` | [01_order_queue.md](./01_order_queue.md) |
| 2 | Bản đồ & Đồ thị | `graph.py` | [02_graph_map.md](./02_graph_map.md) |
| 3 | Tìm đường ngắn nhất | `shortest_path.py` | [03_shortest_path.md](./03_shortest_path.md) |
| 4 | Điều phối & Gán shipper | `shipper_assign.py` | [04_shipper_assign.md](./04_shipper_assign.md) |
| 5 | Lập lộ trình nhiều điểm (TSP) | `route_planner.py` | [05_route_planner.md](./05_route_planner.md) |
| 6 | Xếp hàng lên xe (Knapsack & Stack) | `truck_loading.py` | [06_truck_loading.md](./06_truck_loading.md) |
| 7 | Theo dõi trạng thái đơn hàng | `order_tracking.py` | [07_order_tracking.md](./07_order_tracking.md) |

## Chạy nhanh toàn bộ unit test có sẵn

Mỗi module đều có hàm `run_tests(verbose=True)`. Bạn có thể chạy toàn bộ qua:
```bash
python test.py
```
Hoặc chạy riêng từng module, ví dụ:
```bash
python -c "import order_queue; order_queue.run_tests(True)"
```
