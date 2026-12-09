# NHIỆM VỤ 07: TRA CỨU VÀ THEO DÕI TRẠNG THÁI ĐƠN HÀNG (`order_tracking.py`)

---

## 1. VỊ TRÍ TRONG BÁO CÁO & PHẠM VI TRIỂN KHAI
- **Vị trí trong `BC_Nhom_2.tex`**:
  - **Mục 2.1 (Xây dựng thuật toán)**: Bảng băm giải quyết va chạm bằng nối kết (Separate Chaining), hàm băm đa thức Horner, tái băm động (Rehashing), và danh sách liên kết lưu lịch sử trạng thái.
  - **Mục 2.2 (Thiết kế chương trình)**: Cài đặt `StatusHistory`, `CustomHashTable`, `TrackedOrder`, `OrderTrackingSystem` và quy tắc chuyển trạng thái hợp lệ.
  - **Mục 2.3 (Kết quả thử nghiệm)**: Kết quả benchmark `bench_hash` (tốc độ tra cứu vs tìm kiếm tuyến tính, hệ số tải $\alpha$, phân bố va chạm histogram).
- **Trạng thái**: **Đã triển khai hoàn chỉnh** và tích hợp xuyên suốt vòng đời đơn hàng trong `main.py`.

---

## 2. PHÂN TÍCH BÀI TOÁN & LỰA CHỌN CẤU TRÚC DỮ LIỆU

### 2.1. Yêu cầu bài toán
- **Đầu vào**: Mã đơn hàng `order_id` (chuỗi ký tự, ví dụ `ORD_00001`), thông tin khách hàng/đơn hàng và chuỗi các sự kiện cập nhật trạng thái kèm thời gian, ghi chú, người thực hiện.
- **Đầu ra**:
  - Tra cứu tức thời thông tin đơn hàng theo `order_id` với chi phí kỳ vọng $O(1)$.
  - Lưu trữ toàn bộ lịch sử chuyển trạng thái theo đúng trình tự thời gian và ngăn chuyển trạng thái sai luồng.

### 2.2. Cấu trúc dữ liệu được chọn
1. **`CustomHashTable` (Separate Chaining + Rehashing)**: Mảng `buckets` chứa đầu các danh sách liên kết `HashNode`.
2. **`StatusHistory` (Danh sách liên kết đơn có `head` và `tail`)**: Thêm sự kiện mới vào đuôi trong $O(1)$ mà vẫn giữ nguyên thứ tự thời gian từ cũ đến mới.

| Cấu trúc tra cứu | Tra cứu theo `order_id` | Thêm đơn mới | Lý do lựa chọn / không chọn |
| :--- | :--- | :--- | :--- |
| **Bảng băm Separate Chaining (Đã chọn)** | $O(1)$ kỳ vọng | $O(1)$ khấu hao | Tra cứu nhanh nhất theo khóa đẳng thức, dễ cài đặt xóa (`remove`) và thống kê phân bố chuỗi va chạm. |
| Mảng / Danh sách tuyến tính | $O(N)$ | $O(1)$ | Phải quét tuyến tính khi tra cứu, rất chậm khi số đơn lên tới hàng chục nghìn. |
| Cây tìm kiếm nhị phân (BST/AVL) | $O(\log N)$ | $O(\log N)$ | Chậm hơn $O(1)$ và phức tạp cân bằng cây không cần thiết khi chỉ cần tra cứu theo mã đơn. |
| Kiểu `dict` có sẵn của Python | $O(1)$ | $O(1)$ | Không dùng làm cấu trúc tra cứu chính theo yêu cầu tự cài đặt của học phần. |

---

## 3. THUẬT TOÁN ĐỀ XUẤT & ĐỘ PHỨC TẠP

### 3.1. Hàm băm đa thức theo quy tắc Horner (`_hash_code`)
Với `HASH_P = 131` và `HASH_MOD = 2^61 - 1` (`2305843009213693951`):
$$h = (h \times 131 + \text{ord}(c)) \bmod (2^{61} - 1)$$
Chỉ số ô trong bảng là `h % capacity`. Việc giữ `hash_code` lưu sẵn trong từng `HashNode` giúp khi mở rộng bảng (`_resize`) không cần tính lại hàm băm từ chuỗi khóa.

### 3.2. Tái băm động (Dynamic Rehashing)
Khi hệ số tải $\alpha = \frac{\text{size}}{\text{capacity}} \ge 0.75$ (`max_load = 0.75`), gọi `_resize(capacity * 2)`: tạo mảng `buckets` mới kích thước gấp đôi và nối lại toàn bộ `HashNode` hiện có vào vị trí `node.hash_code % new_capacity`.

### 3.3. Kiểm soát luồng trạng thái (`STATUS_FLOW`)
Chuỗi trạng thái chuẩn theo thứ tự tăng dần:
`CREATED` (0) $\rightarrow$ `QUEUED` (1) $\rightarrow$ `ASSIGNED` (2) $\rightarrow$ `LOADED` (3) $\rightarrow$ `IN_TRANSIT` (4) $\rightarrow$ `DELIVERED` (5) | `FAILED` (6).
- Chỉ cho phép chuyển tiến (`new_rank > cur_rank`).
- Đơn đã ở `DELIVERED` hoặc `FAILED` (`cur_rank >= 5`) không thể cập nhật tiếp.

### 3.4. Độ phức tạp
- `CustomHashTable`:
  - `_hash_code` / `_hash`: Time $O(L)$ với $L$ là độ dài chuỗi `order_id`.
  - `put`: Time $O(1)$ kỳ vọng (khấu hao qua các lần `_resize`), $O(N)$ trường hợp xấu nhất; Space $O(1)$ mỗi phần tử.
  - `get` / `contains` / `remove`: Time $O(1)$ kỳ vọng, $O(N)$ trường hợp xấu nhất.
  - `_resize`: Time $O(N)$, xảy ra sau mỗi lần số phần tử tăng gấp đôi nên chi phí khấu hao vào `put` vẫn là $O(1)$.
- `StatusHistory`: `append_status` và `current_status` $\rightarrow$ Time $O(1)$; `get_full_history` $\rightarrow$ Time $O(K)$ với $K$ là số mốc trạng thái của đơn.

---

## 4. THIẾT KẾ CHƯƠNG TRÌNH & GIẢI THÍCH MÃ NGUỒN (`order_tracking.py`)

### 4.1. Cấu trúc thư mục liên quan
```text
project-root/
│
├── order_tracking.py        # File mã nguồn chính của nhiệm vụ này
├── order_queue.py           # Liên kết thông tin Order
├── Docs/
│   ├── task_7_order_tracking.md
│   └── testing/
│       └── 07_order_tracking.md
└── test.py                  # File chạy test kiểm thử & benchmark
```

### 4.2. Giải thích chi tiết các lớp và hàm đã cài đặt
- **Lớp `StatusNode` & `StatusHistory`**:
  - Mỗi `StatusNode` ghi nhận `(timestamp, status, note, updated_by)` và con trỏ `next`.
  - `StatusHistory` giữ `head`, `tail`, `size`. `current_status()` chỉ cần đọc `self.tail.status` trong $O(1)$; `get_full_history()` duyệt từ `head` tới `tail` để xuất danh sách sự kiện theo đúng dòng thời gian.
- **Lớp `HashNode` & `CustomHashTable`**:
  - `put(key, value)`: Nếu `key` đã tồn tại trong chuỗi liên kết tại `buckets[idx]`, ghi đè `node.value` và trả về `False`; nếu chưa có, chèn `HashNode` mới vào **đầu** chuỗi tại `buckets[idx]`, tăng `size` và kiểm tra ngưỡng `max_load = 0.75` để `_resize`.
  - `bucket_stats()`: Thống kê các chỉ số thực nghiệm (`size`, `capacity`, `load_factor`, `buckets_used`, `collisions`, `longest_chain`, `avg_chain_nonempty`, `histogram`, `resizes`) phục vụ đánh giá chất lượng hàm băm trong báo cáo.
- **Lớp `TrackedOrder` & `OrderTrackingSystem`**:
  - `create_order(order_id, ...)`: Kiểm tra trùng khóa qua `table.contains(order_id)`, khởi tạo `TrackedOrder` với mốc `CREATED` đầu tiên rồi lưu vào `CustomHashTable`.
  - `update_order_status(...)`: Tra cứu $O(1)$ qua `table.get(order_id)`, kiểm tra thứ tự hợp lệ bằng `_status_rank`, cập nhật `shipper_id` (nếu có) và nối mốc trạng thái mới vào `history`.
  - `print_timeline(order_id)` & `count_by_status()`: In dòng thời gian của đơn hàng trên terminal và đếm tổng số đơn đang ở từng trạng thái dựa trên trạng thái hiện tại.

---

## 5. KIỂM THỬ THỰC TẾ & ĐÁNH GIÁ CHO BÁO CÁO
- **Kiểm thử đúng đắn (`order_tracking.run_tests()`)**: Kiểm tra chuỗi `put`/`get`/`remove`/cập nhật đè và `_resize` trên 500 khóa, kiểm tra luồng chuyển trạng thái hợp lệ và chặn chuyển lùi/chuyển sau khi kết thúc, và đếm trạng thái theo `STATUS_FLOW`.
- **Kết quả thực tế đã xác nhận** (`python test.py --no-bench`): `order_tracking: ĐẠT`.
- **Benchmark trong `test.py` (`bench_hash`)**: Đo thời gian chèn và tra cứu 200 khóa ngẫu nhiên so với tìm kiếm tuyến tính với $N \in \{1.000, 10.000, 100.000\}$, đồng thời ghi thống kê `load_factor`, `longest_chain`, `collisions` và `histogram` vào `results/bench_hash.csv`, `results/hash_histogram.csv` và `results/bench_hash.png`. Nhóm chạy `python test.py` để lấy số liệu thực tế đưa vào Mục 2.3 của báo cáo.
