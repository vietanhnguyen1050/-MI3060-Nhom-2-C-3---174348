# KẾ HOẠCH CHI TIẾT CẬP NHẬT BÁO CÁO & THUYẾT TRÌNH
---
## 1. Cấu trúc mới cho Chương 2 trong báo cáo (`BC_Nhom_2.tex`)

Thay vì viết gộp chung tất cả thuật toán vào các mục lý thuyết rời rạc, Chương 2 sẽ được tổ chức lại theo cấu trúc **1 phần dẫn + 7 mục chính tương ứng 7 task + 1 phần tích hợp & kết quả tổng thể**:

### Phần dẫn: Tại sao bài toán được chia thành 7 task?
- **Mục tiêu**: Giải thích logic phân rã hệ thống điều phối giao hàng nội thành thành 7 bài toán con độc lập nhưng liên kết chặt chẽ theo luồng dữ liệu:
  1. Cần có **bản đồ đường phố** trước $\rightarrow$ **Task 1 (`graph.py`)**.
  2. Có bản đồ mới **tìm đường ngắn nhất** từ kho đến khách $\rightarrow$ **Task 2 (`shortest_path.py`)**.
  3. Mở rộng tìm đường để **chọn shipper rảnh gần nhất** $\rightarrow$ **Task 3 (`shipper_assign.py`)**.
  4. Khi giao nhiều đơn trong 1 chuyến, cần **tối ưu thứ tự ghé điểm** $\rightarrow$ **Task 4 (`route_planner.py`)**.
  5. Trước khi giao, phải **tiếp nhận và phân loại đơn theo độ ưu tiên** $\rightarrow$ **Task 5 (`order_queue.py`)**.
  6. Đưa đơn lên xe phải **chọn vừa tải trọng và xếp đúng thứ tự dỡ hàng** $\rightarrow$ **Task 6 (`truck_loading.py`)**.
  7. Xuyên suốt toàn bộ quá trình, cần **tra cứu nhanh và ghi lại lịch sử trạng thái từng đơn** $\rightarrow$ **Task 7 (`order_tracking.py`)**.
- Nêu rõ nguyên tắc xuyên suốt: **tự cài đặt mọi cấu trúc dữ liệu và thuật toán lõi bằng Python thuần**, chỉ dùng thư viện chuẩn cho I/O và đo thời gian.

---

### 7 Mục chính theo từng Task (mỗi Task trình bày đủ 5 ý riêng)

> **Mẫu nội dung chuẩn cho mỗi Task:**
> 1. **Bài toán & Yêu cầu riêng của Task** (đầu vào, đầu ra, ràng buộc).
> 2. **So sánh cách làm & Lý do chọn cấu trúc dữ liệu/thuật toán** (bảng so sánh với phương án thay thế).
> 3. **Giải thích thuật toán từng bước & Độ phức tạp** (Time / Space).
> 4. **Giải thích code cài đặt thực tế** (các class/hàm cốt lõi + đoạn code minh họa tiêu biểu).
> 5. **So sánh hiệu năng, bảng số liệu & ảnh mô phỏng/đầu ra** (từ `results/` và terminal).

#### Task 1: Mô hình hóa bản đồ giao thông (`graph.py`)
- **So sánh cách làm**: Danh sách kề tự cài đặt (`Edge` với `__slots__` + `_adj`) vs Ma trận kề $O(|V|^2)$ vs Danh sách cạnh vs `networkx`.
- **Giải thích thuật toán & code**: Cách biểu diễn đỉnh bằng chỉ số nguyên `0..V-1`, chèn đầu danh sách liên kết trong `add_edge` $O(1)$, cập nhật trọng số động `update_edge_weight`, đảo chiều đồ thị `reversed()`, kiểm tra liên thông yếu `count_components()`, đọc/ghi file `.txt`.
- **Minh họa**: Trích đoạn cấu trúc file `data/map_small.txt` / `data/map_hanoi_realistic.txt` và kết quả `g.display()` trên terminal.

#### Task 2: Tìm đường đi ngắn nhất (`shortest_path.py`)
- **So sánh cách làm**: Dijkstra + `CustomMinHeap` $O((|V|+|E|)\log|V|)$ vs Dijkstra duyệt tuyến tính $O(|V|^2)$ vs Bellman-Ford vs Floyd-Warshall.
- **Giải thích thuật toán & code**: Cấu trúc `CustomMinHeap` (`_sift_up`, `_sift_down`), kỹ thuật **xóa lười (lazy deletion)** bằng mảng `done[u]`, dừng sớm khi gặp `target`, truy vết `reconstruct_path`.
- **So sánh hiệu năng & ảnh**: Bảng số liệu `results/bench_dijkstra.csv` + biểu đồ `bench_dijkstra.png` (nếu có) + đầu ra `print_path`.

#### Task 3: Phân công shipper gần nhất (`shipper_assign.py`)
- **So sánh cách làm**: 1 lần Dijkstra ngược dừng sớm từ điểm lấy hàng vs $K$ lần Dijkstra từ từng shipper vs BFS không trọng số (`CustomQueue`) vs khoảng cách đường chim bay.
- **Giải thích thuật toán & code**: Cơ chế `_search_graph` dùng `graph.reversed()` cho đường 1 chiều, mảng `marker` đánh dấu shipper rảnh, cơ chế **Early Exit** khi chạm shipper đầu tiên, hàm `_path_to_pickup`.
- **So sánh hiệu năng & ảnh**: Bảng số liệu `results/bench_shipper.csv` (chứng minh thời gian không phụ thuộc $K$, nhanh hơn hàng trăm đến hàng nghìn lần) + `bench_shipper.png`.

#### Task 4: Lập lộ trình giao nhiều điểm - TSP (`route_planner.py`)
- **So sánh cách làm**: Chiến lược lai (Hybrid): Quy hoạch động Held-Karp Bitmask ($N \le 12$) vs Tham lam Nearest Neighbor ($N > 12$) vs Vét cạn $O(N!)$.
- **Giải thích thuật toán & code**: Dựng ma trận khoảng cách `build_cost_matrix`, trải phẳng mảng 1 chiều `dp[mask * m + j]` và `par` trong `tsp_dynamic_programming`, gộp điểm trùng và nối chặng chi tiết thành `full_path` trong `plan_multi_stop_route`.
- **So sánh hiệu năng & ảnh**: Bảng `results/bench_tsp.csv` (so sánh thời gian & `gap_avg_percent` / `gap_max_percent` giữa DP và Tham lam) + `bench_tsp.png`.

#### Task 5: Hàng đợi xử lý đơn hàng (`order_queue.py`)
- **So sánh cách làm**: `StandardOrderQueue` (danh sách liên kết FIFO $O(1)$) vs `list.pop(0)` ($O(n)$); `PriorityOrderQueue` (Binary Max-Heap $O(\log n)$) vs quét mảng ($O(n)$) vs mảng sắp xếp.
- **Giải thích thuật toán & code**: Quy tắc so sánh 3 bậc trong `_compare` (`priority_level` giảm dần $\rightarrow$ `created_time` tăng dần $\rightarrow$ `order_id`), ngưỡng `EXPRESS_THRESHOLD = 2` trong `OrderDispatcher`, đọc/ghi CSV (`load_orders_csv`, `_resolve_vertex`).
- **So sánh hiệu năng & ảnh**: Bảng `results/bench_priority_queue.csv`, `results/bench_fifo.csv`, kết quả chạy trên `data/test_orders_10/100/1000.csv`.

#### Task 6: Tối ưu tải trọng & Xếp hàng lên xe (`truck_loading.py`)
- **So sánh cách làm**: Quy hoạch động Cái túi 0/1 (`knapsack_01`) vs Tham lam theo `value/weight` (`knapsack_greedy` dùng `_merge_sort` tự viết) vs Vét cạn $2^N$; Ngăn xếp `CustomStack` LIFO vs Hàng đợi FIFO.
- **Giải thích thuật toán & code**: Quy đổi khối lượng thực sang số nguyên bằng `_units(..., scale=10)` (làm tròn lên tránh quá tải), mảng 1 chiều `dp[w]` + bảng cờ `take[i][w]` kiểu `bytearray` để truy vết, quy trình đảo ngược lộ trình `load_truck_for_route` và `deliver_next_stop`.
- **So sánh hiệu năng & ảnh**: Bảng `results/bench_knapsack.csv` + kết quả kịch bản mô phỏng 30 đơn / xe 500 kg.

#### Task 7: Tra cứu & Theo dõi trạng thái đơn hàng (`order_tracking.py`)
- **So sánh cách làm**: Bảng băm `CustomHashTable` (Separate Chaining + Rehashing) vs Tìm kiếm tuyến tính $O(N)$ vs BST/AVL $O(\log N)$; Danh sách liên kết `StatusHistory` với con trỏ `tail`.
- **Giải thích thuật toán & code**: Hàm băm đa thức Horner (`HASH_P = 131`, `HASH_MOD = 2^61 - 1`), lưu sẵn `hash_code` trong `HashNode` để `_resize` khi $\alpha \ge 0.75$ không phải băm lại, kiểm soát luồng trạng thái tiến lên qua `_status_rank`.
- **So sánh hiệu năng & ảnh**: Bảng `results/bench_hash.csv`, phân bố chuỗi va chạm `results/hash_histogram.csv` + đầu ra `print_timeline`.

### Phần kết nối cuối Chương 2: Tích hợp toàn hệ thống (`main.py`) & Đánh giá tổng thể
- Giải thích luồng `run_pipeline()` ghép 7 task thành 1 quy trình thống nhất (lưu ý lý do chọn `knapsack_01` trước `plan_multi_stop_route`).
- Ảnh chụp/trích xuất đầu ra terminal khi chạy `python main.py data/test_orders_10.csv --map data/map_hanoi_realistic.txt`.

---

## 2. Danh sách công việc cần làm tiếp (Checklist)

- [ ] **1. Chốt cấu trúc & thứ tự Chương 2** theo đúng bố cục 7 task ở trên trong `BC_Nhom_2.tex`.
- [ ] **2. Chạy lại `python test.py` (có vẽ biểu đồ)** để tạo đầy đủ các file ảnh `results/*.png` (nếu máy có `matplotlib`), copy sang `Latex/Main/images/` để nhúng vào báo cáo.
- [ ] **3. Chụp/lưu đầu ra terminal mẫu** khi chạy `main.py` với `map_hanoi_realistic.txt` và `test_orders_10.csv` / `100.csv`.
- [ ] **4. Viết bổ sung phần giải thích code & bảng so sánh hiệu năng** cho từng trong 7 task vào `BC_Nhom_2.tex`, biên dịch `pdflatex` kiểm tra không lỗi, không tràn lề.
- [ ] **5. Chia nội dung thuyết trình (Slide & Phân công nói)**:
  - Phần 1: Mở đầu bài toán & lý do chia 7 task + Demo luồng `main.py` tổng quan.
  - Phần 2: Nhóm bản đồ & định tuyến (Task 1, 2, 3, 4) — nhấn mạnh Dijkstra Min-Heap, Early Exit, Held-Karp vs Greedy.
  - Phần 3: Nhóm đơn hàng, xếp xe & theo dõi (Task 5, 6, 7) — nhấn mạnh Priority Queue, Knapsack 0/1 + Stack LIFO, Hash Table.
  - Phần 4: Tổng hợp kết quả benchmark, hạn chế & hướng phát triển.



trích dẫn thì phải có chú thích vào trong báo cáo là trích ở đoạn nào
bcao in màu
thay đồ thị thành đường có chú thích hình thay vì chỉ có màu
thêm ví dụ chạy một số thuật toán
thêm giải thích đo thời gian như thế nào (đặt mốc ở đâu)