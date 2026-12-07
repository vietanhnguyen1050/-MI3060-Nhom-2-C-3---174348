# 02. Test chức năng Bản đồ & Đồ thị (`graph.py`)

## 1. Các thành phần chính
- `Graph`: Đồ thị có trọng số (hỗ trợ có hướng hoặc vô hướng) dùng danh sách kề.
  - Quản lý đỉnh/cạnh: `add_vertex`, `remove_vertex`, `add_edge`, `remove_edge`, `update_edge_weight`.
  - Truy vấn: `get_neighbors`, `get_weight`, `has_edge`, `reversed`, `is_connected`, `count_components`.
  - Nhập/Xuất file: `load_from_file`, `save_to_file`.
- `generate_grid_map(rows, cols, diag_prob, seed, directed)`: Sinh bản đồ dạng lưới $rows \times cols$.
- `build_small_map()`: Tạo bản đồ nhỏ mẫu để test nhanh.

## 2. Yêu cầu dữ liệu đầu vào
- **File bản đồ (`.txt`)**: Gồm danh sách đỉnh (tùy chọn tên) và danh sách cạnh `(u, v, weight)`.
- **Trọng số cạnh**: Số thực dương (khoảng cách km).
- **Tính liên thông**: Nếu đồ thị không liên thông (`is_connected() == False`), các đơn hàng có `destination` nằm ở thành phần liên thông khác kho sẽ bị đánh dấu `FAILED`.

## 3. Ảnh hưởng của độ lớn dữ liệu ($|V|$ đỉnh, $|E|$ cạnh)
- **Bộ nhớ lưu trữ**: $O(|V| + |E|)$.
- **Kiểm tra liên thông (`count_components` / `is_connected`)**: $O(|V| + |E|)$.
- **Đảo ngược đồ thị (`reversed`)**: $O(|V| + |E|)$ — được `main.py` gọi 1 lần lúc khởi tạo để phục vụ tìm shipper.
- Với bản đồ lưới `generate_grid_map(20, 20)` ($400$ đỉnh, $\sim 1500$ cạnh), mọi thao tác cơ bản chạy dưới vài mili-giây.

## 4. Ví dụ test
```bash
python -c "
from graph import generate_grid_map, build_small_map

g_small = build_small_map()
print('Small map:', g_small.num_vertices, 'đỉnh,', g_small.num_edges, 'cạnh, liên thông:', g_small.is_connected())

g_grid = generate_grid_map(10, 10, diag_prob=0.2, seed=42)
print('Grid 10x10:', g_grid.num_vertices, 'đỉnh,', g_grid.num_edges, 'cạnh, liên thông:', g_grid.is_connected())
"
```
