# NHIỆM VỤ 01: MÔ HÌNH HÓA BẢN ĐỒ BẰNG ĐỒ THỊ (`graph.py`)

---

## 1. VỊ TRÍ TRONG BÁO CÁO & PHẠM VI TRIỂN KHAI
- **Vị trí trong `BC_Nhom_2.tex`**:
  - **Mục 2.1 (Xây dựng thuật toán)**: Mô hình hóa mạng lưới đường nội thành thành đồ thị có trọng số $G = (V, E, W)$ và lý do chọn danh sách kề.
  - **Mục 2.2 (Thiết kế chương trình)**: Cấu trúc lớp `Edge`, `Graph` và định dạng file bản đồ `.txt`.
  - **Mục 2.3 (Kết quả thử nghiệm)**: Kết quả chạy `graph.run_tests()`.
- **Trạng thái**: **Đã triển khai hoàn chỉnh** bằng Python thuần (chỉ dùng cho mô phỏng trên terminal, không có giao diện đồ họa hay dữ liệu bản đồ GPS trực tiếp).

---

## 2. PHÂN TÍCH BÀI TOÁN & LỰA CHỌN CẤU TRÚC DỮ LIỆU

### 2.1. Yêu cầu bài toán
- **Đầu vào**: Tập đỉnh (nút giao, kho hàng được đánh số $0, 1, 2, \dots$ kèm tên địa điểm tùy chọn) và tập cạnh nối $(u, v, w)$ với trọng số $w \ge 0$ (khoảng cách km hoặc thời gian phút), hỗ trợ cả đồ thị vô hướng và có hướng (đường một chiều).
- **Đầu ra**: Cấu trúc đồ thị hỗ trợ thêm/xóa đỉnh hoặc cạnh, cập nhật trọng số động (giả lập kẹt xe), đảo chiều cung (phục vụ tìm shipper), kiểm tra tính liên thông và đọc/ghi file `.txt`.

### 2.2. Cấu trúc dữ liệu được chọn: Danh sách kề bằng danh sách liên kết đơn tự cài đặt
Mỗi đỉnh $u$ lưu một con trỏ `self._adj[u]` trỏ tới phần tử `Edge` đầu tiên trong danh sách liên kết đơn các cạnh đi ra từ $u$.

| Phương pháp | Bộ nhớ | Duyệt kề đỉnh $u$ | Kiểm tra cạnh $(u,v)$ | Nhận xét / Lý do lựa chọn |
| :--- | :--- | :--- | :--- | :--- |
| **Danh sách kề tự cài đặt (Đã chọn)** | $O(\|V\| + \|E\|)$ | $O(deg(u))$ | $O(deg(u))$ | Mạng lưới giao thông là đồ thị thưa ($deg(u)$ nhỏ), tiết kiệm bộ nhớ và tối ưu cho bước duyệt cạnh của Dijkstra/BFS. |
| Ma trận kề | $O(\|V\|^2)$ | $O(\|V\|)$ | $O(1)$ | Lãng phí bộ nhớ khi $\|V\|$ lớn (ví dụ $10.000$ đỉnh tốn $10^8$ ô) và làm chậm Dijkstra lên $O(\|V\|^2)$. |
| Danh sách cạnh | $O(\|E\|)$ | $O(\|E\|)$ | $O(\|E\|)$ | Muốn lấy đỉnh kề của $u$ phải quét toàn bộ danh sách cạnh. |
| Thư viện `networkx` | Tối ưu | $O(deg(u))$ | $O(1)$ | Vi phạm quy định tự cài đặt cấu trúc dữ liệu của học phần. |

---

## 3. THUẬT TOÁN ĐỀ XUẤT & ĐỘ PHỨC TẠP

1. **Nạp đồ thị (`load_from_file`)**: Đọc từng dòng file `.txt`, xử lý thẻ `DIRECTED`, tạo các đỉnh qua thẻ `V`, tạm lưu các cạnh ở thẻ `E` vào `pending_edges` rồi mới gọi `add_edge` sau khi đã biết hướng đồ thị và đủ tập đỉnh.
2. **Đảo chiều đồ thị (`reversed`)**: Nếu vô hướng thì trả về chính nó ($O(1)$); nếu có hướng thì duyệt mọi cung $u \rightarrow v$ và thêm cung $v \rightarrow u$ vào đồ thị mới ($O(|V| + |E|)$).
3. **Đếm thành phần liên thông (`count_components`)**: Duyệt BFS từ mỗi đỉnh chưa thăm (trên đồ thị có hướng sẽ xét cả cạnh đi ra từ `_adj` và cạnh đi vào từ `reversed()` để kiểm tra liên thông yếu). Dùng mảng `queue` kèm con trỏ chỉ số `head` để lấy phần tử đầu trong $O(1)$.

| Thao tác | Độ phức tạp thời gian | Độ phức tạp không gian |
| :--- | :--- | :--- |
| `add_vertex` | $O(1)$ khấu hao | $O(1)$ |
| `add_edge` | $O(1)$ (chèn đầu danh sách liên kết) | $O(1)$ |
| `get_neighbors` / duyệt kề | $O(1)$ lấy head / $O(deg(u))$ duyệt | $O(1)$ |
| `get_weight` / `update_edge_weight` / `remove_edge` | $O(deg(u))$ (thêm $O(deg(v))$ nếu vô hướng) | $O(1)$ |
| `remove_vertex` | $O(\|V\| + \|E\|)$ | $O(1)$ |
| `reversed` / `count_components` / `load_from_file` | $O(\|V\| + \|E\|)$ | $O(\|V\| + \|E\|)$ |

---

## 4. THIẾT KẾ CHƯƠNG TRÌNH & GIẢI THÍCH MÃ NGUỒN (`graph.py`)

### 4.1. Cấu trúc thư mục liên quan
```text
project-root/
│
├── graph.py                 # File mã nguồn chính của nhiệm vụ này
├── Docs/
│   ├── task_1_graph.md      # Tài liệu đặc tả nhiệm vụ này
│   └── testing/
│       └── 02_graph_map.md  # Hướng dẫn test bản đồ & đồ thị
└── test.py                  # File chạy test kiểm thử
```

### 4.2. Giải thích chi tiết các lớp và hàm đã cài đặt
- **Lớp `Edge`**:
  - Dùng `__slots__ = ("target", "weight", "road_name", "next")` để tiết kiệm bộ nhớ (không tạo `__dict__` cho mỗi đối tượng cạnh khi đồ thị lớn).
  - Lưu đỉnh đích `target`, trọng số `weight`, tên đường `road_name` và con trỏ `next` trỏ tới cạnh tiếp theo trong danh sách kề của đỉnh xuất phát.
- **Lớp `Graph`**:
  - Lưu 3 mảng song song: `_adj[u]` (nút `Edge` đầu danh sách kề), `_exists[u]` (đánh dấu đỉnh tồn tại hay đã bị xóa), `_names[u]` (tên địa điểm, ví dụ `"Kho trung tam"`). Cách đánh chỉ số nguyên $0, 1, 2, \dots$ giúp các thuật toán sau truy cập mảng `dist[u]` trong $O(1)$ mà không cần bảng băm phụ.
  - `add_vertex(vertex_id, name="")`: Nếu `vertex_id` lớn hơn kích thước hiện tại của `_adj`, tự mở rộng các mảng cho đủ chỉ số rồi đánh dấu `_exists[vertex_id] = True`.
  - `add_edge(u, v, weight, road_name="")`: Kiểm tra đỉnh tồn tại và `weight >= 0` (điều kiện bắt buộc của Dijkstra), sau đó chèn `Edge` mới vào **đầu** danh sách liên kết `_adj[u]` trong $O(1)$. Nếu đồ thị vô hướng và $u \ne v$, chèn thêm cung ngược vào đầu `_adj[v]`.
  - `_remove_arcs(u, v)` & `remove_edge(u, v)`: Duyệt danh sách liên kết từ `_adj[u]` bằng hai con trỏ `prev` và `e` để ngắt mọi cạnh có `e.target == v`.
  - `update_edge_weight(u, v, new_weight)`: Gọi `_set_weight` duyệt danh sách kề để cập nhật trọng số mới cho tất cả cạnh $(u, v)$ (và $(v, u)$ nếu vô hướng).
  - `find_vertex_by_name(name)`: Duyệt tuyến tính mảng `_names` để đổi tên địa điểm sang ID đỉnh (phục vụ đọc đơn hàng CSV có ghi tên địa điểm).
  - `load_from_file(filepath)` / `save_to_file(filepath)`: Đọc/ghi theo định dạng file `.txt` gồm dòng `DIRECTED 0|1`, các dòng `V <id> <tên>` và `E <u> <v> <trọng số> <tên đường>` (dấu cách trong tên được chuyển thành `_` khi lưu và khôi phục lại khi đọc).
- **Các hàm sinh bản đồ kiểm thử**:
  - `generate_grid_map(rows, cols, diag_prob=0.8, seed=1, directed=False)`: Sinh bản đồ dạng lưới `rows x cols` (đỉnh `0` là kho, nối cạnh ngang/dọc và thêm đường chéo theo xác suất `diag_prob`) dùng cho benchmark trong `test.py`.
  - `build_small_map()`: Dựng bản đồ nhỏ gồm 7 đỉnh (0 đến 6) để chạy kiểm thử tay nhanh.

---

## 5. KIỂM THỬ THỰC TẾ & ĐÁNH GIÁ CHO BÁO CÁO
- **Bài test đã có**: Hàm `run_tests()` trong `graph.py` kiểm tra thêm/xóa đỉnh, thêm/xóa cạnh, cập nhật trọng số động, tách/nối thành phần liên thông (`count_components`), đồ thị có hướng đảo chiều (`reversed`) và đọc/ghi file `.txt`.
- **Kết quả thực tế đã xác nhận** (khi chạy `python test.py --no-bench`): `graph: ĐẠT`.
- *(Ghi chú khi viết Chương 2.3)*: Hình minh họa hoặc bảng thông số bản đồ lưới ($|V|, |E|$) sử dụng trực tiếp tham số thực tế từ `generate_grid_map` trong `test.py`.
