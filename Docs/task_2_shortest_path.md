# TASK 2: TÌM ĐƯỜNG ĐI NGẮN NHẤT (`shortest_path.py`)

## 1. Bài toán và yêu cầu
Cho đồ thị bản đồ `graph` có trọng số cạnh không âm ($w \ge 0$), đỉnh xuất phát `start_vertex` (thường là kho trung tâm) và đỉnh đích `target` (tùy chọn). Hệ thống cần xác định khoảng cách ngắn nhất và khôi phục dãy nút giao liên tiếp từ nguồn tới đích, đồng thời tự cài đặt hoàn toàn hàng đợi ưu tiên Min-Heap mà không dùng `heapq`.

---

## 2. So sánh cách làm và lựa chọn cấu trúc dữ liệu
Nhóm lựa chọn **thuật toán Dijkstra kết hợp `CustomMinHeap`** tự cài đặt trên mảng 1 chiều (nút cha ở chỉ số $i$, con trái $2i+1$, con phải $2i+2$).

| Thuật toán / Cấu trúc | Thời gian chạy | Trọng số âm | Lý do lựa chọn / không chọn |
| :--- | :--- | :--- | :--- |
| **Dijkstra + `CustomMinHeap` (Đã chọn)** | $O((\|V\| + \|E\|) \log \|V\|)$ | Không | Phù hợp đồ thị đường phố thưa có trọng số không âm; lấy min và cập nhật trong $O(\log \|V\|)$. |
| Dijkstra duyệt tuyến tính (`dijkstra_linear`) | $O(\|V\|^2)$ | Không | Cài đặt thêm để **đối chứng benchmark**; chậm đi nhanh chóng khi $\|V\|$ lớn. |
| Bellman-Ford | $O(\|V\| \cdot \|E\|)$ | Có | Tốn kém không cần thiết vì khoảng cách/thời gian không âm. |
| Floyd-Warshall | $O(\|V\|^3)$, bộ nhớ $O(\|V\|^2)$ | Có | Không khả thi với bản đồ hàng nghìn đỉnh. |

---

## 3. Giải thích thuật toán và độ phức tạp
1. **Khởi tạo**: Gán `dist[*] = INF`, `prev[*] = -1`, `done[*] = False`, riêng `dist[start_vertex] = 0`; đẩy `(0, start_vertex)` vào `CustomMinHeap`.
2. **Lặp chọn đỉnh tối ưu**: Lấy cặp `(d, u) = heap.pop()`. Nếu `done[u]` là `True` thì bỏ qua — đây là kỹ thuật **xóa lười (lazy deletion)** giúp không cần thao tác `decrease_key` phức tạp trên heap.
3. **Dừng sớm**: Đánh dấu `done[u] = True`. Nếu có truyền `target` và `u == target` thì kết thúc vòng lặp ngay.
4. **Thư giãn cạnh (Relaxation)**: Duyệt từng cạnh kề `(u, v, w)`; nếu `d + w < dist[v]`, cập nhật `dist[v] = d + w`, `prev[v] = u` và đẩy `(dist[v], v)` vào heap.
5. **Truy vết (`reconstruct_path`)**: Lần ngược từ `target` về `source` theo mảng `prev` rồi đảo ngược danh sách.

- **Độ phức tạp**: `CustomMinHeap` có `push`/`pop` đạt $O(\log n)$, `peek`/`is_empty` đạt $O(1)$. `dijkstra` đạt thời gian $O((|V| + |E|) \log |V|)$ và bộ nhớ $O(|V| + |E|)$; `dijkstra_linear` đạt $O(|V|^2)$.

---

## 4. Giải thích mã nguồn cài đặt
- **Lớp `CustomMinHeap`**: Hai phương thức `_sift_up` và `_sift_down` lưu phần tử đang xét trong biến tạm `item` và chỉ gán dịch chuyển qua từng tầng thay vì hoán đổi 3 bước ở mỗi mức cây.
- **Hàm `dijkstra(graph, start_vertex, target=None)`**: Trả về `(dist, prev)` là hai mảng độ dài `graph.capacity`. Nhờ `target`, hàm dùng được cho cả 2 mục đích: tính khoảng cách từ kho tới mọi đỉnh (`target=None` trong `main.py` và `route_planner.py`) hoặc tìm đường tới 1 điểm cụ thể (`target=end_vertex` trong `find_shortest_path`).
- **Hàm `dijkstra_linear`**: Cài đặt cùng chữ ký để so sánh trực tiếp trong `test.py`.
- **Hàm `find_shortest_path` & `print_path`**: Kết hợp `dijkstra` và `reconstruct_path` trả về `(path_list, total_distance)` và in đường đi kèm tên địa điểm trên terminal.

---

## 5. Kết quả thử nghiệm và đánh giá
- **Kiểm thử đúng đắn (`shortest_path.run_tests()`)**: Đối chiếu `dijkstra` và `dijkstra_linear` trên `build_small_map` và lưới $15 \times 15$, kiểm tra trường hợp không có đường đi (`INF`). Kết quả: `shortest_path: ĐẠT`.
- **Kết quả benchmark thực tế (`python test.py --quick --no-plot`)**:

| Số đỉnh (`|V|`) | Số cạnh (`|E|`) | Min-Heap (s) | Duyệt tuyến tính (s) |
| :---: | :---: | :---: | :---: |
| 400 | 1168 | 0,0007 | 0,0036 |
| 1024 | 3125 | 0,0018 | 0,0248 |
| 2025 | 6296 | 0,0037 | 0,0904 |

Ở mốc $2025$ đỉnh, `dijkstra` dùng `CustomMinHeap` nhanh hơn phương pháp duyệt tuyến tính khoảng $24$ lần ($0{,}0037$ s so với $0{,}0904$ s).

---

## Phụ lục: Vị trí trong báo cáo & Cấu trúc thư mục
- **Vị trí trong `BC_Nhom_2.tex`**: Mục **2.3 -- Task 2: Tìm đường đi ngắn nhất (`shortest_path.py`)** (`2.3.1` – `2.3.5`).
- **Cấu trúc thư mục liên quan**:
```text
project-root/
│
├── shortest_path.py         # File mã nguồn chính của nhiệm vụ này
├── graph.py                 # Import cấu trúc Graph từ Task 1
├── Docs/
│   ├── task_2_shortest_path.md
│   └── testing/
│       └── 02_shortest_path.md
└── test.py                  # File chạy test kiểm thử & benchmark
```
