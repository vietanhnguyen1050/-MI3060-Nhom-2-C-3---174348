# NHIỆM VỤ 05: QUẢN LÝ HÀNG ĐỢI ĐƠN HÀNG (`order_queue.py`)

---

## 1. VỊ TRÍ TRONG BÁO CÁO & PHẠM VI TRIỂN KHAI
- **Vị trí trong `BC_Nhom_2.tex`**:
  - **Mục 2.1 (Xây dựng thuật toán)**: Mô hình phân loại đơn theo độ ưu tiên (`OrderDispatcher`), cấu trúc Hàng đợi liên kết FIFO và Binary Max-Heap.
  - **Mục 2.2 (Thiết kế chương trình)**: Giải thích các lớp `Order`, `StandardOrderQueue`, `PriorityOrderQueue`, `OrderDispatcher`, cơ chế so sánh đa tiêu chí và đọc/ghi CSV.
  - **Mục 2.3 (Kết quả thử nghiệm)**: Kết quả benchmark `bench_order_queue` (Heap vs duyệt mảng; FIFO liên kết vs `list.pop(0)`) và kết quả chạy thử trên bộ dữ liệu `testcases/test_orders_*.csv`.
- **Trạng thái**: **Đã triển khai hoàn chỉnh**, kèm comment phân tích độ phức tạp ở cuối từng hàm trong mã nguồn và đã kiểm thử với các file CSV 10, 100, 1000 đơn.

---

## 2. PHÂN TÍCH BÀI TOÁN & LỰA CHỌN CẤU TRÚC DỮ LIỆU

### 2.1. Yêu cầu bài toán
- **Đầu vào**: Luồng đơn hàng `Order` (từ bộ sinh ngẫu nhiên hoặc file CSV) gồm mã đơn, thời điểm tạo, mức độ ưu tiên (`3` = Hỏa tốc, `2` = Nhanh, `1` = Tiêu chuẩn), hạn giao, khối lượng, thể tích, điểm giao/lấy hàng, giá trị.
- **Đầu ra**: Cơ chế tiếp nhận và rút đơn bảo đảm các đơn ưu tiên (`priority_level >= EXPRESS_THRESHOLD = 2`) luôn được xử lý trước đơn tiêu chuẩn; các đơn cùng mức ưu tiên xử lý theo thời gian tạo sớm hơn.

### 2.2. Cấu trúc dữ liệu được chọn
1. **`StandardOrderQueue` (Danh sách liên kết đơn có `head` và `tail`)**: Dùng cho đơn tiêu chuẩn ($priority = 1$), đạt $O(1)$ cho cả `enqueue` và `dequeue`.
2. **`PriorityOrderQueue` (Binary Max-Heap trên mảng)**: Dùng cho đơn Nhanh và Hỏa tốc ($priority \ge 2$), đạt $O(\log n)$ cho `push` và `pop`, $O(1)$ cho `peek`.

| Cấu trúc so sánh | Thêm phần tử | Lấy phần tử kế tiếp | Lý do lựa chọn / không chọn |
| :--- | :--- | :--- | :--- |
| **Danh sách liên kết FIFO (Đã chọn cho đơn thường)** | $O(1)$ | $O(1)$ | Không phải dồn phần tử như `list.pop(0)` ($O(n)$). |
| **Binary Heap (Đã chọn cho đơn ưu tiên)** | $O(\log n)$ | $O(\log n)$ | Cân bằng giữa tốc độ và cài đặt gọn bằng mảng, nhanh vượt trội so với quét mảng $O(n)$ khi $n$ lớn. |
| Mảng Python (`list.pop(0)`) | $O(1)$ | $O(n)$ | Quá chậm với hàng chục nghìn đơn do phải dịch mảng mỗi lần lấy đầu. |
| Mảng giữ thứ tự (Sorted Array) | $O(n)$ | $O(1)$ | Tốn $O(n)$ dịch chuyển mỗi lần chèn đơn mới. |
| Thư viện `queue.Queue`, `heapq` | $O(\log n)$ | $O(\log n)$ | Không sử dụng theo yêu cầu tự cài đặt cấu trúc dữ liệu. |

---

## 3. THUẬT TOÁN ĐỀ XUẤT & ĐỘ PHỨC TẠP

1. **Quy tắc so sánh trong `PriorityOrderQueue._compare(order_a, order_b)`**: Trả về `True` nếu `order_a` được phục vụ trước `order_b` theo 3 bậc:
   - Bậc 1: `priority_level` lớn hơn được ưu tiên trước.
   - Bậc 2 (nếu cùng `priority_level`): `created_time` nhỏ hơn (tạo sớm hơn) được ưu tiên trước.
   - Bậc 3 (nếu trùng cả thời gian): `order_id` nhỏ hơn theo thứ tự từ điển để đảm bảo kết quả xác định.
2. **Thao tác Heap**:
   - `push(order)`: Thêm vào cuối mảng `heap` ($O(1)$) rồi gọi `_sift_up` đổi chỗ dần lên nút cha `(i - 1) // 2` tối đa $\lfloor \log_2 n \rfloor$ bước.
   - `pop()`: Đổi phần tử cuối lên gốc rồi gọi `_sift_down(0)` chọn con tốt hơn giữa `2*i + 1` và `2*i + 2` để đẩy xuống tối đa $\lfloor \log_2 n \rfloor$ bước.
3. **Độ phức tạp tổng hợp**:
   - `StandardOrderQueue`: `enqueue`, `dequeue`, `peek` $\rightarrow$ Time $O(1)$, Space $O(1)$ cho mỗi thao tác.
   - `PriorityOrderQueue`: `_sift_up`, `_sift_down`, `push`, `pop` $\rightarrow$ Time $O(\log n)$, Space $O(1)$ phụ trợ; `peek` $\rightarrow$ Time $O(1)$.
   - `OrderDispatcher`: `add_order` và `get_next_order` $\rightarrow$ Time $O(\log n_{\text{pri}})$ với đơn ưu tiên, $O(1)$ với đơn tiêu chuẩn.
   - `generate_orders`, `save_orders_csv`, `load_orders_csv`: Time $O(N)$ (hoặc $O(L)$ dòng file), Space $O(N)$.

---

## 4. THIẾT KẾ CHƯƠNG TRÌNH & GIẢI THÍCH MÃ NGUỒN (`order_queue.py`)

### 4.1. Cấu trúc thư mục liên quan
```text
project-root/
│
├── order_queue.py           # File mã nguồn chính của nhiệm vụ này
├── graph.py                 # Tham chiếu đỉnh/địa điểm giao hàng
├── Docs/
│   ├── task_5_order_queue.md
│   └── testing/
│       └── 01_order_queue.md
├── testcases/
│   ├── test_orders_10.csv   # Bộ test 10 đơn hàng
│   ├── test_orders_100.csv  # Bộ test 100 đơn hàng
│   └── test_orders_1000.csv # Bộ test 1000 đơn hàng
└── test.py                  # File chạy test kiểm thử & benchmark
```

### 4.2. Giải thích chi tiết các lớp và hàm đã cài đặt
- **Lớp `Order` & `QueueNode`**:
  - `Order` lưu đủ 9 thuộc tính đơn hàng; nếu `value` không được cung cấp, tự gán mặc định `10 * priority_level` để phục vụ bài toán Knapsack ở Nhiệm vụ 06.
  - `QueueNode` chứa `data` (`Order`) và `next`.
- **Lớp `StandardOrderQueue`**: Quản lý bằng `head`, `tail`, `size`. Khi `dequeue` phần tử cuối cùng (`self.head is None`), cập nhật `self.tail = None` để tránh con trỏ treo.
- **Lớp `PriorityOrderQueue`**: Cài đặt cây nhị phân trên mảng `self.heap` kèm biến `self.size` và hàm `_compare` so sánh đa tiêu chí.
- **Lớp `OrderDispatcher`**: Bọc cả `express_queue` (`PriorityOrderQueue`) và `standard_queue` (`StandardOrderQueue`). Khi `add_order`, phân nhánh dựa vào `EXPRESS_THRESHOLD = 2` (tức cả đơn Hỏa tốc `3` và Nhanh `2` đều vào `express_queue`). Khi `get_next_order`, luôn kiểm tra và rút hết `express_queue` trước rồi mới rút `standard_queue`.
- **Đọc/Ghi CSV & Sinh dữ liệu**:
  - `load_orders_csv(filepath, graph=None)`: Đọc file CSV (`utf-8-sig`), tự bỏ qua dòng trống/comment `#` và dòng tiêu đề, gọi `_resolve_vertex` để chuyển cột `destination` và `pickup_location` từ số nguyên hoặc tên địa điểm (tra qua `graph.find_vertex_by_name`) thành ID đỉnh. Dòng bị lỗi định dạng được in cảnh báo và bỏ qua để không làm dừng chương trình.
  - `save_orders_csv(orders, filepath)` & `generate_orders(n, num_vertices, seed, pickup)`: Hỗ trợ xuất và sinh dữ liệu đơn hàng ngẫu nhiên theo tỷ lệ 10% Hỏa tốc, 25% Nhanh, 65% Tiêu chuẩn.

---

## 5. KIỂM THỬ THỰC TẾ & ĐÁNH GIÁ CHO BÁO CÁO
- **Unit test có sẵn (`order_queue.run_tests()`)**: Kiểm tra FIFO 100 đơn và kiểm tra `OrderDispatcher` với 5.000 đơn ngẫu nhiên đảm bảo thứ tự ưu tiên chặt chẽ. Kết quả xác nhận: `order_queue: ĐẠT`.
- **Kết quả chạy thực tế trên bộ dữ liệu CSV đã tạo (`testcases/`)**:
  - `test_orders_10.csv` (10 đơn): nạp và rút hết trong `6.79 ms`, đơn đầu tiên rút ra là `ORD003` (`priority_level = 3`).
  - `test_orders_100.csv` (100 đơn): `0.37 ms`, đơn đầu tiên `ORD0003` (`priority_level = 3`).
  - `test_orders_1000.csv` (1000 đơn): `2.62 ms`, đơn đầu tiên `ORD0003` (`priority_level = 3`).
- **Benchmark trong `test.py` (`bench_order_queue`)**: So sánh `PriorityOrderQueue` vs quét mảng (tới $n = 100.000$) và `StandardOrderQueue` vs `list.pop(0)` (tới $n = 100.000$), xuất ra `results/bench_priority_queue.csv/.png` và `results/bench_fifo.csv/.png`. Nhóm chạy `python test.py` để lấy số liệu cho Mục 2.3 của báo cáo.
