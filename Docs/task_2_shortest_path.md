# NHIỆM VỤ 02: TÌM ĐƯỜNG NGẮN NHẤT BẰNG DIJKSTRA & MIN-HEAP (`shortest_path.py`)

---

## 1. VỊ TRÍ TRONG BÁO CÁO & PHẠM VI TRIỂN KHAI
- **Vị trí trong `BC_Nhom_2.tex`**:
  - **Mục 2.1 (Xây dựng thuật toán)**: Nguyên lý hoạt động và độ phức tạp của thuật toán Dijkstra kết hợp cấu trúc Min-Heap nhị phân.
  - **Mục 2.2 (Thiết kế chương trình)**: Cài đặt `CustomMinHeap`, hàm `dijkstra`, cơ chế dừng sớm và truy vết đường đi.
  - **Mục 2.3 (Kết quả thử nghiệm)**: So sánh thực nghiệm thời gian chạy giữa `dijkstra` (Min-Heap) và `dijkstra_linear` (quét mảng tuyến tính).
- **Trạng thái**: **Đã triển khai hoàn chỉnh** và dùng làm nền tảng cho `main.py`, `shipper_assign.py` và `route_planner.py`.

---

## 2. PHÂN TÍCH BÀI TOÁN & LỰA CHỌN CẤU TRÚC DỮ LIỆU

### 2.1. Yêu cầu bài toán
- **Đầu vào**: Đồ thị có trọng số không âm `graph`, đỉnh xuất phát `start_vertex` (thường là kho) và đỉnh đích `target` (tùy chọn).
- **Đầu ra**: Mảng khoảng cách ngắn nhất `dist[v]` từ `start_vertex` tới các đỉnh và mảng truy vết `prev[v]` để khôi phục dãy nút giao chi tiết.

### 2.2. Cấu trúc dữ liệu được chọn: Binary Min-Heap tự cài đặt (`CustomMinHeap`)
Lưu các cặp `(priority, item)` dưới dạng mảng 1 chiều biểu diễn cây nhị phân đầy đủ (nút cha ở chỉ số `i`, con trái `2*i + 1`, con phải `2*i + 2`).

| Thuật toán / Cấu trúc | Thời gian chạy | Trọng số âm | Lý do lựa chọn / không chọn |
| :--- | :--- | :--- | :--- |
| **Dijkstra + Min-Heap (Đã chọn)** | $O((\|V\| + \|E\|) \log \|V\|)$ | Không | Tối ưu cho đồ thị đường phố thưa có trọng số khoảng cách/thời gian không âm. |
| Dijkstra quét tuyến tính (`dijkstra_linear`) | $O(\|V\|^2)$ | Không | Cài đặt thêm để **benchmark đối chứng**; rất chậm khi $\|V\|$ lên tới hàng nghìn đỉnh. |
| Bellman-Ford | $O(\|V\| \cdot \|E\|)$ | Có | Tốn kém không cần thiết vì khoảng cách/thời gian giao hàng không có giá trị âm. |
| Floyd-Warshall | $O(\|V\|^3)$, bộ nhớ $O(\|V\|^2)$ | Có | Không khả thi với bản đồ lớn hàng nghìn đỉnh. |
| Thư viện `heapq` | $O((\|V\| + \|E\|) \log \|V\|)$ | Không | Không dùng theo yêu cầu tự cài đặt cấu trúc dữ liệu của đề tài. |

---

## 3. THUẬT TOÁN ĐỀ XUẤT & ĐỘ PHỨC TẠP

### 3.1. Các bước thuật toán Dijkstra với kỹ thuật "xóa lười" (Lazy Deletion)
1. Khởi tạo `dist[v] = INF`, `prev[v] = -1`, `done[v] = False` cho mọi đỉnh; gán `dist[start] = 0` và `heap.push(0, start)`.
2. Khi `heap` chưa rỗng, lấy `(d, u) = heap.pop()`:
   - Nếu `done[u]` là `True`: bỏ qua (đây là bản ghi cũ có khoảng cách lớn hơn đã được cập nhật trước đó — kỹ thuật xóa lười thay cho `decrease_key`).
   - Đánh dấu `done[u] = True`. Nếu `u == target` thì dừng sớm (`break`).
   - Duyệt từng cạnh kề `(u, v, w)`: nếu `d + w < dist[v]`, cập nhật `dist[v] = d + w`, `prev[v] = u` và đẩy `(dist[v], v)` vào `heap`.
3. Truy vết (`reconstruct_path`): đi ngược từ `target` theo `prev` về `source` rồi đảo ngược danh sách.

### 3.2. Độ phức tạp
- **`CustomMinHeap`**: `push` ($O(\log n)$ qua `_sift_up`), `pop` ($O(\log n)$ qua `_sift_down`), `peek`/`is_empty` ($O(1)$).
- **`dijkstra`**: Mỗi đỉnh chốt 1 lần, mỗi cạnh tối đa đẩy 1 bản ghi vào heap (tổng phần tử đẩy vào $\le |E|$). Thời gian $O((|V| + |E|) \log |V|)$, bộ nhớ $O(|V| + |E|)$.
- **`dijkstra_linear`**: Vòng ngoài chạy $|V|$ lần, mỗi lần quét mảng `dist` tìm min tốn $O(|V|) \implies$ Thời gian $O(|V|^2)$, bộ nhớ $O(|V|)$.
- **`reconstruct_path`**: Thời gian và bộ nhớ $O(L)$ với $L$ là số đỉnh trên đường đi.

---

## 4. THIẾT KẾ CHƯƠNG TRÌNH & GIẢI THÍCH MÃ NGUỒN (`shortest_path.py`)

### 4.1. Cấu trúc thư mục liên quan
```text
project-root/
│
├── shortest_path.py         # File mã nguồn chính của nhiệm vụ này
├── graph.py                 # Import cấu trúc Graph từ Nhiệm vụ 01
├── Docs/
│   ├── task_2_shortest_path.md
│   └── testing/
│       └── 03_shortest_path.md
└── test.py                  # File chạy test kiểm thử & benchmark
```

### 4.2. Giải thích chi tiết các lớp và hàm đã cài đặt
- **Lớp `CustomMinHeap`**:
  - `push(priority, item)`: Thêm tuple `(priority, item)` vào cuối danh sách `self.heap`, tăng `self.size` và gọi `_sift_up` để đưa phần tử lên đúng vị trí sao cho cha luôn nhỏ hơn hoặc bằng con.
  - `pop()`: Lưu đỉnh gốc `heap[0]`, lấy phần tử cuối `heap.pop()` đưa lên vị trí `0` rồi gọi `_sift_down(0)` đẩy xuống vị trí hợp lệ. Cách lưu biến tạm `item` trong `_sift_up` và `_sift_down` giúp chỉ cần gán dịch chuyển thay vì hoán đổi 3 bước ở mỗi tầng.
- **`dijkstra(graph, start_vertex, target=None)`**:
  - Sử dụng mảng cờ `done` có kích thước `graph.capacity` để nhận biết đỉnh đã chốt.
  - Nhờ tham số tùy chọn `target`, khi chỉ cần tìm đường tới 1 khách hàng cụ thể, thuật toán dừng ngay khi `u == target` mà không phải duyệt hết toàn đồ thị.
  - Dùng `heap.push(nd, v)` trực tiếp thay cho cập nhật giá trị trong heap giúp mã nguồn ngắn gọn, không cần lưu thêm bảng ánh xạ vị trí đỉnh trong heap, vẫn giữ nguyên độ phức tạp $O((|V|+|E|)\log|V|)$ vì $\log|E| = O(\log|V|)$.
- **`dijkstra_linear(graph, start_vertex, target=None)`**:
  - Cài đặt cùng giao diện trả về `(dist, prev)` như `dijkstra`, nhưng bước chọn đỉnh nhỏ nhất quét tuyến tính toàn mảng `dist` để phục vụ thí nghiệm so sánh hiệu năng trong `test.py`.
- **`reconstruct_path`**, **`find_shortest_path`**, **`print_path`**:
  - `reconstruct_path(previous_nodes, source, target)`: Trả về `[source]` nếu `source == target`, `[]` nếu `previous_nodes[target] == -1`, ngược lại lần ngược về `source` rồi đảo danh sách thủ công bằng vòng lặp.
  - `find_shortest_path(graph, start_vertex, end_vertex)`: Kết hợp `dijkstra(..., target=end_vertex)` và `reconstruct_path` để trả về `(path_list, total_distance)`.
  - `print_path`: Dùng `graph.get_name(v)` để in ra đường đi kèm tên địa điểm dễ đọc trên terminal.

---

## 5. KIỂM THỬ THỰC TẾ & ĐÁNH GIÁ CHO BÁO CÁO
- **Kiểm thử đúng đắn (`shortest_path.run_tests()`)**: Đối chiếu kết quả của `dijkstra` với `dijkstra_linear` trên cả bản đồ nhỏ (`build_small_map`) và bản đồ lưới lớn (`generate_grid_map(15, 15)`), kiểm tra trường hợp không có đường đi (`INF`).
- **Kết quả thực tế đã xác nhận** (`python test.py --no-bench`): `shortest_path: ĐẠT`.
- **Benchmark trong `test.py` (`bench_dijkstra`)**: Chạy so sánh thời gian của `dijkstra` vs `dijkstra_linear` trên các kích thước lưới tăng dần từ $32 \times 32$ ($1.024$ đỉnh) đến $100 \times 100$ ($10.000$ đỉnh), xuất `results/bench_dijkstra.csv` và biểu đồ `results/bench_dijkstra.png` (trục log). Nhóm cần chạy `python test.py` để thu bảng số liệu thực tế đưa vào Mục 2.3 của báo cáo.
