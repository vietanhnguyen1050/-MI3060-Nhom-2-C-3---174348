# TASK 4: LẬP LỘ TRÌNH GIAO NHIỀU ĐIỂM -- TSP (`route_planner.py`)

## 1. Bài toán và yêu cầu
Khi một chuyến giao gồm $N$ điểm khách hàng khác nhau, hệ thống cần xác định thứ tự ghé thăm xuất phát từ kho `warehouse`, đi qua đủ $N$ điểm rồi quay lại kho (hoặc dừng ở điểm cuối nếu `return_to_warehouse=False`) sao cho tổng quãng đường di chuyển trên đồ thị thực tế là nhỏ nhất.

---

## 2. So sánh cách làm và lựa chọn thuật toán
Do bài toán Người du lịch (TSP) thuộc lớp NP-khó, nhóm áp dụng **chiến lược lai (Hybrid)** trong hàm `plan_multi_stop_route`:

| Phương pháp | Thời gian | Bộ nhớ | Tính tối ưu | Vai trò trong dự án |
| :--- | :--- | :--- | :--- | :--- |
| **Held-Karp Bitmask DP (`tsp_dynamic_programming`)** | $O(N^2 \cdot 2^N)$ | $O(N \cdot 2^N)$ | Tối ưu tuyệt đối | Dùng mặc định khi số điểm dừng $N \le 12$ (`exact_limit = 12`). |
| **Tham lam Láng giềng gần nhất (`tsp_nearest_neighbor`)** | $O(N^2)$ | $O(N)$ | Gần đúng (xấp xỉ) | Tự động dùng khi $N > 12$ để tránh bùng nổ hàm mũ. |
| Vét cạn hoán vị (`brute_force_tsp`) | $O(N!)$ | $O(N)$ | Tối ưu tuyệt đối | Dùng trong unit test ($N \le 9$) để **kiểm chứng** Held-Karp. |

---

## 3. Giải thích thuật toán và độ phức tạp
1. **Dựng ma trận chi phí (`build_cost_matrix`)**: Loại bỏ các điểm trùng lặp, lập danh sách `points = [warehouse, p_1, ..., p_N]`, rồi chạy `dijkstra(graph, points[i])` cho từng điểm để thu ma trận khoảng cách $(N+1) \times (N+1)$ và danh sách mảng truy vết `prevs`.
   - Độ phức tạp: $(N + 1) \times O((|V| + |E|) \log |V|)$.
2. **Held-Karp Bitmask DP**: Dùng bitmask `mask` ($m$ bit) biểu diễn tập khách hàng đã thăm, `dp[mask][j]` là chi phí nhỏ nhất kết thúc tại khách `j`:
   - Khởi tạo `dp[1 << j][j] = cost[kho][j]`.
   - Chuyển trạng thái: thử mở rộng sang điểm `k` chưa có trong `mask` (`nm = mask | (1 << k)`), cập nhật nếu chi phí mới tốt hơn và lưu `par[nm][k] = j`.
   - Độ phức tạp: thời gian $O(N^2 \cdot 2^N)$, bộ nhớ $O(N \cdot 2^N)$.
3. **Nearest Neighbor**: Từ điểm hiện tại `cur`, chọn điểm chưa thăm có `cost_matrix[cur][j]` nhỏ nhất, lặp $N$ bước rồi cộng đường quay về kho.
   - Độ phức tạp: thời gian $O(N^2)$, bộ nhớ $O(N)$.

---

## 4. Giải thích mã nguồn cài đặt
- **Tối ưu bộ nhớ trong `tsp_dynamic_programming`**: Thay vì dùng mảng 2 chiều lồng nhau, bảng `dp` và bảng truy vết `par` được trải phẳng thành mảng 1 chiều kích thước `(full + 1) * m`, truy cập phần tử `(mask, j)` tại chỉ số `mask * m + j`. Hàm cũng chặn an toàn `m > 20` để tránh tràn bộ nhớ.
- **Lớp `RoutePlan` & `plan_multi_stop_route`**: Tự động gộp các điểm giao trùng nhau để giảm kích thước TSP, chọn phương pháp dựa trên `exact_limit = 12`, sau đó dùng `reconstruct_path(prevs[u], points[u], points[v])` nối từng chặng con thành chuỗi đỉnh chi tiết `full_path` từ kho qua mọi điểm dừng.

---

## 5. Kết quả thử nghiệm và đánh giá
- **Kiểm thử đúng đắn (`route_planner.run_tests()`)**: Đối chiếu `tsp_dynamic_programming` với `brute_force_tsp` ở $N = 6$ cho cả chu trình khép kín và hở, kiểm tra gộp điểm trùng và xử lý điểm cô lập (`INF`). Kết quả: `route_planner: ĐẠT`.
- **Kết quả benchmark thực tế (`python test.py --quick --no-plot` trên lưới $32 \times 32$):**

| Số điểm $N$ | DP (s) | Tham lam (s) | Sai lệch TB (%) | Sai lệch tối đa (%) |
| :---: | :---: | :---: | :---: | :---: |
| 4 | 0,00003 | 0,000004 | 3,64 | 11,17 |
| 6 | 0,00017 | 0,000005 | 4,34 | 12,28 |
| 8 | 0,00107 | 0,000007 | 5,38 | 8,23 |
| 10 | 0,00760 | 0,000009 | 9,80 | 14,28 |

Ở quy mô lớn hơn, thuật toán Tham lam giải $N = 50$ điểm trong $0{,}00016$ s (chi phí $280{,}9$) và $N = 100$ điểm trong $0{,}00044$ s (chi phí $449{,}6$), cho thấy ngưỡng chuyển `exact_limit = 12` là hợp lý.

---

## Phụ lục: Vị trí trong báo cáo & Cấu trúc thư mục
- **Vị trí trong `BC_Nhom_2.tex`**: Mục **2.5 -- Task 4: Lập lộ trình giao nhiều điểm -- TSP (`route_planner.py`)** (`2.5.1` – `2.5.5`).
- **Cấu trúc thư mục liên quan**:
```text
project-root/
│
├── route_planner.py         # File mã nguồn chính của nhiệm vụ này
├── graph.py                 # Truy cập cấu trúc đồ thị
├── shortest_path.py         # Tính ma trận khoảng cách & truy vết chặng
├── Docs/
│   ├── task_4_route_planner.md
│   └── testing/
│       └── 04_route_planner.md
└── test.py                  # File chạy test kiểm thử & benchmark
```
