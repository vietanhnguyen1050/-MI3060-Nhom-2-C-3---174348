# TASK 1: MÔ HÌNH HÓA BẢN ĐỒ GIAO THÔNG (`graph.py`)

## 1. Bài toán và yêu cầu
Bài toán đặt ra yêu cầu biểu diễn mạng lưới giao thông nội thành dưới dạng đồ thị có trọng số không âm $G = (V, E, W)$. Trong đó, $V$ là tập các nút giao thông, kho hàng hoặc điểm giao/nhận (được đánh số nguyên $0, 1, 2, \dots$ kèm tên địa điểm tùy chọn); $E$ là tập các tuyến đường nối giữa hai nút; và $W$ là trọng số $w(u, v) \ge 0$ biểu thị khoảng cách (km) hoặc thời gian di chuyển.

Cấu trúc đồ thị cần đáp ứng:
- Hỗ trợ cả đồ thị vô hướng (đường hai chiều, `DIRECTED 0`) và đồ thị có hướng (đường một chiều hoặc hỗn hợp, `DIRECTED 1`).
- Tự cài đặt hoàn toàn bằng Python thuần, không dùng thư viện đồ thị bên ngoài như `networkx`.
- Cung cấp các thao tác thêm/xóa đỉnh, thêm/xóa cạnh, cập nhật trọng số động (giả lập kẹt xe), đảo chiều đồ thị (phục vụ tìm shipper), kiểm tra tính liên thông và đọc/ghi dữ liệu từ tệp `.txt`.

---

## 2. So sánh cách làm và lựa chọn cấu trúc dữ liệu
Nhóm lựa chọn **Danh sách kề (Adjacency List)** tự cài đặt bằng mảng động `_adj` kết hợp danh sách liên kết đơn các đối tượng `Edge`.

| Phương pháp | Bộ nhớ | Duyệt kề đỉnh $u$ | Kiểm tra cạnh $(u,v)$ | Lý do lựa chọn / không chọn |
| :--- | :--- | :--- | :--- | :--- |
| **Danh sách kề tự cài đặt (Đã chọn)** | $O(\|V\| + \|E\|)$ | $O(\deg(u))$ | $O(\deg(u))$ | Mạng lưới đường phố là đồ thị thưa ($\deg(u)$ nhỏ), tiết kiệm bộ nhớ và tối ưu cho bước duyệt cạnh của Dijkstra và BFS. |
| Ma trận kề | $O(\|V\|^2)$ | $O(\|V\|)$ | $O(1)$ | Tốn $O(\|V\|^2)$ bộ nhớ (ví dụ $10.000$ đỉnh cần $10^8$ phần tử) và làm chậm Dijkstra lên $O(\|V\|^2)$. |
| Danh sách cạnh | $O(\|E\|)$ | $O(\|E\|)$ | $O(\|E\|)$ | Muốn tìm đỉnh kề của $u$ phải quét toàn bộ tập cạnh. |
| Thư viện `networkx` | Tối ưu | $O(\deg(u))$ | $O(1)$ | Vi phạm yêu cầu tự cài đặt cấu trúc dữ liệu của học phần. |

---

## 3. Giải thích thuật toán và độ phức tạp
1. **Nạp đồ thị (`load_from_file`)**: Đọc từng dòng tệp `.txt`, nhận diện chế độ `DIRECTED`, khởi tạo các đỉnh qua thẻ `V`, tạm lưu các cạnh từ thẻ `E` vào danh sách chờ `pending_edges` rồi mới gọi `add_edge` sau khi đã biết hướng đồ thị và có đủ tập đỉnh.
2. **Đảo chiều đồ thị (`reversed`)**: Nếu đồ thị vô hướng thì trả về chính nó trong $O(1)$. Nếu có hướng, tạo đồ thị mới và duyệt toàn bộ cung $u \rightarrow v$ để thêm cung ngược $v \rightarrow u$ trong $O(|V| + |E|)$.
3. **Kiểm tra tính liên thông (`count_components` & `is_connected`)**: Duyệt BFS từ mỗi đỉnh chưa thăm (trên đồ thị có hướng sẽ xét cả cạnh đi ra từ `_adj` và cạnh đi vào từ `reversed()` để kiểm tra liên thông yếu). Hàng đợi BFS dùng mảng kết hợp chỉ số `head` để lấy phần tử đầu trong $O(1)$.

| Thao tác | Thời gian | Bộ nhớ |
| :--- | :--- | :--- |
| `add_vertex` | $O(1)$ khấu hao | $O(1)$ |
| `add_edge` | $O(1)$ (chèn đầu danh sách liên kết) | $O(1)$ |
| `get_neighbors` / duyệt kề | $O(1)$ lấy đầu / $O(\deg(u))$ duyệt | $O(1)$ |
| `get_weight` / `update_edge_weight` / `remove_edge` | $O(\deg(u))$ (thêm $O(\deg(v))$ nếu vô hướng) | $O(1)$ |
| `remove_vertex`, `reversed`, `count_components`, `load_from_file` | $O(\|V\| + \|E\|)$ | $O(\|V\| + \|E\|)$ |

---

## 4. Giải thích mã nguồn cài đặt
- **Lớp `Edge`**: Dùng `__slots__ = ("target", "weight", "road_name", "next")` để không sinh `__dict__` cho từng đối tượng cạnh, giúp giảm đáng kể bộ nhớ khi bản đồ có hàng nghìn cạnh.
- **Lớp `Graph`**: Lưu 3 mảng song song có độ dài bằng `capacity`:
  - `_adj[u]`: con trỏ tới nút `Edge` đầu tiên trong danh sách liên kết kề của đỉnh `u`.
  - `_exists[u]`: cờ đánh dấu đỉnh `u` đang tồn tại hay đã xóa.
  - `_names[u]`: tên địa điểm (dấu `_` trong tệp `.txt` được chuyển thành khoảng trắng khi đọc).
  Việc đánh chỉ số đỉnh từ $0$ giúp các mô-đun sau (Task 2, 3, 4) truy cập mảng khoảng cách `dist[u]` trực tiếp trong $O(1)$.
- **Các hàm tạo dữ liệu mẫu**: `generate_grid_map(rows, cols, diag_prob, seed, directed)` sinh bản đồ lưới chuẩn hóa cho kiểm thử và benchmark; `build_small_map()` dựng bản đồ 7 đỉnh để kiểm tra nhanh.

---

## 5. Kết quả thử nghiệm và đánh giá
- **Kiểm thử đúng đắn (`graph.run_tests()`)**: Kiểm tra đầy đủ các thao tác thêm/xóa đỉnh, thêm/xóa cạnh, cập nhật trọng số động, tách và nối thành phần liên thông (`count_components`), đảo chiều đồ thị có hướng (`reversed`) và đọc/ghi tệp `.txt`. Kết quả xác nhận: `graph: ĐẠT`.
- **Dữ liệu thực nghiệm đã xây dựng trong `data/`**: `map_small.txt` (7 đỉnh), `map_medium.txt` (225 đỉnh), `map_large.txt` (2.500 đỉnh) và `map_hanoi_realistic.txt` (41 nút giao chính trong phạm vi Vành đai 3 Hà Nội, 107 cung có hướng, `liên thông = True`).

---

## Phụ lục: Vị trí trong báo cáo & Cấu trúc thư mục
- **Vị trí trong `BC_Nhom_2.tex`**: Mục **2.2 -- Task 1: Mô hình hóa bản đồ giao thông (`graph.py`)** (`2.2.1` – `2.2.5`).
- **Cấu trúc thư mục liên quan**:
```text
project-root/
│
├── graph.py                 # File mã nguồn chính của nhiệm vụ này
├── data/
│   ├── map_small.txt        # Bản đồ mẫu nhỏ (7 đỉnh)
│   ├── map_medium.txt       # Bản đồ lưới vừa (225 đỉnh)
│   ├── map_large.txt        # Bản đồ lưới lớn (2.500 đỉnh)
│   └── map_hanoi_realistic.txt  # Bản đồ mô phỏng Vành đai 3 Hà Nội (41 đỉnh)
├── Docs/
│   ├── task_1_graph.md      # Tài liệu đặc tả nhiệm vụ này
│   └── testing/
│       └── 01_graph_map.md  # Hướng dẫn test bản đồ & đồ thị
└── test.py                  # File chạy test kiểm thử
```
