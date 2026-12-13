# Hướng dẫn Test các chức năng chính của hệ thống

Thư mục này cung cấp hướng dẫn test cho từng module chức năng trong dự án, giúp hiểu rõ:
1. **Dữ liệu đầu vào yêu cầu** (định dạng, kiểu dữ liệu, ràng buộc).
2. **Ảnh hưởng của độ lớn dữ liệu** đến thời gian chạy và bộ nhớ.
3. **Ví dụ chạy test** (unit test có sẵn và kịch bản test với dữ liệu tự tạo).

## Danh sách tài liệu theo chức năng

| Task | Chức năng | Module | Tài liệu |
| :---: | :--- | :--- | :--- |
| 1 | Bản đồ & Đồ thị | `graph.py` | [01_graph_map.md](./01_graph_map.md) |
| 2 | Tìm đường ngắn nhất | `shortest_path.py` | [02_shortest_path.md](./02_shortest_path.md) |
| 3 | Điều phối & Gán shipper | `shipper_assign.py` | [03_shipper_assign.md](./03_shipper_assign.md) |
| 4 | Lập lộ trình nhiều điểm (TSP) | `route_planner.py` | [04_route_planner.md](./04_route_planner.md) |
| 5 | Quản lý & Hàng đợi đơn hàng | `order_queue.py` | [05_order_queue.md](./05_order_queue.md) |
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
