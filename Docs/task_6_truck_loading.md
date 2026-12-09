# NHIỆM VỤ 06: TỐI ƯU TẢI TRỌNG & XẾP HÀNG LÊN XE (`truck_loading.py`)

---

## 1. VỊ TRÍ TRONG BÁO CÁO & PHẠM VI TRIỂN KHAI
- **Vị trí trong `BC_Nhom_2.tex`**:
  - **Mục 2.1 (Xây dựng thuật toán)**: Quy hoạch động Cái túi 0/1 (chọn đơn tối đa giá trị không vượt tải trọng) và cơ chế Ngăn xếp Stack (LIFO) để bốc xếp theo thứ tự giao hàng.
  - **Mục 2.2 (Thiết kế chương trình)**: Cài đặt `CustomStack`, `_merge_sort`, `knapsack_01` (mảng 1 chiều + bảng cờ `bytearray` truy vết + làm tròn `scale`), `knapsack_greedy`, `load_truck_for_route`.
  - **Mục 2.3 (Kết quả thử nghiệm)**: Kết quả benchmark `bench_knapsack` (DP vs Tham lam vs Vét cạn $2^N$) và kịch bản mô phỏng xe 500 kg / 30 đơn.
- **Trạng thái**: **Đã triển khai hoàn chỉnh** và tích hợp vào `main.py`. *(Lưu ý: `main.py` chạy `knapsack_01` trước `plan_multi_stop_route` để không lập lộ trình qua các đơn bị loại do vượt tải trọng).*

---

## 2. PHÂN TÍCH BÀI TOÁN & LỰA CHỌN CẤU TRÚC DỮ LIỆU

### 2.1. Yêu cầu bài toán
- **Bài toán 1 – Chọn đơn vừa tải trọng**: Cho $N$ đơn hàng ứng viên trong một lô (`batch`) với khối lượng thực `weight` và giá trị `value`, cùng giới hạn tải trọng xe `max_capacity`. Chọn tập đơn có tổng `value` lớn nhất sao cho tổng `weight <= max_capacity`.
- **Bài toán 2 – Xếp hàng lên thùng xe**: Thùng xe chỉ mở 1 cửa phía sau, nên đơn giao trước phải nằm trên cùng, đơn giao sau phải xếp vào sâu bên trong trước.

### 2.2. Cấu trúc dữ liệu & Thuật toán được chọn
- **Quy hoạch động Cái túi 0/1 (`knapsack_01`)**: Đảm bảo tìm được nghiệm tối ưu tuyệt đối với khối lượng nguyên hóa.
- **Ngăn xếp tự cài đặt (`CustomStack` dùng danh sách liên kết đơn)**: Thao tác `push`, `pop`, `peek` đạt $O(1)$ theo đúng nguyên lý LIFO (Last-In, First-Out).

| Bài toán | Phương pháp so sánh | Độ phức tạp | Nhận xét / Lý do lựa chọn |
| :--- | :--- | :--- | :--- |
| Chọn tải trọng | **Knapsack 0/1 DP (Đã chọn)** | $O(N \cdot W)$ ($W = \text{capacity} \times \text{scale}$) | Cho nghiệm tối ưu với bài toán chọn nguyên kiện hàng (0/1). |
| Chọn tải trọng | Tham lam theo `value / weight` (`knapsack_greedy`) | $O(N \log N)$ (dùng `_merge_sort` tự viết) | Cài đặt thêm để **đối chứng**; nhanh nhưng không đảm bảo tối ưu cho bài 0/1. |
| Chọn tải trọng | Vét cạn đệ quy (`knapsack_brute_force`) | $O(2^N)$ | Cài đặt thêm để **kiểm chứng** DP với $N \le 20$. |
| Bốc xếp hàng | **Ngăn xếp `CustomStack` LIFO (Đã chọn)** | $O(1)$ mỗi thao tác | Phù hợp với đặc thù vật lý thùng xe 1 cửa (giao trước lấy ở đỉnh). |

---

## 3. THUẬT TOÁN ĐỀ XUẤT & ĐỘ PHỨC TẠP

### 3.1. Quy hoạch động Cái túi 0/1 (`knapsack_01`)
1. **Quy đổi số nguyên an toàn (`_units`)**: Đổi `max_capacity` và `o.weight` từ số thực (kg) sang số nguyên theo `scale` (mặc định `scale = 10`, tức độ chính xác $0.1$ kg), làm tròn **lên** (`i < x - 1e-9 -> i += 1`) để đảm bảo không bao giờ chở quá tải thực tế.
2. **Cập nhật bảng DP 1 chiều**: Khởi tạo `dp = [0] * (W + 1)`. Với mỗi đơn hàng `i` có khối lượng nguyên `wt` và giá trị `val`:
   - Duyệt `w` **giảm dần** từ `W` về `wt` để mỗi đơn chỉ được chọn tối đa 1 lần:
   - Nếu `dp[w - wt] + val > dp[w]`: cập nhật `dp[w] = dp[w - wt] + val` và đánh dấu `take[i][w] = 1`.
3. **Truy vết ngược**: Đi từ `i = n - 1` về `0` với `w = W`; nếu `take[i][w] == 1` thì thêm `orders[i]` vào kết quả và giảm `w -= wi[i]`, sau đó đảo lại theo thứ tự ban đầu.

### 3.2. Quy trình xếp hàng LIFO (`load_truck_for_route`)
1. `order_orders_by_route`: Sắp lại các đơn đã chọn theo đúng thứ tự đỉnh giao trong `route_vertices` (những đơn cùng điểm giao đứng liền nhau). Chi phí $O(R \cdot K)$ với $R$ là số điểm dừng, $K$ là số đơn đã chọn.
2. `load_truck`: Duyệt danh sách đã sắp theo chiều **ngược từ cuối về đầu** (`D_k` $\rightarrow \dots \rightarrow$ `D_1`) và gọi `truck_stack.push(...)`. Nhờ vậy `D_1` nằm trên đỉnh stack và được rút ra đầu tiên khi gọi `deliver_next_stop(truck_stack)` (`pop`).

### 3.3. Độ phức tạp
- `CustomStack`: `push`, `pop`, `peek`, `is_empty`, `size` $\rightarrow$ Time $O(1)$, Space $O(1)$ mỗi thao tác; `to_list` $\rightarrow$ Time/Space $O(K)$.
- `_merge_sort`: Time $O(N \log N)$, Space $O(N)$.
- `knapsack_01`: Time $O(N \cdot W)$ (với $W = \lceil \text{max\_capacity} \times \text{scale} \rceil$); bảng `dp` tốn $O(W)$, bảng cờ `take` dùng `bytearray` tốn $O(N \cdot W)$ byte.
- `knapsack_greedy`: Time $O(N \log N)$, Space $O(N)$.

---

## 4. THIẾT KẾ CHƯƠNG TRÌNH & GIẢI THÍCH MÃ NGUỒN (`truck_loading.py`)

### 4.1. Cấu trúc thư mục liên quan
```text
project-root/
│
├── truck_loading.py         # File mã nguồn chính của nhiệm vụ này
├── order_queue.py           # Lấy đối tượng Order
├── route_planner.py         # Lấy thứ tự lộ trình để xếp xe LIFO
├── Docs/
│   ├── task_6_truck_loading.md
│   └── testing/
│       └── 06_truck_loading.md
└── test.py                  # File chạy test kiểm thử & benchmark
```

### 4.2. Giải thích chi tiết các lớp và hàm đã cài đặt
- **Lớp `StackNode` & `CustomStack`**:
  - Lưu con trỏ `top` và `_size`. Khi `push`, tạo node mới trỏ `node.next = self.top` và cập nhật `self.top = node`; khi `pop`, dịch `self.top = node.next`.
  - Phương thức `to_list()` trả về danh sách từ đỉnh xuống đáy phục vụ kiểm tra/hiển thị.
- **Hàm `_merge_sort(items, key, descending=False)`**: Tự cài đặt thuật toán sắp xếp trộn ổn định $O(N \log N)$ (không dùng `sorted()` hay `.sort()` có sẵn của Python) để xếp hạng tỷ lệ `value / weight` trong `knapsack_greedy`.
- **Hàm `knapsack_01(orders, max_capacity, scale=10)`**: Trả về bộ ba `(selected_orders, total_value, total_weight)`. Việc tách bảng đánh dấu `take` bằng `bytearray` giúp tiết kiệm bộ nhớ hơn nhiều so với lưu bảng số nguyên 2 chiều `dp[i][w]`.
- **Hàm `order_orders_by_route`, `load_truck`, `deliver_next_stop`, `load_truck_for_route`**: Kết nối đầu ra của `route_planner.py` với `CustomStack` để hoàn thiện bước xếp hàng và dỡ hàng tại từng điểm dừng.

---

## 5. KIỂM THỬ THỰC TẾ & ĐÁNH GIÁ CHO BÁO CÁO
- **Kiểm thử đúng đắn (`truck_loading.run_tests()`)**: Kiểm tra `CustomStack` LIFO, đối chiếu `knapsack_01` với `knapsack_brute_force` trên dữ liệu ngẫu nhiên, và kiểm tra thứ tự `deliver_next_stop` khớp đúng thứ tự lộ trình `[D_1, ..., D_k]`.
- **Kết quả thực tế đã xác nhận** (`python test.py --no-bench`): `truck_loading: ĐẠT`.
- **Benchmark trong `test.py` (`bench_knapsack`)**: Đo thời gian chạy và giá trị đạt được của `knapsack_01`, `knapsack_greedy` và `knapsack_brute_force` với tải trọng 500 kg, $N \in \{10, 15, 20, 30, 100, 300\}$, kèm kịch bản 30 đơn / xe 500 kg; xuất `results/bench_knapsack.csv`. Nhóm chạy `python test.py` để lấy số liệu thực tế đưa vào Mục 2.3 của báo cáo.
