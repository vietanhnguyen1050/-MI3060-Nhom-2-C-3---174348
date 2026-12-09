# NHIỆM VỤ 04: LẬP LỘ TRÌNH GIAO NHIỀU ĐIỂM - TSP (`route_planner.py`)

---

## 1. VỊ TRÍ TRONG BÁO CÁO & PHẠM VI TRIỂN KHAI
- **Vị trí trong `BC_Nhom_2.tex`**:
  - **Mục 2.1 (Xây dựng thuật toán)**: Mô hình hóa bài toán giao nhiều điểm thành TSP trên ma trận khoảng cách đường đi thực tế; so sánh Quy hoạch động Held-Karp (chính xác) và Tham lam láng giềng gần nhất (xấp xỉ).
  - **Mục 2.2 (Thiết kế chương trình)**: Chiến lược tự động chuyển thuật toán (`exact_limit = 12`), cài đặt `build_cost_matrix`, `tsp_dynamic_programming`, `tsp_nearest_neighbor`, `RoutePlan` và nối chặng chi tiết.
  - **Mục 2.3 (Kết quả thử nghiệm)**: Thực nghiệm `bench_tsp` đo thời gian chạy và phần trăm sai số (gap %) giữa Tham lam và Quy hoạch động.
- **Trạng thái**: **Đã triển khai hoàn chỉnh** (chạy trong `main.py` với mặc định `batch_size = 10` nằm trong ngưỡng tối ưu chính xác $N \le 12$).

---

## 2. PHÂN TÍCH BÀI TOÁN & LỰA CHỌN THUẬT TOÁN

### 2.1. Yêu cầu bài toán
- **Đầu vào**: Đồ thị bản đồ `graph`, đỉnh kho `warehouse`, danh sách các đỉnh khách hàng `customer_stops` của một chuyến xe, và tùy chọn quay về kho (`return_to_warehouse=True`).
- **Đầu ra**: Thứ tự ghé thăm các điểm giao `stop_order` tối ưu chi phí, chuỗi đỉnh chi tiết `full_path` trên bản đồ và tổng quãng đường `total_cost`.

### 2.2. Chiến lược kết hợp (Hybrid): Held-Karp DP ($N \le 12$) + Nearest Neighbor ($N > 12$)
| Phương pháp | Thời gian | Bộ nhớ | Tính tối ưu | Vai trò trong dự án |
| :--- | :--- | :--- | :--- | :--- |
| **Held-Karp Bitmask DP (`tsp_dynamic_programming`)** | $O(N^2 \cdot 2^N)$ | $O(N \cdot 2^N)$ | Tối ưu tuyệt đối | Dùng mặc định khi số điểm giao khác nhau $N \le 12$ (giới hạn an toàn tối đa trong code là $N \le 20$). |
| **Láng giềng gần nhất (`tsp_nearest_neighbor`)** | $O(N^2)$ | $O(N)$ | Gần đúng (xấp xỉ) | Dùng khi $N > 12$ để tránh bùng nổ hàm mũ; chạy tức thời kể cả với $N = 100$–$200$. |
| Vét cạn hoán vị (`brute_force_tsp`) | $O(N!)$ | $O(N)$ | Tối ưu tuyệt đối | Cài đặt thêm cho $N \le 9$ để **kiểm chứng** tính đúng đắn của Held-Karp trong unit test. |

---

## 3. THUẬT TOÁN ĐỀ XUẤT & ĐỘ PHỨC TẠP

### 3.1. Bước 1: Dựng ma trận khoảng cách (`build_cost_matrix`)
- Loại trùng các điểm giao giống nhau hoặc trùng kho, tạo mảng `points = [warehouse, p_1, ..., p_N]`.
- Chạy `dijkstra(graph, points[i])` cho từng điểm $i \in [0..N]$ để thu được ma trận `matrix[i][j]` là khoảng cách ngắn nhất thực tế trên đường phố (và lưu lại mảng `prevs[i]` để khôi phục các nút giao trung gian).
- **Độ phức tạp**: $(N + 1) \times O((|V| + |E|) \log |V|)$.

### 3.2. Bước 2A: Quy hoạch động Held-Karp (`tsp_dynamic_programming`)
- Gọi `others` là $m$ điểm khách hàng (bỏ điểm xuất phát `start_index`).
- Dùng bitmask `mask` ($m$ bit) biểu diễn tập các điểm đã thăm, `dp[mask][j]` là chi phí nhỏ nhất để đi từ kho qua tập `mask` và dừng tại khách `others[j]`:
  - Khởi tạo: `dp[1 << j][j] = cost_matrix[start_index][others[j]]`.
  - Chuyển trạng thái: với mỗi trạng thái `mask` hợp lệ đang kết thúc ở `j`, thử đi tiếp sang điểm `k` chưa có trong `mask` (`nm = mask | (1 << k)`), cập nhật nếu `dp[mask][j] + cost[others[j]][others[k]] < dp[nm][k]` và lưu `par[nm][k] = j`.
  - Đáp án: lấy `min_j (dp[full][j] + cost[others[j]][start_index])` (nếu khép kín), rồi truy vết ngược qua `par` và `mask ^= (1 << j)`.
- **Độ phức tạp**: Thời gian $O(m^2 \cdot 2^m)$, không gian $O(m \cdot 2^m)$.

### 3.3. Bước 2B: Tham lam Láng giềng gần nhất (`tsp_nearest_neighbor`)
- Bắt đầu tại `start_index`, đánh dấu `visited[start_index] = True`.
- Lặp $n - 1$ bước: từ điểm hiện tại `cur`, tìm điểm `best` chưa thăm có `cost_matrix[cur][best]` nhỏ nhất, cập nhật `cur = best` và cộng chi phí. Cuối cùng cộng đường về `start_index` nếu `return_to_start=True`.
- **Độ phức tạp**: Thời gian $O(n^2)$, không gian $O(n)$.

---

## 4. THIẾT KẾ CHƯƠNG TRÌNH & GIẢI THÍCH MÃ NGUỒN (`route_planner.py`)

### 4.1. Cấu trúc thư mục liên quan
```text
project-root/
│
├── route_planner.py         # File mã nguồn chính của nhiệm vụ này
├── graph.py                 # Truy cập cấu trúc đồ thị
├── shortest_path.py         # Tính ma trận khoảng cách & truy vết chặng
├── Docs/
│   ├── task_4_route_planner.md
│   └── testing/
│       └── 05_route_planner.md
└── test.py                  # File chạy test kiểm thử & benchmark
```

### 4.2. Giải thích chi tiết các lớp và hàm đã cài đặt
- **`build_cost_matrix(graph, delivery_points, keep_paths=False)`**: Khi `keep_paths=True`, trả thêm `prevs` giúp `plan_multi_stop_route` ghép nối chuỗi đỉnh chi tiết giữa hai điểm dừng liên tiếp mà không phải chạy lại Dijkstra.
- **`tsp_dynamic_programming(cost_matrix, start_index=0, return_to_start=True)`**:
  - Điểm tối ưu trong cài đặt: thay vì dùng mảng 2 chiều lồng nhau tốn cấp phát, bảng `dp` và bảng truy vết `par` được trải phẳng thành mảng 1 chiều kích thước `(full + 1) * m`, truy cập phần tử `(mask, j)` tại chỉ số `mask * m + j`.
  - Kiểm tra an toàn: chặn `m > 20` để tránh tràn RAM.
- **`tsp_nearest_neighbor`**: Trả về `([], INF)` ngay nếu phát hiện điểm không thể tới được (`best == -1` hoặc đường về `INF`).
- **Lớp `RoutePlan` & hàm `plan_multi_stop_route`**:
  - Gộp các điểm giao trùng nhau để không phải dừng lặp lại và giảm kích thước TSP.
  - Nếu `method == "auto"` (mặc định), tự động chọn DP khi `n_customers <= exact_limit` (mặc định `12`), ngược lại chọn Nearest Neighbor.
  - Dùng `reconstruct_path(prevs[u], points[u], points[v])` cho từng cặp điểm liên tiếp trong `route` (bỏ đỉnh đầu chặng sau để không trùng đỉnh chuyển tiếp) tạo ra `full_path` hoàn chỉnh từ kho qua các khách hàng.

---

## 5. KIỂM THỬ THỰC TẾ & ĐÁNH GIÁ CHO BÁO CÁO
- **Kiểm thử đúng đắn (`route_planner.run_tests()`)**:
  - Đối chiếu kết quả của `tsp_dynamic_programming` với `brute_force_tsp` (đệ quy vét cạn $O(N!)$) cho $N = 6$ điểm cả lộ trình khép kín và hở.
  - Kiểm tra tính hợp lệ của `plan_multi_stop_route` trên bản đồ lưới (gộp điểm trùng, chuyển tự động giữa DP và Greedy, kiểm tra tổng độ dài `full_path` khớp với `total_cost`, và xử lý điểm cô lập trả về `INF`).
- **Kết quả thực tế đã xác nhận** (`python test.py --no-bench`): `route_planner: ĐẠT`.
- **Benchmark trong `test.py` (`bench_tsp`)**: Đo thời gian chạy trung bình của DP vs Tham lam và tính độ lệch `gap_avg_percent`, `gap_max_percent` với $N = 4..12$, đồng thời chạy mở rộng Tham lam tới $N = 50, 100, 200$; xuất ra `results/bench_tsp.csv` và `results/bench_tsp.png`. Nhóm chạy `python test.py` để lấy số liệu thực tế đưa vào Mục 2.3 của báo cáo.
