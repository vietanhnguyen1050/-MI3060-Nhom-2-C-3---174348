# TASK 6: TỐI ƯU TẢI TRỌNG VÀ XẾP HÀNG LÊN XE (`truck_loading.py`)

## 1. Bài toán và yêu cầu
Với một lô đơn hàng dự kiến giao và giới hạn tải trọng xe `max_capacity` ($W_{\max}$, kg), mô-đun phải giải quyết đồng thời hai yêu cầu:
1. Chọn tập đơn hàng có tổng giá trị (`value`) lớn nhất sao cho tổng khối lượng (`weight`) không vượt quá $W_{\max}$.
2. Xếp các kiện hàng đã chọn lên thùng xe (chỉ mở 1 cửa phía sau) theo đúng thứ tự ngược của lộ trình giao hàng, giúp tài xế lấy đúng đơn cần giao tại mỗi điểm dừng mà không phải dỡ cả thùng xe.

---

## 2. So sánh cách làm và lựa chọn cấu trúc dữ liệu
- **Chọn tải trọng**: Áp dụng **Quy hoạch động Cái túi 0/1 (`knapsack_01`)** để đạt nghiệm tối ưu, thay cho phương pháp Tham lam theo `value/weight` (`knapsack_greedy`) vốn chỉ tối ưu cho cái túi phân số, và Vét cạn $O(2^N)$ (`knapsack_brute_force`) chỉ dùng để kiểm chứng khi $N \le 20$.
- **Xếp dỡ hàng**: Áp dụng **Ngăn xếp tự cài đặt (`CustomStack`)** theo cơ chế LIFO (Last-In, First-Out) bằng danh sách liên kết đơn, thay cho hàng đợi FIFO vốn khiến kiện cần lấy trước bị nằm ở đáy thùng xe.

---

## 3. Giải thích thuật toán và độ phức tạp
1. **Quy đổi số nguyên an toàn (`_units`)**: Đổi `max_capacity` và khối lượng từng đơn từ số thực sang số nguyên theo `scale` (mặc định `10`, độ chính xác $0{,}1$ kg), làm tròn **lên** (`i < x - 1e-9 -> i += 1`) để bảo đảm không bao giờ chở quá tải thực tế.
2. **Quy hoạch động Cái túi 0/1**: Khởi tạo mảng 1 chiều `dp = [0] * (W + 1)`. Với mỗi đơn `i` có khối lượng nguyên `wt` và giá trị `val`, duyệt `w` **giảm dần** từ `W` về `wt` theo công thức:
   $$\mathrm{dp}[w] = \max(\mathrm{dp}[w], \mathrm{dp}[w - \mathrm{wt}] + \mathrm{val})$$
   Đồng thời ghi cờ chọn vào bảng `take[i][w]` kiểu `bytearray` rồi truy vết ngược từ `i = n - 1` về `0`.
3. **Xếp hàng LIFO (`load_truck_for_route`)**: Sắp các đơn đã chọn theo thứ tự ghé thăm `route_vertices` từ Task 4, sau đó duyệt **ngược từ cuối về đầu** (`D_k` $\rightarrow \dots \rightarrow$ `D_1`) để đẩy vào `CustomStack`. Khi giao hàng, `deliver_next_stop` (`pop`) rút đúng `D_1` ở đỉnh ngăn xếp.

- **Độ phức tạp**: `knapsack_01` tốn $O(N \cdot W)$ thời gian ($W = \lceil W_{\max} \times \mathrm{scale} \rceil$) và $O(N \cdot W)$ byte cho bảng cờ `take`; `CustomStack` đạt $O(1)$ cho `push`, `pop`, `peek`.

---

## 4. Giải thích mã nguồn cài đặt
- **Lớp `StackNode` & `CustomStack`**: Lưu con trỏ `top` và `_size`; hỗ trợ thêm `to_list()` duyệt từ đỉnh xuống đáy để in kiểm tra.
- **Hàm `_merge_sort`**: Tự cài đặt thuật toán sắp xếp trộn ổn định $O(N \log N)$ (không dùng `sorted()` hay `.sort()` có sẵn của Python) để phục vụ xếp hạng tỷ lệ `value/weight` trong `knapsack_greedy`.
- **Tách bảng cờ `bytearray` trong `knapsack_01`**: Giúp tiết kiệm bộ nhớ hơn so với lưu bảng số nguyên 2 chiều `dp[i][w]`.
- **Hàm `order_orders_by_route`, `load_truck`, `deliver_next_stop`, `load_truck_for_route`**: Kết nối trực tiếp đầu ra `stop_order` của `route_planner.py` với `CustomStack`.

---

## 5. Kết quả thử nghiệm và đánh giá
- **Kiểm thử đúng đắn (`truck_loading.run_tests()`)**: Kiểm tra LIFO của `CustomStack`, đối chiếu `knapsack_01` với `knapsack_brute_force` và kiểm tra thứ tự `deliver_next_stop` khớp đúng lộ trình. Kết quả: `truck_loading: ĐẠT`.
- **Kết quả benchmark thực tế (`python test.py --quick --no-plot`, tải trọng 500 kg):**

| $N$ đơn | DP (s) | Giá trị DP | Giá trị Tham lam | Vét cạn (s) |
| :---: | :---: | :---: | :---: | :---: |
| 10 | 0,0040 | 610 | 610 | 0,0002 |
| 20 | 0,0068 | 913 | 913 | 0,2288 |
| 30 | 0,0148 | 1825 | 1825 | -- |
| 100 | 0,0467 | 2538 | 2516 | -- |

Ở $N = 20$, vét cạn chậm hơn DP trên $33$ lần; ở $N = 100$, DP đạt giá trị $2538$ cao hơn Tham lam ($2516$). Trong bài thử mô phỏng 30 đơn / xe 500 kg, `knapsack_01` chọn được 22 đơn với tổng giá trị `320` và tổng khối lượng `499,5` kg (sát giới hạn mà không vượt tải).

---

## Phụ lục: Vị trí trong báo cáo & Cấu trúc thư mục
- **Vị trí trong `BC_Nhom_2.tex`**: Mục **2.7 -- Task 6: Tối ưu tải trọng và xếp hàng lên xe (`truck_loading.py`)** (`2.7.1` – `2.7.5`).
- **Cấu trúc thư mục liên quan**:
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
