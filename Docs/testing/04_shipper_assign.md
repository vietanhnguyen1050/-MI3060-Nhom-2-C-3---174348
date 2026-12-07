# 04. Test chức năng Điều phối & Gán shipper (`shipper_assign.py`)

## 1. Các thành phần chính
- `Shipper`: Lưu `shipper_id`, vị trí hiện tại, trạng thái rảnh/bận, `current_order`.
- `find_nearest_shipper_dijkstra(graph, pickup_location, shippers_list, reverse_graph)`: Chạy Dijkstra dừng sớm từ `pickup_location` trên `reverse_graph` để tìm shipper rảnh gần nhất.
- `find_nearest_shipper_bfs(...)`: Phiên bản BFS (khi coi mọi cạnh cùng trọng số).
- `find_nearest_shipper_k_dijkstra(...)`: Chạy Dijkstra từ từng shipper (dùng để so sánh hiệu năng).
- `assign_order_to_shipper`, `release_shipper`, `generate_shippers`.
- `benchmark_one_vs_k(graph, k, queries, seed)`: So sánh tốc độ 1 lần Dijkstra ngược vs $k$ lần Dijkstra xuôi.

## 2. Yêu cầu dữ liệu đầu vào
- `graph` và `reverse_graph` (`graph.reversed()`).
- `pickup_location`: Đỉnh xuất phát (kho hoặc điểm lấy hàng).
- `shippers_list`: Danh sách `Shipper` (mỗi shipper có vị trí là 1 đỉnh hợp lệ trên `graph`).

## 3. Ảnh hưởng của độ lớn dữ liệu ($k$ shipper, $|V|$ đỉnh)
- **`find_nearest_shipper_dijkstra` (1 lần trên đồ thị ngược)**: $O((|V| + |E|) \log |V|)$, **không phụ thuộc vào số lượng shipper $k$**, và dừng ngay khi gặp shipper rảnh đầu tiên.
- **`find_nearest_shipper_k_dijkstra`**: $O(k \cdot (|V| + |E|) \log |V|)$ — chậm gấp $k$ lần khi số shipper tăng cao.

## 4. Ví dụ test
```bash
python -c "
from graph import generate_grid_map
from shipper_assign import benchmark_one_vs_k

g = generate_grid_map(15, 15, seed=42)
benchmark_one_vs_k(g, k=20, queries=10, seed=42)
"
```
