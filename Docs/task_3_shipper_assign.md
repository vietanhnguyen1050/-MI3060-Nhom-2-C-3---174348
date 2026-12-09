# NHIỆM VỤ 03: PHÂN CÔNG SHIPPER GẦN NHẤT (`shipper_assign.py`)

---

## 1. VỊ TRÍ TRONG BÁO CÁO & PHẠM VI TRIỂN KHAI
- **Vị trí trong `BC_Nhom_2.tex`**:
  - **Mục 2.1 (Xây dựng thuật toán)**: Bài toán "1 điểm lấy hàng – $K$ shipper", kỹ thuật tìm kiếm ngược từ điểm lấy hàng kèm dừng sớm (Early Exit).
  - **Mục 2.2 (Thiết kế chương trình)**: Cấu trúc `Shipper`, `CustomQueue`, `_search_graph` (đảo chiều cung có hướng) và các hàm phân công.
  - **Mục 2.3 (Kết quả thử nghiệm)**: So sánh thực nghiệm `bench_shipper` giữa chạy 1 lần Dijkstra ngược và chạy $K$ lần Dijkstra từ từng shipper.
- **Trạng thái**: **Đã triển khai hoàn chỉnh** (mô phỏng shipper trên các đỉnh đồ thị trong terminal; chưa tích hợp GPS thời gian thực).

---

## 2. PHÂN TÍCH BÀI TOÁN & LỰA CHỌN CẤU TRÚC DỮ LIỆU

### 2.1. Yêu cầu bài toán
- **Đầu vào**: Đồ thị `graph`, vị trí điểm lấy hàng `pickup_location` (thường là kho trong `main.py`), và danh sách $K$ đối tượng `Shipper` với vị trí hiện tại và trạng thái `is_available`.
- **Đầu ra**: Shipper rảnh có đường đi tới `pickup_location` ngắn nhất (theo số chặng với BFS hoặc theo trọng số km với Dijkstra), kèm đường đi chi tiết và tổng chi phí.

### 2.2. Cấu trúc dữ liệu & Thuật toán được chọn
- **`CustomQueue`**: Hàng đợi FIFO tự cài đặt bằng danh sách liên kết đơn (`Node`, con trỏ `head`/`tail`), đạt $O(1)$ cho `enqueue`/`dequeue` (không dùng `collections.deque`).
- **`CustomMinHeap`** (tái sử dụng từ `shortest_path.py`): Phục vụ Dijkstra dừng sớm trên đồ thị có trọng số.

| Phương pháp | Độ phức tạp | Xử lý đường 1 chiều & trọng số | Nhận xét / Lý do lựa chọn |
| :--- | :--- | :--- | :--- |
| **1 lần Dijkstra ngược + Dừng sớm (Đã chọn cho bản đồ có trọng số)** | $O((\|V'\| + \|E'\|) \log \|V\|)$ ($V' \ll V$) | Đầy đủ | Chỉ chạy **1 lần** từ điểm lấy hàng trên đồ thị đảo chiều và dừng ngay khi rút được shipper rảnh đầu tiên; thời gian không tăng theo $K$. |
| **1 lần BFS ngược + Dừng sớm (Đã chọn cho bài toán ít chặng)** | $O(\|V\| + \|E\|)$ | Không dùng trọng số cạnh | Phù hợp khi coi các đoạn đường có chi phí bằng nhau (đếm số ngã tư/chặng). |
| Dijkstra $K$ lần từ từng shipper (`find_nearest_shipper_k_dijkstra`) | $K \times O((\|V\| + \|E\|) \log \|V\|)$ | Đầy đủ | Cài đặt thêm để **đối chứng**; chậm đi gấp $K$ lần khi đội xe lớn. |
| Khoảng cách đường chim bay (Euclidean) | $O(K)$ | Sai trên mạng lưới đường | Không phản ánh đường vòng, ngõ cụt, đường một chiều. |

---

## 3. THUẬT TOÁN ĐỀ XUẤT & ĐỘ PHỨC TẠP

1. **Xác định đồ thị tìm kiếm (`_search_graph`)**: Vì cần tìm đường đi *từ shipper $\rightarrow$ điểm lấy hàng*, nếu xuất phát ngược từ `pickup_location` trên đồ thị có hướng thì phải đi trên đồ thị đảo chiều `graph.reversed()`. Nếu đồ thị vô hướng thì giữ nguyên `graph`.
2. **Đánh dấu vị trí shipper rảnh (`_build_marker`)**: Tạo mảng `marker` độ dài `graph.capacity`. Duyệt $K$ shipper: nếu `s.is_available` và `marker[loc]` đang là `None`, gán `marker[loc] = s` (đảm bảo quy ước tie-break: nhiều shipper cùng đỉnh thì lấy shipper đứng trước trong danh sách). Chi phí $O(|V| + K)$.
3. **Lan truyền và Dừng sớm (Early Exit)**:
   - **BFS (`find_nearest_shipper_bfs`)**: Đẩy `pickup_location` vào `CustomQueue`, lan truyền theo từng lớp `hops`. Ngay khi `dequeue` được đỉnh `u` có `marker[u] is not None`, dừng ngay và truy vết đường đi.
   - **Dijkstra (`find_nearest_shipper_dijkstra`)**: Đẩy `(0, pickup_location)` vào `CustomMinHeap`. Ngay khi `pop` và chốt đỉnh `u` có `marker[u] is not None`, dừng ngay vì theo tính chất Dijkstra đây chắc chắn là shipper rảnh có tổng khoảng cách ngắn nhất.
4. **Truy vết (`_path_to_pickup`)**: Do mảng `parent` ghi nhận đỉnh đi ngược từ `pickup` ra ngoài (`parent[v] = u`), nên chỉ cần đi theo `cur = parent[cur]` từ vị trí shipper về tới `pickup_location` sẽ thu được đúng thứ tự đường đi từ shipper tới điểm lấy hàng mà không cần đảo mảng.

| Hàm | Thời gian | Không gian |
| :--- | :--- | :--- |
| `_build_marker` | $O(\|V\| + K)$ | $O(\|V\|)$ |
| `find_nearest_shipper_bfs` | $O(\|V\| + \|E\| + K)$ (thực tế nhỏ hơn nhờ dừng sớm) | $O(\|V\|)$ |
| `find_nearest_shipper_dijkstra` | $O((\|V'\| + \|E'\|) \log \|V\| + K)$ | $O(\|V\| + \|E'\|)$ |
| `find_nearest_shipper_k_dijkstra` | $O(K \cdot (\|V\| + \|E\|) \log \|V\|)$ | $O(\|V\| + \|E\|)$ |
| `assign_order_to_shipper` / `release_shipper` | $O(1)$ | $O(1)$ |

---

## 4. THIẾT KẾ CHƯƠNG TRÌNH & GIẢI THÍCH MÃ NGUỒN (`shipper_assign.py`)

### 4.1. Cấu trúc thư mục liên quan
```text
project-root/
│
├── shipper_assign.py        # File mã nguồn chính của nhiệm vụ này
├── graph.py                 # Lấy đồ thị bản đồ & đồ thị đảo chiều
├── shortest_path.py         # Tái sử dụng CustomMinHeap, dijkstra, reconstruct_path
├── Docs/
│   ├── task_3_shipper_assign.md
│   └── testing/
│       └── 04_shipper_assign.md
└── test.py                  # File chạy test kiểm thử & benchmark
```

### 4.2. Giải thích chi tiết các lớp và hàm đã cài đặt
- **Lớp `Shipper`**: Lưu `shipper_id` (ví dụ `SHP_001`), `current_location` (ID đỉnh hiện tại), `is_available` (boolean) và `current_order`.
- **Lớp `Node` & `CustomQueue`**: Hàng đợi FIFO dùng danh sách liên kết đơn với con trỏ `head` và `tail` cho phép `enqueue` và `dequeue` trong $O(1)$.
- **`_search_graph(graph, reverse_graph)`**: Cho phép truyền sẵn `reverse_graph` (như cách `main.py` tính `rev = graph.reversed()` một lần ở đầu `run_pipeline`) để tránh đảo đồ thị lặp lại trong mỗi lượt điều phối.
- **`find_nearest_shipper_bfs` & `find_nearest_shipper_dijkstra`**: Dùng chung mảng `marker` để kiểm tra điều kiện dừng $O(1)$ tại mỗi đỉnh được xét.
- **`find_nearest_shipper_k_dijkstra`**: Duyệt từng shipper rảnh, gọi `dijkstra(..., target=pickup_location)` rồi chọn shipper có `dist[pickup_location]` nhỏ nhất; dùng để kiểm chứng tính đúng đắn và so sánh tốc độ trong `benchmark_one_vs_k`.
- **`assign_order_to_shipper` & `release_shipper`**: Cập nhật trạng thái bận/rảnh và chuyển vị trí hiện tại của shipper sang `new_location` (trong `main.py`, sau khi giao xong chuyến, shipper được giải phóng về `warehouse`).
- **`generate_shippers` & `simulate_assignment`**: Sinh ngẫu nhiên $K$ shipper trên bản đồ và mô phỏng tuần tự $N$ đơn hàng bằng thuật toán Dijkstra dừng sớm.

---

## 5. KIỂM THỬ THỰC TẾ & ĐÁNH GIÁ CHO BÁO CÁO
- **Kiểm thử đúng đắn (`shipper_assign.run_tests()`)**:
  - Kiểm tra thao tác `CustomQueue`.
  - Đối chiếu kết quả của `find_nearest_shipper_dijkstra` với `find_nearest_shipper_k_dijkstra` trên cả bản đồ vô hướng và bản đồ có hướng (xác nhận logic đảo chiều `_search_graph` cho kết quả hoàn toàn trùng khớp).
  - Kiểm tra `find_nearest_shipper_bfs` trên trường hợp ít chặng khác với ngắn km, và trường hợp không còn shipper rảnh.
- **Kết quả thực tế đã xác nhận** (`python test.py --no-bench`): `shipper_assign: ĐẠT`.
- **Benchmark trong `test.py` (`bench_shipper`)**: So sánh `benchmark_one_vs_k` trên bản đồ lưới $32 \times 32$ với số shipper $K \in \{5, 20, 50, 100\}$, xuất ra `results/bench_shipper.csv` và `results/bench_shipper.png`. Nhóm chạy `python test.py` để lấy số liệu thực tế điền vào Mục 2.3 của báo cáo.
