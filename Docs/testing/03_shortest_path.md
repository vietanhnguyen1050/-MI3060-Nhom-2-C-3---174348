# 03. Test chức năng Tìm đường ngắn nhất (`shortest_path.py`)

## 1. Các thành phần chính
- `CustomMinHeap`: Hàng đợi ưu tiên tự cài đặt cho Dijkstra.
- `dijkstra(graph, start_vertex, target=None)`: Tìm đường đi ngắn nhất bằng Min-Heap; hỗ trợ dừng sớm khi truyền `target`.
- `dijkstra_linear(graph, start_vertex, target=None)`: Phiên bản duyệt tuyến tính (dùng để đối chiếu hoặc trên đồ thị rất dày).
- `find_shortest_path(graph, start_vertex, end_vertex)`: Trả về danh sách đỉnh và tổng khoảng cách.
- `reconstruct_path(previous_nodes, source, target)`: Khôi phục đường đi từ mảng `previous_nodes`.

## 2. Yêu cầu dữ liệu đầu vào
- `graph`: Đối tượng `Graph` có trọng số cạnh **không âm** (Dijkstra không hỗ trợ trọng số âm).
- `start_vertex`, `end_vertex`: ID đỉnh hợp lệ có trong `graph`.

## 3. Ảnh hưởng của độ lớn dữ liệu ($|V|$ đỉnh, $|E|$ cạnh)
- **`dijkstra` (Min-Heap)**: $O((|V| + |E|) \log |V|)$ — tối ưu cho đồ thị thưa (mạng lưới đường phố).
- **`dijkstra_linear`**: $O(|V|^2)$ — chậm đi nhanh chóng khi $|V|$ lớn (ví dụ $|V| > 1000$).
- Trong `main.py`, `dijkstra(graph, warehouse)` được gọi 1 lần để lọc đơn không tới được, và được gọi nhiều lần trong `route_planner.py` để dựng ma trận khoảng cách.

## 4. Ví dụ test
```bash
python -c "
from graph import build_small_map
from shortest_path import find_shortest_path, print_path

g = build_small_map()
path, dist = find_shortest_path(g, 0, g.num_vertices - 1)
print_path(path, dist, g)
"
```
